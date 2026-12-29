package com.kgd.place.application.map

import com.kgd.place.application.map.port.MapLoadRepositoryPort
import com.kgd.place.application.map.service.MapLoadService
import com.kgd.place.domain.map.model.PaidMapProvider
import io.micrometer.core.instrument.simple.SimpleMeterRegistry
import com.kgd.place.application.map.port.VisitorCheckPort
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.every
import io.mockk.mockk
import io.mockk.verify
import java.time.Clock
import java.time.Instant
import java.time.YearMonth
import java.time.ZoneId

class MapLoadServiceTest : BehaviorSpec({

    fun serviceAt(instant: String, loads: MapLoadRepositoryPort, person: Boolean = true) =
        MapLoadService(loads, { token -> person && token == "token" }, Clock.fixed(Instant.parse(instant), ZoneId.of("Asia/Seoul")))

    Given("지도를 띄우기 전에 물을 때") {
        When("사용량이 상한보다 작으면") {
            val loads = mockk<MapLoadRepositoryPort>()
            every { loads.increaseBelow(any(), any(), any()) } returns true
            Then("그 제공자의 상한으로 이번 달 사용량을 올리고 그 지도를 고른다") {
                serviceAt("2026-12-27T03:00:00Z", loads).execute("token") shouldBe PaidMapProvider.NAVER
                verify(exactly = 1) { loads.increaseBelow(PaidMapProvider.NAVER, YearMonth.of(2026, 12), PaidMapProvider.NAVER.monthlyLimit) }
            }
        }
        When("사람으로 확인되지 않으면") {
            val loads = mockk<MapLoadRepositoryPort>()
            every { loads.increaseBelow(any(), any(), any()) } returns true
            Then("사용량을 올리지 않고 유료 지도도 고르지 않는다") {
                serviceAt("2026-12-27T03:00:00Z", loads, person = false).execute("token") shouldBe null
                serviceAt("2026-12-27T03:00:00Z", loads).execute(null) shouldBe null
                verify(exactly = 0) { loads.increaseBelow(any(), any(), any()) }
            }
        }
        When("상한에 닿았으면") {
            val loads = mockk<MapLoadRepositoryPort>()
            every { loads.increaseBelow(any(), any(), any()) } returns false
            Then("고를 유료 지도가 없다") {
                serviceAt("2026-12-27T03:00:00Z", loads).execute("token") shouldBe null
            }
        }
        When("한국 시각으로 새 달이 된 직후면") {
            val loads = mockk<MapLoadRepositoryPort>()
            every { loads.increaseBelow(any(), any(), any()) } returns true
            Then("UTC 로는 지난달이어도 새 달에 센다") {
                serviceAt("2026-12-31T15:00:00Z", loads).execute("token")
                verify(exactly = 1) { loads.increaseBelow(any(), YearMonth.of(2027, 1), any()) }
            }
        }
        When("장부에 못 닿으면") {
            val loads = mockk<MapLoadRepositoryPort>()
            every { loads.increaseBelow(any(), any(), any()) } throws IllegalStateException("DB down")
            Then("무료 지도를 고른다") {
                val service = serviceAt("2026-12-27T03:00:00Z", loads)
                repeat(2) { service.execute("token") shouldBe null }
                verify(exactly = 2) { loads.increaseBelow(any(), any(), any()) }
            }
        }
    }
    Given("operational short circuits") {
        val fixedClock = Clock.fixed(Instant.parse("2026-12-29T00:00:00Z"), ZoneId.of("UTC"))
        When("paid maps are disabled") {
            val loads = mockk<MapLoadRepositoryPort>()
            val visitors = mockk<VisitorCheckPort>()
            val meters = SimpleMeterRegistry()
            Then("no visitor or database calls occur and the reason is counted") {
                val service = MapLoadService(loads, visitors, fixedClock, false, meters)
                service.execute("token") shouldBe null
                verify(exactly = 0) { visitors.isPerson(any()) }
                verify(exactly = 0) { loads.increaseBelow(any(), any(), any()) }
                meters.counter("place.map.gate", "reason", "disabled").count() shouldBe 1.0
            }
        }
        When("a month is confirmed exhausted") {
            val loads = mockk<MapLoadRepositoryPort>()
            val visitors = mockk<VisitorCheckPort>()
            every { visitors.isPerson(any()) } returns true
            every { loads.increaseBelow(any(), any(), any()) } returns false
            val service = MapLoadService(loads, visitors, fixedClock)
            Then("subsequent requests avoid both dependencies") {
                repeat(10) { service.execute("token") shouldBe null }
                verify(exactly = 1) { visitors.isPerson(any()) }
                verify(exactly = 1) { loads.increaseBelow(any(), any(), any()) }
            }
        }
        When("KST rolls over with a UTC clock") {
            var now = Instant.parse("2026-12-31T14:59:59Z")
            val clock = object : Clock() {
                override fun getZone() = ZoneId.of("UTC")
                override fun withZone(zone: ZoneId): Clock = object : Clock() {
                    override fun getZone() = zone
                    override fun withZone(zone: ZoneId) = this
                    override fun instant() = now
                }
                override fun instant() = now
            }
            val loads = mockk<MapLoadRepositoryPort>()
            every { loads.increaseBelow(any(), YearMonth.of(2026, 12), any()) } returns false
            every { loads.increaseBelow(any(), YearMonth.of(2027, 1), any()) } returns true
            val service = MapLoadService(loads, { true }, clock)
            Then("the new month retries instead of retaining exhaustion") {
                service.execute("token") shouldBe null
                now = Instant.parse("2026-12-31T15:00:00Z")
                service.execute("token") shouldBe PaidMapProvider.NAVER
            }
        }
        When("an older request finishes after the new month is exhausted") {
            val started = java.util.concurrent.CountDownLatch(1)
            val release = java.util.concurrent.CountDownLatch(1)
            val calls = java.util.concurrent.atomic.AtomicInteger()
            val now = java.util.concurrent.atomic.AtomicReference(Instant.parse("2026-12-31T14:59:59Z"))
            val clock = object : Clock() {
                override fun getZone() = ZoneId.of("Asia/Seoul")
                override fun withZone(zone: ZoneId) = this
                override fun instant() = now.get()
            }
            val loads = object : MapLoadRepositoryPort {
                override fun increaseBelow(provider: PaidMapProvider, month: YearMonth, limit: Long): Boolean {
                    calls.incrementAndGet()
                    if (month == YearMonth.of(2026, 12)) {
                        started.countDown()
                        check(release.await(5, java.util.concurrent.TimeUnit.SECONDS))
                    }
                    return false
                }
            }
            val service = MapLoadService(loads, { true }, clock)
            Then("the old rejection cannot erase the new month's cache") {
                val older = java.util.concurrent.CompletableFuture.supplyAsync { service.execute("token") }
                try {
                    started.await(5, java.util.concurrent.TimeUnit.SECONDS) shouldBe true
                    now.set(Instant.parse("2026-12-31T15:00:00Z"))
                    service.execute("token") shouldBe null
                } finally {
                    release.countDown()
                }
                older.get(5, java.util.concurrent.TimeUnit.SECONDS) shouldBe null
                service.execute("token") shouldBe null
                calls.get() shouldBe 2
            }
        }
        When("visitor verification throws") {
            val loads = mockk<MapLoadRepositoryPort>()
            val visitors = mockk<VisitorCheckPort>()
            every { visitors.isPerson(any()) } throws IllegalStateException("unavailable")
            Then("OPEN is returned without a database call") {
                MapLoadService(loads, visitors, fixedClock).execute("token") shouldBe null
                verify(exactly = 0) { loads.increaseBelow(any(), any(), any()) }
            }
        }
    }

})
