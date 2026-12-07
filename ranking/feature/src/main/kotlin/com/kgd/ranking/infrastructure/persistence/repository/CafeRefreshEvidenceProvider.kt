package com.kgd.ranking.infrastructure.persistence.repository

import com.kgd.ranking.application.cafe.dto.*
import org.springframework.stereotype.Component
import tools.jackson.databind.json.JsonMapper
import java.time.LocalDate
import java.time.ZoneId

/** No process cache: each public query sees the committed revocation/observation state. */
@Component
class CafeRefreshEvidenceProvider(private val records: RankingAdminRecordRepository, private val mapper: JsonMapper) {
    @Volatile private var cachedPayload: String? = null
    @Volatile private var cached: List<CafeRefreshMilkRecord> = emptyList()
    @Synchronized private fun snapshot(payload: String?): List<CafeRefreshMilkRecord> {
        if (payload == null) return emptyList()
        if (payload != cachedPayload) {
            cached = mapper.readValue(payload, object : tools.jackson.core.type.TypeReference<List<CafeRefreshMilkRecord>>() {})
            cachedPayload = payload
        }
        return cached
    }
    internal fun products(): List<CafeMilkEvidence.Product> {
        val today = LocalDate.now(ZoneId.of("Asia/Seoul"))
        fun fresh(date: LocalDate) = !date.isAfter(today) && !date.isBefore(today.minusDays(21))
        val payload = records.findById("cafe-milk-view").orElse(null)?.payload
        val dynamic = snapshot(payload)
        val shadowed = dynamic.mapNotNull { it.evidence.drinkKey }.toSet()
        val base = CafeMilkEvidence.products.filter { fresh(LocalDate.parse(it.checkedAt)) }.mapNotNull { product ->
            product.copy(recipes = product.recipes.filter { it.drinkKey !in shadowed }).takeIf { it.recipes.isNotEmpty() }
        }
        return base + dynamic.mapNotNull { record ->
            val e = record.evidence
            if (!fresh(e.checkedAt) || e.status !in setOf("verified", "unavailable", "native") || e.scope != "recipe") return@mapNotNull null
            CafeMilkEvidence.Product(record.brandSlug, e.sourceUrl, e.checkedAt.toString(), e.status, e.options, e.nativeMilk,
                listOf(CafeMilkEvidence.Recipe(requireNotNull(e.drinkKey), e.temperature, e.sizeLabel, e.volumeMl,
                    lactoseFreeRecipeKey = e.lactoseFreeRecipeKey, oatRecipeKey = e.oatRecipeKey,
                    strict = true, kcal = e.kcal, sugarG = e.sugarG, caffeineMg = e.caffeineMg, caffeineStatus = e.caffeineStatus)))
        }
    }
}
