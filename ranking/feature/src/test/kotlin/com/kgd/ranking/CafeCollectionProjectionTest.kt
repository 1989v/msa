package com.kgd.ranking

import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.application.cafe.service.CafeCollectionProjection
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import java.time.Instant

class CafeCollectionProjectionTest : BehaviorSpec({
    fun observation(brand: String, vararg options: Map<String, Any?>) = CafeRefreshObservation(
        CafeRefreshResult("run", brand, "partial", "partial", "unknown", 0, 0, 0, 0, 0, 0, "secret", Instant.parse("2026-12-07T00:00:00Z")),
        mapOf("private" to "secret"), options.toList())
    // 매장 단위 자료는 확인일이 최근 3주 안일 때만 남는다. 고정 날짜를 쓰면 그 기간이 지난 날부터 이 묶음이 실패한다.
    val store = mapOf<String, Any?>("kind" to "milk_scope_observation", "scope" to "store", "subjectBrandSlug" to "coffeebean", "observedAvailability" to "listed-at-store", "observedOptions" to listOf("soy"), "checkedAt" to java.time.LocalDate.now(java.time.ZoneId.of("Asia/Seoul")).toString(), "sourceUrl" to "https://www.coffeebeankorea.com/store/store_mobile_popup.asp?StoreNo=140", "storeId" to "140")
    Given("public option evidence") {
        Then("keeps single-store scope and rejects another brand, unsafe links, invalid dates and manual records") {
            CafeCollectionProjection.of(observation("coffeebean", store, store + ("sourceUrl" to "https://evil.example/"), store + ("checkedAt" to "2035-01-01"), store + ("observedAvailability" to "manual-review"))).options.size shouldBe 1
            CafeCollectionProjection.of(observation("mammothexpress", store)).options shouldBe emptyList()
            CafeCollectionProjection.of(observation("coffeebean", store)).options.single().storeId shouldBe "140"
        }
        Then("retains all discovered stores and validates their separate public links") {
            val stores = (1..70).map { store + mapOf("storeId" to "$it", "storeUrl" to "https://www.coffeebeankorea.com/store/store.asp?sNo=$it", "coverage" to "discovered-official-store-listings") }
            val result = CafeCollectionProjection.of(observation("coffeebean", *stores.toTypedArray()))
            result.options.size shouldBe 70
            result.options.first().storeUrl shouldBe "https://www.coffeebeankorea.com/store/store.asp?sNo=1"
            CafeCollectionProjection.of(observation("coffeebean", store + ("storeUrl" to "https://evil.example"))).options.single().storeUrl shouldBe null
        }
        Then("carries partial positives without renewing dates and expires or removes them independently") {
            val today = java.time.LocalDate.now(java.time.ZoneId.of("Asia/Seoul"))
            val old = CafeCollectionProjection.of(observation("coffeebean", store + ("checkedAt" to today.minusDays(20).toString())))
            val partial = observation("coffeebean")
            CafeCollectionProjection.of(partial, old).options.single().checkedAt shouldBe today.minusDays(20)
            val expired = old.copy(options = old.options.map { it.copy(checkedAt = today.minusDays(22)) })
            CafeCollectionProjection.of(partial, expired).options shouldBe emptyList()
            val removed = partial.copy(details = mapOf("storeCoverage" to "partial-official-listings", "storesWithoutSoy" to listOf("140")))
            CafeCollectionProjection.of(removed, old).options shouldBe emptyList()
            val full = partial.copy(result = partial.result.copy(milkStatus = "ok"))
            CafeCollectionProjection.of(full, old).options shouldBe emptyList()
            val renewed = observation("coffeebean", store + ("checkedAt" to today.toString()))
            CafeCollectionProjection.of(renewed, old).options.single().checkedAt shouldBe today
        }
        Then("publishes Ediya's selected report only as dated historical named products") {
            val selected = mapOf<String, Any?>("kind" to "milk_scope_observation", "scope" to "product", "subjectBrandSlug" to "ediya", "observedAvailability" to "historical-named-product", "observedOptions" to listOf("oat"), "menuName" to "카페라떼", "sourcePublishedAt" to "2023-03-14", "checkedAt" to "2026-12-07", "coverage" to "brand-newsroom-linked-report", "sourceUrl" to "https://www.ediya.com/C/contents/media.html?tb_name=media&bbs_section=view&idx=569")
            CafeCollectionProjection.of(observation("ediya", selected)).options.single().coverage shouldBe "brand-newsroom-linked-report"
            CafeCollectionProjection.of(observation("ediya", selected + ("observedAvailability" to "named-product-statement"))).options shouldBe emptyList()
            CafeCollectionProjection.of(observation("ediya", selected + ("sourceUrl" to "https://www.news1.kr/articles/4980677"))).options shouldBe emptyList()
            CafeCollectionProjection.of(observation("ediya", selected + ("sourcePublishedAt" to "2026-03-14"))).options shouldBe emptyList()
            CafeCollectionProjection.of(observation("ediya", selected + ("observedOptions" to listOf("soy")))).options shouldBe emptyList()
            CafeCollectionProjection.of(observation("ediya", selected + ("menuName" to "다른 라떼"))).options shouldBe emptyList()
        }
        Then("publishes named product statements without assigning a temperature or size") {
            val product = mapOf<String, Any?>("kind" to "milk_scope_observation", "scope" to "product", "subjectBrandSlug" to "starbucks", "observedAvailability" to "named-product-statement", "observedOptions" to listOf("soy"), "menuName" to "제주 말차 라떼", "sourcePublishedAt" to "2026-01-28", "checkedAt" to "2026-12-07", "sourceUrl" to "https://www.shinsegaegroupnewsroom.com/starbucks-tea-trend/")
            val result = CafeCollectionProjection.of(observation("starbucks", product))
            result.options.single().menuName shouldBe "제주 말차 라떼"
            result.options.single().scope shouldBe "product"
            CafeCollectionProjection.of(observation("starbucks", product - "menuName")).options shouldBe emptyList()
            CafeCollectionProjection.of(observation("starbucks", product - "sourcePublishedAt")).options shouldBe emptyList()
            CafeCollectionProjection.of(observation("starbucks", product + ("observedAvailability" to "historical-named-product"))).options.single().availability shouldBe "historical-named-product"
        }
        Then("preserves dated Starbucks policy as historical, never current recipe eligibility") {
            val policy = mapOf<String, Any?>("kind" to "brand-policy", "scope" to "brand", "status" to "verified", "temporalScope" to "historical", "options" to listOf("oat", "soy"), "sourcePublishedAt" to "2021-09-23", "checkedAt" to "2026-12-07", "sourceUrl" to "https://www.shinsegaegroupnewsroom.com/starbucks-oat-milk-mz-generation/")
            val public = CafeCollectionProjection.of(observation("starbucks", policy))
            public.options.single().availability shouldBe "historical-campaign-statement"
            public.options.single().sourcePublishedAt.toString() shouldBe "2021-09-23"
            CafeCollectionProjection.of(observation("starbucks", policy - "sourcePublishedAt")).options shouldBe emptyList()
        }
    }
})
