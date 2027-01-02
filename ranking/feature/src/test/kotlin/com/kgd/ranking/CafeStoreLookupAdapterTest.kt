package com.kgd.ranking

import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.application.cafe.port.CafeStoreRepositoryPort
import com.kgd.ranking.infrastructure.opensearch.CafeStoreLookupAdapter
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.*
import org.springframework.dao.QueryTimeoutException
import org.springframework.data.redis.core.StringRedisTemplate
import org.springframework.data.redis.core.ValueOperations
import tools.jackson.module.kotlin.jacksonObjectMapper
import java.time.Duration
import java.time.Instant
import java.time.LocalDate

class CafeStoreLookupAdapterTest : BehaviorSpec({
    val stores = mockk<CafeStoreRepositoryPort>()
    val redis = mockk<StringRedisTemplate>()
    val values = mockk<ValueOperations<String, String>>()
    val kept = mutableMapOf<String, String>()
    val lookup = CafeStoreLookupAdapter(stores, mockk(), redis, jacksonObjectMapper())
    val meta = CafeSnapshotMeta("v1", LocalDate.parse("2026-12-01"), Instant.parse("2027-01-01T19:00:00Z"), Instant.parse("2027-01-01T19:03:00.123456Z"), "r1")
    val seoul = CafeArea("1100000000", "서울", "PROVINCE", null, 37.5, 127.0, "https://a.example", sourceAsOf = LocalDate.parse("2026-10-19"))
    val jongno = seoul.copy(code = "1111000000", name = "종로구", level = "DISTRICT", parentCode = seoul.code)
    val gangnam = jongno.copy(code = "1168000000", name = "강남구")
    beforeTest {
        kept.clear(); clearMocks(stores, redis, values)
        every { redis.opsForValue() } returns values
        every { values.get(any()) } answers { kept[firstArg()] }
        every { values.set(any(), any(), any<Duration>()) } answers { kept[firstArg()] = secondArg() }
        every { redis.delete(any<Collection<String>>()) } answers { firstArg<Collection<String>>().count { kept.remove(it) != null }.toLong() }
        every { stores.metadata() } returns meta
        every { stores.areas() } returns listOf(gangnam, seoul, jongno)
        every { stores.storeCounts() } returns mapOf("mega" to 3L)
    }
    Given("Redis 에 담아 두는 매장 정보") {
        Then("처음 한 번만 저장소를 읽고, 다시 읽어도 같은 값이다") {
            repeat(2) {
                lookup.metadata() shouldBe meta
                lookup.areas(null) shouldBe listOf(seoul)
                lookup.areas(seoul.code) shouldBe listOf(jongno, gangnam)
                lookup.area(gangnam.code) shouldBe gangnam
                lookup.storeCounts() shouldBe mapOf("mega" to 3L)
            }
            verify(exactly = 1) { stores.metadata(); stores.areas(); stores.storeCounts() }
            verify { values.set(any(), any(), match<Duration> { it > Duration.ZERO }) }
        }
        Then("비우면 저장소의 새 값을 읽는다") {
            lookup.metadata(); lookup.areas(null); lookup.storeCounts()
            every { stores.metadata() } returns meta.copy(version = "v2")
            every { stores.areas() } returns emptyList()
            every { stores.storeCounts() } returns mapOf("mega" to 4L)
            lookup.metadata()!!.version shouldBe "v1"
            lookup.refresh()
            lookup.metadata()!!.version shouldBe "v2"
            lookup.areas(null) shouldBe emptyList()
            lookup.storeCounts() shouldBe mapOf("mega" to 4L)
        }
        Then("아직 수집 전이라 비어 있으면 그 상태를 담아 두지 않는다") {
            every { stores.metadata() } returns null
            every { stores.areas() } returns emptyList()
            lookup.metadata() shouldBe null
            lookup.areas(null) shouldBe emptyList()
            kept shouldBe emptyMap()
        }
        Then("Redis 가 답하지 않으면 저장소에서 읽는다") {
            every { values.get(any()) } throws QueryTimeoutException("down")
            every { values.set(any(), any(), any<Duration>()) } throws QueryTimeoutException("down")
            lookup.metadata() shouldBe meta
            lookup.area(jongno.code) shouldBe jongno
        }
    }
})
