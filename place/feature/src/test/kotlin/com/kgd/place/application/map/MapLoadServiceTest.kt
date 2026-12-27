package com.kgd.place.application.map

import com.kgd.place.application.map.port.MapLoadRepositoryPort
import com.kgd.place.application.map.service.MapLoadService
import com.kgd.place.domain.map.model.PaidMapProvider
import io.kotest.assertions.throwables.shouldThrow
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
            Then("고르지 않고 예외를 그대로 낸다") {
                shouldThrow<IllegalStateException> { serviceAt("2026-12-27T03:00:00Z", loads).execute("token") }
            }
        }
    }
})
