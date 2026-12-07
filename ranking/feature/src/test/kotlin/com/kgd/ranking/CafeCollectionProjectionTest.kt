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
    val store = mapOf<String, Any?>("kind" to "milk_scope_observation", "scope" to "store", "subjectBrandSlug" to "coffeebean", "observedAvailability" to "listed-at-store", "observedOptions" to listOf("soy"), "checkedAt" to "2026-12-07", "sourceUrl" to "https://www.coffeebeankorea.com/store/store_mobile_popup.asp?StoreNo=140", "storeId" to "140")
    Given("public option evidence") {
        Then("keeps single-store scope and rejects another brand, unsafe links, invalid dates and manual records") {
            CafeCollectionProjection.of(observation("coffeebean", store, store + ("sourceUrl" to "https://evil.example/"), store + ("checkedAt" to "2035-01-01"), store + ("observedAvailability" to "manual-review"))).options.size shouldBe 1
            CafeCollectionProjection.of(observation("mammothexpress", store)).options shouldBe emptyList()
            CafeCollectionProjection.of(observation("coffeebean", store)).options.single().storeId shouldBe "140"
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
