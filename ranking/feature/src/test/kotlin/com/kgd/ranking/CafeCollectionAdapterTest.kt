package com.kgd.ranking

import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.infrastructure.persistence.adapter.CafeCollectionAdapter
import com.kgd.ranking.infrastructure.persistence.entity.RankingAdminRecord
import com.kgd.ranking.infrastructure.persistence.repository.RankingAdminRecordRepository
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.*
import tools.jackson.databind.json.JsonMapper
import java.time.Instant

class CafeCollectionAdapterTest : BehaviorSpec({
    Given("a public collection read") {
        Then("reads compact records without loading full audit observations") {
            val records = mockk<RankingAdminRecordRepository>()
            val mapper = JsonMapper.builder().findAndAddModules().build()
            val brand = CafeCollectionBrand("starbucks", Instant.parse("2026-12-07T00:00:00Z"), "partial", "unknown", 0, 0, emptyList())
            every { records.findByKind("CAFE_COLLECTION_VIEW") } returns listOf(RankingAdminRecord("public", "CAFE_COLLECTION_VIEW", mapper.writeValueAsString(brand)))
            CafeCollectionAdapter(records, mapper).latest() shouldBe listOf(brand)
            verify(exactly = 0) { records.findByKind("CAFE_REFRESH_LATEST") }
        }
        Then("loads legacy observations once and sees compact records on subsequent requests") {
            val records = mockk<RankingAdminRecordRepository>()
            val mapper = JsonMapper.builder().findAndAddModules().build()
            every { records.findByKind("CAFE_COLLECTION_VIEW") } returns emptyList()
            every { records.findByKind("CAFE_REFRESH_LATEST") } returns emptyList()
            val reader = CafeCollectionAdapter(records, mapper)
            reader.latest() shouldBe emptyList()
            reader.latest() shouldBe emptyList()
            verify(exactly = 1) { records.findByKind("CAFE_REFRESH_LATEST") }
        }
    }
})
