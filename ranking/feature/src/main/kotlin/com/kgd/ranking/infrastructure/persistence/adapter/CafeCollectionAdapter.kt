package com.kgd.ranking.infrastructure.persistence.adapter

import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.application.cafe.port.CafeCollectionPort
import com.kgd.ranking.application.cafe.service.CafeCollectionProjection
import com.kgd.ranking.infrastructure.persistence.repository.RankingAdminRecordRepository
import org.springframework.stereotype.Component
import tools.jackson.databind.json.JsonMapper

/** Public requests read compact records; old installations parse full latest evidence only once. */
@Component
class CafeCollectionAdapter(private val records: RankingAdminRecordRepository, private val mapper: JsonMapper) : CafeCollectionPort {
    @Volatile private var legacy: List<CafeCollectionBrand>? = null
    @Synchronized private fun fallback(): List<CafeCollectionBrand> = legacy ?: records.findByKind("CAFE_REFRESH_LATEST")
        .map { CafeCollectionProjection.of(mapper.readValue(it.payload, CafeRefreshObservation::class.java)) }
        .also { legacy = it }
    override fun latest(): List<CafeCollectionBrand> {
        val compact = records.findByKind("CAFE_COLLECTION_VIEW").map { mapper.readValue(it.payload, CafeCollectionBrand::class.java) }
        val old = if (compact.isEmpty()) fallback() else legacy.orEmpty()
        return (old + compact).associateBy { it.brandSlug }.values.map(CafeCollectionProjection::fresh).sortedBy { it.brandSlug }
    }
}
