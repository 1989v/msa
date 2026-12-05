package com.kgd.ranking.infrastructure.persistence.adapter

import com.kgd.ranking.application.cafe.port.CafeSearchConceptPort
import com.kgd.ranking.domain.cafe.model.CafeSearchDictionary
import com.kgd.ranking.infrastructure.persistence.entity.RankingAdminRecord
import com.kgd.ranking.infrastructure.persistence.repository.RankingAdminRecordRepository
import org.springframework.stereotype.Component
import tools.jackson.databind.json.JsonMapper

/** V6 already provides durable independent records and a shared control lock: no new DDL required. */
@Component
class CafeSearchConceptAdapter(private val records: RankingAdminRecordRepository, private val mapper: JsonMapper) : CafeSearchConceptPort {
    override fun dictionary(): CafeSearchDictionary = records.findById(ID).orElse(null)?.let {
        mapper.readValue(it.payload, CafeSearchDictionary::class.java)
    } ?: CafeSearchDictionary()
    override fun save(dictionary: CafeSearchDictionary) {
        val payload = mapper.writeValueAsString(dictionary)
        val row = records.findById(ID).orElse(null)
        if (row == null) records.save(RankingAdminRecord(ID, "CAFE_CONCEPT", payload)) else row.replace(payload)
    }
    companion object { private const val ID = "cafe-search-dictionary" }
}
