package com.kgd.ranking

import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.application.cafe.port.*
import com.kgd.ranking.application.cafe.service.CafeStoreSyncService
import io.kotest.assertions.throwables.shouldThrow
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.*
import java.time.Instant

class CafeStoreSyncServiceTest : BehaviorSpec({
    val stores = mockk<CafeStoreRepositoryPort>()
    val index = mockk<CafeStoreIndexPort>()
    val lookup = mockk<CafeStoreLookupPort>(relaxed = true)
    val service = CafeStoreSyncService(stores, index, lookup)
    val province = CafeArea("1100000000", "서울", "PROVINCE", null, 37.5, 127.0, "https://www.data.go.kr/reference")
    fun store(key: String) = CafeStoreRecord(key, "starbucks", "스타벅스", "스타벅스", "강남점", "서울 강남구", 37.5, 127.0, "1168000000", "CONFIRMED", mapOf("unknown" to "raw"))
    beforeTest { clearMocks(stores, index, lookup) }

    Given("저장할 전국 매장") {
        Then("덜 받은 판과 시험용 자료는 저장하지 않는다") {
            val partial = CafeStoreSnapshot("v2", false, null, Instant.now(), "v1", listOf(store("a")), listOf(province), 2, 1)
            shouldThrow<IllegalArgumentException> { service.sync(partial) }
            shouldThrow<IllegalArgumentException> { service.sync(partial.copy(complete = true, sourceTotal = 1, stores = listOf(store("SAMPLE-1")))) }
            verify(exactly = 0) { stores.replace(any()) }
        }
    }
    Given("저장이 끝난 매장의 색인") {
        Then("마지막 키 다음부터 이어 읽어 전부 색인하고, 색인을 바꾼 뒤에 캐시를 비운다") {
            val sent = mutableListOf<String>()
            every { stores.visibleAfter("", any()) } returns listOf(store("a"), store("b"))
            every { stores.visibleAfter("b", any()) } returns listOf(store("c"))
            every { stores.visibleAfter("c", any()) } returns emptyList()
            every { index.rebuild(any()) } answers { firstArg<Sequence<List<CafeStoreRecord>>>().flatten().forEach { sent += it.storeKey }; sent.size }
            service.index() shouldBe 3
            sent shouldBe listOf("a", "b", "c")
            verifyOrder { index.rebuild(any()); lookup.refresh() }
        }
        Then("색인이 실패하면 캐시를 비우지 않아 기준 시각과 매장이 이전 판으로 함께 남는다") {
            every { stores.visibleAfter(any(), any()) } returns emptyList()
            every { index.rebuild(any()) } throws IllegalStateException("down")
            shouldThrow<IllegalStateException> { service.index() }
            verify(exactly = 0) { lookup.refresh() }
        }
    }
})
