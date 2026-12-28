package com.kgd.ranking.application.cafe.dto

import com.kgd.ranking.domain.cafe.model.CaffeineStatus
import com.kgd.ranking.domain.cafe.model.VolumeSource
import java.math.BigDecimal
import java.time.Instant
import java.time.LocalDate

// Deliberately NOT data classes: generated toString/copy must never reveal user coordinates.
class CafeLocation(val kind: String, val lat: Double? = null, val lng: Double? = null, val areaCode: String? = null) {
    override fun toString() = "CafeLocation(redacted)"
}
class CafeNearbyRequest(
    val location: CafeLocation, val radiusKm: Double = 0.5,
    val group: String? = null, val q: String? = null, val brands: List<String> = emptyList(),
    val temperature: String? = null, val caffeineStatus: List<CaffeineStatus> = emptyList(),
    val maxSugar: BigDecimal? = null, val maxCaffeine: BigDecimal? = null,
    val basis: String = "serving", val sort: String = "distance", val direction: String = "asc",
    val selectedDrinkKeys: List<String> = emptyList(), val page: Int = 0, val size: Int = 20,
    val drinkName: String? = null, val caffeine: String? = null,
    val maxKcal: BigDecimal? = null, val sizeLabel: String? = null,
    val groups: List<String> = emptyList(),
    val storeBrands: List<String> = emptyList(),
    val groupByBrand: Boolean = false,
    val match: String = "all",
    val includeRelated: Boolean = false,
    val priorities: List<String> = emptyList(),
    val browseStores: Boolean = false,
    val verifiedAlternativeMilk: Boolean = false,
    val milkOption: String? = null,
) { override fun toString() = "CafeNearbyRequest(redacted)" }

data class CafeStoreRecord(
    val storeKey: String, val brandSlug: String?, val brandName: String?, val storeName: String,
    val branchName: String?, val address: String, val latitude: Double, val longitude: Double,
    val areaCode: String?, val mappingStatus: String, val raw: Map<String, Any?>,
    val missingRounds: Int = 0,
    val supplementSource: CafeStoreSupplementSource? = null,
    val sourceRecordKey: String? = null,
)
data class CafeArea(
    val code: String, val name: String, val level: String, val parentCode: String?,
    val latitude: Double?, val longitude: Double?, val centerSource: String,
    val coverage: String = "SUPPORTED", val sourceAsOf: LocalDate? = null,
    val codeSystem: String = "KR_SIGUNGU_UPPER_10",
)
data class CafeStoreSnapshot(
    val version: String, val complete: Boolean, val sourceAsOf: LocalDate?, val fetchedAt: Instant,
    val mappingRuleVersion: String, val stores: List<CafeStoreRecord>, val areas: List<CafeArea> = emptyList(),
    val sourceTotal: Int, val receivedTotal: Int,
)
data class CafeSnapshotMeta(val version: String, val sourceAsOf: LocalDate?, val fetchedAt: Instant, val projectionAsOf: Instant, val mappingRuleVersion: String)
data class CafeStoreSupplementSource(
    val sourceId: String, val label: String, val url: String, val sourceAsOf: LocalDate,
    val fetchedAt: Instant, val eligibleRecords: Int, val sourceRecords: Int, val districts: Int,
    val state: String = "CURRENT",
)
data class CafeNearbyCapability(val nearbyEnabled: Boolean, val reason: String, val sourceAsOf: LocalDate?, val fetchedAt: Instant?, val supplementSources: List<CafeStoreSupplementSource> = emptyList())
data class CafeCoverage(val status: String, val reason: String, val brands: List<String>)
data class CafeNearbyItem(
    val storeKey: String, val brandSlug: String, val brandName: String, val storeName: String,
    val branchName: String?, val address: String, val latitude: Double, val longitude: Double,
    val distanceM: Long, val mappingStatus: String, val selectedDrink: CafeDrinkResponse?,
    val variants: List<CafeDrinkResponse>, val selectionRequired: Boolean, val autoSelected: Boolean,
    val sourceAsOf: LocalDate?, val menuAvailability: String = "UNVERIFIED",
    val supplementSource: CafeStoreSupplementSource? = null, val sourceRecordKey: String? = null,
) {
    /** Query-only presentation; the source trade and branch names remain unchanged. */
    val displayName: String get() {
        val raw = storeName.trim()
        // SOHO splits operator names such as 커피빈코리아, leaving 코리아 where a branch belongs.
        val branch = branchName?.trim().orEmpty().takeUnless { it == "코리아" }.orEmpty()
        val aliases = STORE_ALIASES[brandSlug].orEmpty().sortedByDescending { it.length }
        val alias = aliases.firstOrNull { raw.startsWith(it, ignoreCase = true) }
            ?: return listOf(raw, branch).filter { it.isNotEmpty() }.distinct().joinToString(" · ")
        val remainder = raw.substring(alias.length).trim()
        val compactRemainder = remainder.replace(Regex("\\s+"), "")
        val compactBranch = branch.replace(Regex("\\s+"), "")
        val local = when {
            branch.isEmpty() -> remainder
            remainder.isEmpty() || compactRemainder == compactBranch -> branch
            compactRemainder.endsWith(compactBranch) -> remainder
            compactBranch.endsWith(compactRemainder) -> branch
            // Conflicting complete branches cannot safely be concatenated.
            remainder.endsWith("점") && branch.endsWith("점") -> return "$raw · $branch"
            remainder.endsWith("점") -> branch + remainder
            else -> remainder + branch
        }
        return listOf(brandName, local).filter { it.isNotBlank() }.joinToString(" ")
    }

    private companion object {
        val STORE_ALIASES = mapOf(
            "starbucks" to listOf("스타벅스 커피", "스타벅스커피", "스타벅스", "starbucks"),
            "mega" to listOf("메가MGC커피", "메가엠지씨커피", "메가엠지시커피", "메가엠지씨", "메가커피", "megamgccoffee", "megacoffee"),
            "compose" to listOf("컴포즈커피", "컴포즈", "composecoffee"),
            "paik" to listOf("빽다방", "paikdabang"),
            "ediya" to listOf("이디야커피", "이디야", "이디아커피", "이디아", "ediya"),
            "twosome" to listOf("투썸플레이스", "투섬플레이스", "투썸커피", "투썸", "atwosomeplace", "twosomeplace"),
            "theventi" to listOf("더벤티", "더밴티", "theventi"),
            "dunkin" to listOf("던킨도너츠", "던킨", "dunkindonuts", "dunkin"),
            "parisbaguette" to listOf("파리바게뜨", "파리바게트", "파리바게드", "파리바케뜨", "파리바케트", "parisbaguette"),
            "gongcha" to listOf("공차", "gongcha"),
            "paulbassett" to listOf("폴바셋", "바리스타폴바셋", "paulbassett"),
            "hollys" to listOf("할리스커피", "할리스", "hollyscoffee", "hollys"),
            "pascucci" to listOf("카페파스쿠찌", "파스쿠찌", "caffepascucci", "pascucci"),
            "uzi" to listOf("우지커피", "oozycoffee"),
            "mammoth" to listOf("매머드커피", "메머드커피", "mammothcoffee"),
            "mammothexpress" to listOf("매머드익스프레스", "메머드익스프레스", "매머드커피익스프레스", "메머드커피익스프레스", "mammothexpress"),
            "coffeebean" to listOf("커피빈", "coffeebean"),
            "dalkomm" to listOf("달콤커피", "dalkommcoffee", "dalkomm"),
            "coffeebanhada" to listOf("커피에반하다", "coffeebanhada"),
            "yogerpresso" to listOf("요거프레소", "yogerpresso"),
            "coffeebay" to listOf("커피베이", "coffeebay"),
            "banapresso" to listOf("바나프레소", "바나커피", "banapresso"),
            "coffeenine" to listOf("커피나인", "coffeenine"),
            "tenpercent" to listOf("텐퍼센트스페셜티커피", "텐퍼센트커피", "텐퍼센트", "tenpercentcoffee"),
            "tomntoms" to listOf("탐앤탐스커피", "탐앤탐스", "탐엔탐스커피", "탐엔탐스", "tomntoms"),
            "customcoffee" to listOf("커스텀커피", "customcoffee"),
            "touslesjours" to listOf("뚜레쥬르", "뚜레주르", "touslesjours"),
            "coffeeni" to listOf("커피니", "coffeeni"),
            "baekeok" to listOf("백억커피"),
            "angelinus" to listOf("엔제리너스커피", "엔제리너스", "엔젤리너스커피", "엔젤리너스", "angelinus"),
            "hasamdong" to listOf("하삼동커피", "하삼동"),
            "theliter" to listOf("더리터", "theliter"),
            "palgongtea" to listOf("팔공티", "palgongtea"),
            "droptop" to listOf("카페드롭탑", "드롭탑", "droptop"),
            "blushaak" to listOf("블루샥", "blushaak"),
            "cafegate" to listOf("카페게이트", "cafegate"),
            "dessert39" to listOf("디저트39", "디저트삼구", "dessert39"),
            "caffetiamo" to listOf("카페띠아모", "까페띠아모", "띠아모", "caffetiamo"),
            "caffebene" to listOf("카페베네", "까페베네", "caffebene"),
        )
    }
}
/** Public branch projection, intentionally without recipe/source payload repeated for every pin. */
data class CafeNearbyBranch(
    val storeKey: String, val brandSlug: String, val brandName: String, val displayName: String,
    val address: String, val latitude: Double, val longitude: Double, val distanceM: Long,
    val supplementSource: CafeStoreSupplementSource? = null, val sourceRecordKey: String? = null,
)
data class CafeNearbyBrandGroup(
    val brandSlug: String, val brandName: String, val selectedDrink: CafeDrinkResponse?,
    val variants: List<CafeDrinkResponse>, val branches: List<CafeNearbyBranch>,
)
data class CafeNearbyResult(
    val basis: String, val sort: String, val radiusKm: Double, val locationKind: String, val areaLabel: String?,
    val coverage: CafeCoverage, val storeSource: String, val storeSourceAsOf: LocalDate?, val storeFetchedAt: Instant,
    val projectionAsOf: Instant, val mappingRuleVersion: String, val totalStores: Int?, val matchedBrands: Int,
    val page: Int, val size: Int, val hasNext: Boolean, val items: List<CafeNearbyItem>,
    val nearbyStoresWithoutNutrition: Int = 0,
    val brandCounts: List<CafeSearchBrandCount> = emptyList(),
    val brandGroups: List<CafeNearbyBrandGroup> = emptyList(),
    val mapStores: List<CafeNearbyBranch> = emptyList(),
    val comparisonDrinks: List<CafeDrinkResponse> = emptyList(),
    val supplementSources: List<CafeStoreSupplementSource> = emptyList(),
    val comparisonScope: String = "ALL_ELIGIBLE_NEARBY_RECIPES",
    val comparisonMetrics: List<CafeNearbyComparisonMetric> = emptyList(),
)

/** Exact nutrition projection without repeated source, correction and recipe-detail payloads. */
data class CafeNearbyComparisonMetric(
    val drinkKey: String, val brandSlug: String, val brandName: String, val menuName: String, val drinkName: String,
    val temperature: String?, val sizeLabel: String?, val volumeMl: BigDecimal?, val cupVolumeMl: BigDecimal?,
    val volumeSource: VolumeSource, val caffeineStatus: CaffeineStatus,
    val sugarG: BigDecimal?, val caffeineMg: BigDecimal?, val kcal: BigDecimal?,
    val sugarPer100ml: BigDecimal?, val caffeinePer100ml: BigDecimal?, val kcalPer100ml: BigDecimal?,
) {
    companion object {
        fun of(row: CafeDrinkResponse) = CafeNearbyComparisonMetric(row.drinkKey, row.brandSlug, row.brandName,
            row.menuName, row.drinkName, row.temperature, row.sizeLabel, row.volumeMl, row.cupVolumeMl,
            row.volumeSource, row.caffeineStatus, row.sugarG, row.caffeineMg, row.kcal,
            row.sugarPer100ml, row.caffeinePer100ml, row.kcalPer100ml)
    }
}
