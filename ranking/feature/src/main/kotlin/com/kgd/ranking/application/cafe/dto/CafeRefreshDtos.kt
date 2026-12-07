package com.kgd.ranking.application.cafe.dto

import java.math.BigDecimal
import java.time.Instant
import java.time.LocalDate

data class CafeRefreshRow(val newRow: CafeDrinkUpsertItem? = null, val drinkKey: String? = null,
    val fields: Map<String, String?> = emptyMap(), val rawNutrition: Map<String, String>? = null,
    val sourceUrl: String? = null, val checkedAt: LocalDate? = null)
data class CafeRefreshMilk(val drinkKey: String? = null, val sourceUrl: String, val checkedAt: LocalDate,
    val status: String, val options: List<String> = emptyList(), val quote: String, val scope: String = "recipe",
    val temperature: String? = null, val sizeLabel: String? = null, val volumeMl: BigDecimal? = null,
    val kcal: BigDecimal? = null, val sugarG: BigDecimal? = null, val caffeineMg: BigDecimal? = null,
    val caffeineStatus: String? = null, val nativeMilk: String? = null,
    val lactoseFreeRecipeKey: String? = null, val oatRecipeKey: String? = null)
data class CafeRefreshRequest(val runId: String, val brandSlug: String, val status: String,
    val menuStatus: String = status, val milkStatus: String = status,
    val rows: List<CafeRefreshRow> = emptyList(), val milk: List<CafeRefreshMilk> = emptyList(),
    val observations: List<Map<String, Any?>> = emptyList(), val details: Map<String, Any?> = emptyMap())
data class CafeRefreshResult(val runId: String, val brandSlug: String, val status: String, val menuStatus: String,
    val milkStatus: String, val observedRows: Int, val changedRows: Int, val unchangedRows: Int,
    val reviewRows: Int, val publishedMilk: Int, val observations: Int, val fingerprint: String,
    val finishedAt: Instant = Instant.now(), val errors: List<String> = emptyList())
data class CafeRefreshObservation(val result: CafeRefreshResult, val details: Map<String, Any?>,
    val observations: List<Map<String, Any?>>)
data class CafeRefreshMilkRecord(val brandSlug: String, val evidence: CafeRefreshMilk)

/** Bounded public collection status, independent of exact recipe suitability. */
data class CafeCollectionBrand(val brandSlug: String, val finishedAt: Instant, val menuStatus: String,
    val milkStatus: String, val changedRows: Int, val publishedMilk: Int, val options: List<CafeCollectionOption>)
data class CafeCollectionOption(val scope: String, val options: List<String>, val availability: String,
    val checkedAt: LocalDate, val sourcePublishedAt: LocalDate?, val sourceUrl: String,
    val storeId: String? = null, val storeName: String? = null, val coverage: String? = null, val menuName: String? = null, val storeUrl: String? = null)
