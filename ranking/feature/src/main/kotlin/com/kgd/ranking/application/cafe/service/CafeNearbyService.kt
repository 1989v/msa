package com.kgd.ranking.application.cafe.service

import com.kgd.ranking.domain.cafe.model.CafeAlternativeMilk
import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.application.cafe.port.CafeDrinkRepositoryPort
import com.kgd.ranking.application.cafe.port.CafeStoreRepositoryPort
import com.kgd.ranking.application.cafe.port.CafeStoreSupplementPort
import com.kgd.ranking.application.cafe.usecase.*
import com.kgd.ranking.domain.cafe.model.VolumeSource
import com.kgd.ranking.domain.cafe.model.CafeGeo
import com.kgd.ranking.domain.cafe.model.CafeQueryIntent
import com.kgd.ranking.domain.cafe.model.CaffeineStatus
import org.springframework.beans.factory.annotation.Value
import org.springframework.stereotype.Service
import org.springframework.transaction.annotation.Transactional
import java.math.BigDecimal
import java.time.Clock
import java.time.LocalDate
import java.time.temporal.ChronoUnit

@Service
class CafeNearbyService(
    private val stores: CafeStoreRepositoryPort, private val drinks: CafeDrinkRepositoryPort,
    @Value("\${ranking.cafe.nearby-verified:false}") private val verified: Boolean = false,
    private val supplement: CafeStoreSupplementPort = CafeStoreSupplementPort.EMPTY,
) : GetCafeNearbyUseCase, SyncCafeStoresUseCase {
    private val clock = Clock.systemUTC()
    private fun age(meta: CafeSnapshotMeta) = ChronoUnit.DAYS.between(meta.sourceAsOf ?: meta.fetchedAt.atZone(clock.zone).toLocalDate(), LocalDate.now(clock))
    @Transactional("rankingTransactionManager", readOnly = true)
    override fun capability(): CafeNearbyCapability {
        val meta = stores.metadata()
        val regionsReady = stores.areas(null).isNotEmpty()
        val enabled = verified && regionsReady && meta != null && age(meta) <= 90
        return CafeNearbyCapability(enabled, when { meta == null -> "SOURCE_NOT_READY"; !verified -> "VALIDATION_PENDING"; !regionsReady -> "AREAS_NOT_READY"; age(meta) > 90 -> "EXPIRED"; age(meta) > 45 -> "STALE"; else -> "READY" }, meta?.sourceAsOf, meta?.fetchedAt, listOfNotNull(supplement.source()))
    }
    @Transactional("rankingTransactionManager", readOnly = true)
    override fun areas(parent: String?) = if (capability().nearbyEnabled) stores.areas(parent) else emptyList()

    @Transactional("rankingTransactionManager")
    override fun sync(snapshot: CafeStoreSnapshot): Int {
        require(snapshot.complete && snapshot.sourceTotal > 0 && snapshot.sourceTotal == snapshot.receivedTotal)
        require(snapshot.version.matches(Regex("[A-Za-z0-9._-]{1,80}")))
        require(snapshot.stores.isNotEmpty() && snapshot.stores.size <= 100000)
        require(snapshot.stores.distinctBy { it.storeKey }.size == snapshot.stores.size)
        require(snapshot.fetchedAt <= clock.instant().plusSeconds(300))
        require(snapshot.sourceAsOf == null || snapshot.sourceAsOf <= LocalDate.now(clock))
        require(snapshot.stores.all { it.storeKey.isNotBlank() && !it.storeKey.startsWith("SAMPLE") && it.latitude.isFinite() && it.longitude.isFinite() && it.latitude in 33.0..39.0 && it.longitude in 124.0..132.0 && it.mappingStatus in setOf("CONFIRMED", "REVIEW", "UNMAPPED") && (it.mappingStatus != "CONFIRMED" || it.brandSlug in BRANDS) && it.raw.isNotEmpty() })
        require(snapshot.areas.distinctBy { it.code }.size == snapshot.areas.size)
        require(snapshot.areas.filter { it.level == "DISTRICT" }.all { child -> snapshot.areas.any { it.code == child.parentCode && it.level == "PROVINCE" } })
        require(snapshot.areas.all { it.code.matches(Regex("[0-9]{10}")) && it.level in setOf("PROVINCE", "DISTRICT") && it.centerSource.startsWith("https://") && (it.latitude != null && it.longitude != null && it.latitude in 33.0..39.0 && it.longitude in 124.0..132.0) && (if (it.level == "DISTRICT") it.code.endsWith("00000") && it.parentCode == it.code.take(2) + "00000000" else it.code.drop(2) == "00000000") })
        return stores.replace(snapshot)
    }

    @Transactional("rankingTransactionManager", readOnly = true)
    /** 전국 검색과 같은 규칙으로 검색어 속 조건 낱말을 옮긴다. */
    private fun interpreted(r: CafeNearbyRequest): CafeNearbyRequest {
        val intent = CafeQueryIntent.of(r.q ?: return r)
        return CafeNearbyRequest(location = r.location, radiusKm = r.radiusKm, group = r.group, q = intent.text, brands = r.brands,
            temperature = r.temperature ?: intent.temperature, caffeineStatus = r.caffeineStatus, maxSugar = r.maxSugar ?: intent.maxSugar,
            maxCaffeine = r.maxCaffeine, basis = r.basis, sort = r.sort, direction = r.direction, selectedDrinkKeys = r.selectedDrinkKeys,
            page = r.page, size = r.size, drinkName = r.drinkName, caffeine = r.caffeine ?: intent.caffeine.takeIf { r.caffeineStatus.isEmpty() },
            maxKcal = r.maxKcal, sizeLabel = r.sizeLabel, groups = r.groups, storeBrands = r.storeBrands, groupByBrand = r.groupByBrand,
            match = r.match, includeRelated = r.includeRelated, priorities = r.priorities, browseStores = r.browseStores,
            verifiedAlternativeMilk = r.verifiedAlternativeMilk, milkOption = r.milkOption)
    }

    override fun search(request: CafeNearbyRequest): CafeNearbyResult {
        if (!capability().nearbyEnabled) throw CafeNearbyUnavailable()
        val r = interpreted(request)
        val filterOnly = r.group.isNullOrBlank() && r.groups.isEmpty() && r.drinkName.isNullOrBlank() && r.q.isNullOrBlank()
        val hasCriteria = r.verifiedAlternativeMilk || r.milkOption != null || r.maxSugar != null || r.maxCaffeine != null || r.maxKcal != null || r.caffeine != null || r.caffeineStatus.isNotEmpty() || r.temperature != null || r.sizeLabel != null || r.brands.isNotEmpty()
        if (r.radiusKm !in setOf(0.5, 1.0, 3.0) || r.page !in 0..1000 || r.size !in 1..50 || (r.brands + r.storeBrands).any { it !in BRANDS } || (r.q?.length ?: 0) > 120 || (r.drinkName?.length ?: 0) > 255 || r.selectedDrinkKeys.size > BRANDS.size || r.sort !in setOf("distance", "sugar", "caffeine", "kcal") || r.direction !in setOf("asc", "desc") || (filterOnly && !hasCriteria && !r.browseStores)) throw CafeNearbyInvalid()
        // Explicit distance-only discovery never scans or invents a default drink.
        if (r.browseStores && (!filterOnly || hasCriteria || r.selectedDrinkKeys.isNotEmpty() ||
                r.sort != "distance" || r.priorities.any { it != "distance:asc" })) throw CafeNearbyInvalid()
        val priorityPattern = Regex("((sugar|caffeine|kcal):(asc|desc)|distance:asc)")
        if (r.priorities.size > 4 || r.priorities.any { !it.matches(priorityPattern) } ||
            r.priorities.map { it.substringBefore(":") }.distinct().size != r.priorities.size
        ) throw CafeNearbyInvalid()
        val priorities = r.priorities.ifEmpty { listOf("${r.sort}:${if (r.sort == "distance") "asc" else r.direction}") }
        val query = try { CafeDrinkQuery(q = r.q, brands = r.brands, group = r.group, temperature = if (filterOnly) r.temperature else null, maxSugar = r.maxSugar, maxCaffeine = r.maxCaffeine, caffeine = r.caffeine, basis = r.basis, sort = if (r.sort == "distance") "sugar" else r.sort, caffeineStatus = r.caffeineStatus, maxKcal = r.maxKcal, sizeLabel = r.sizeLabel, groups = r.groups, match = r.match, includeRelated = r.includeRelated, verifiedAlternativeMilk = r.verifiedAlternativeMilk, milkOption = r.milkOption) } catch (_: IllegalArgumentException) { throw CafeNearbyInvalid() }
        val location = r.location
        val area = if (location.kind == "AREA") {
            if (location.lat != null || location.lng != null || location.areaCode == null) throw CafeNearbyInvalid()
            stores.area(location.areaCode) ?: throw CafeNearbyNotFound()
        } else null
        val lat: Double; val lng: Double
        if (area != null) { lat = area.latitude ?: throw CafeNearbyInvalid(); lng = area.longitude ?: throw CafeNearbyInvalid() }
        else {
            if (location.kind !in setOf("CURRENT", "MANUAL") || location.areaCode != null) throw CafeNearbyInvalid()
            lat = location.lat ?: throw CafeNearbyInvalid(); lng = location.lng ?: throw CafeNearbyInvalid()
            if (!lat.isFinite() || !lng.isFinite() || lat !in -90.0..90.0 || lng !in -180.0..180.0) throw CafeNearbyInvalid()
        }
        val meta = stores.metadata() ?: throw CafeNearbyUnavailable()
        val selected = r.selectedDrinkKeys.map { drinks.find(it) ?: throw CafeNearbyNotFound() }
        if (selected.distinctBy { it.brandSlug }.size != selected.size) throw CafeNearbyInvalid()
        // Read every candidate variant before sorting/paging. No first-page approximation.
        val variants = mutableListOf<CafeDrinkResponse>()
        if (r.browseStores) Unit
        else if (r.drinkName != null && r.q.isNullOrBlank() && r.match == "all" && !r.includeRelated && !query.requiresAlternativeMilk) variants += drinks.variants(r.drinkName)
        else { var page = 0; do { val found = drinks.search(query.copy(page = page, size = 200, drinkName = r.drinkName)); variants += found.content; page++ } while (page * 200 < found.totalElements) }
        val eligible = variants.filter { d ->
            (!query.requiresAlternativeMilk || CafeAlternativeMilk.qualifies(d.milkOptions?.status, d.milkOptions?.options.orEmpty(), query.milkOption)) &&
            (r.brands.isEmpty() || d.brandSlug in r.brands) && (query.selectedGroups.isEmpty() || d.drinkGroup in query.selectedGroups) &&
            CafeQueryIntent.serves(d.temperature, r.temperature) && (r.caffeineStatus.isEmpty() || d.caffeineStatus in r.caffeineStatus) &&
            (r.sizeLabel == null || d.sizeLabel == r.sizeLabel) &&
            (r.maxKcal == null || d.kcal?.let { it <= r.maxKcal } == true) &&
            (r.maxSugar == null || d.sugarG?.let { it <= r.maxSugar } == true) &&
            (r.maxCaffeine == null || (d.caffeineStatus != CaffeineStatus.UNDISCLOSED && d.caffeineMg?.let { it <= r.maxCaffeine } == true)) &&
            (r.caffeine == null || when (r.caffeine) { "none" -> d.caffeineStatus in setOf(CaffeineStatus.ZERO, CaffeineStatus.DECAF); "zero" -> d.caffeineStatus == CaffeineStatus.ZERO; "positive" -> d.caffeineStatus != CaffeineStatus.UNDISCLOSED && d.caffeineMg?.signum() == 1; else -> d.caffeineStatus == CaffeineStatus.DECAF })
        }.distinctBy { it.drinkKey }.groupBy { it.brandSlug }
        if (selected.any { d -> eligible[d.brandSlug]?.none { it.drinkKey == d.drinkKey } != false }) throw CafeNearbyInvalid()
        val latDelta = CafeGeo.latitudeDelta(r.radiusKm); val lngDelta = CafeGeo.longitudeDelta(r.radiusKm, lat)
        val candidateRows = if (lat in 33.0..39.0 && lng in 124.0..132.0) (stores.candidates(lat - latDelta, lat + latDelta, lng - lngDelta, lng + lngDelta, 5001) + supplement.candidates(lat - latDelta, lat + latDelta, lng - lngDelta, lng + lngDelta, 5001)) else emptyList()
        val limited = candidateRows.size > 5000
        fun item(s: CafeStoreRecord, drink: CafeDrinkResponse? = null, options: List<CafeDrinkResponse> = emptyList(), autoSelected: Boolean = false) = CafeNearbyItem(s.storeKey, s.brandSlug!!, s.brandName ?: s.storeName, s.storeName, s.branchName, s.address, s.latitude, s.longitude, CafeGeo.distanceM(lat, lng, s.latitude, s.longitude).toLong(), s.mappingStatus, drink, options, drink == null, autoSelected, s.supplementSource?.sourceAsOf ?: meta.sourceAsOf, supplementSource = s.supplementSource, sourceRecordKey = s.sourceRecordKey)
        val uniqueStores = CafeStoreIdentity.deduplicate(candidateRows.take(5000).filter { (!r.browseStores || (it.mappingStatus == "CONFIRMED" && it.brandSlug in BRANDS)) && CafeGeo.distanceM(lat, lng, it.latitude, it.longitude) <= r.radiusKm * 1000 }) { item(it).displayName }
        val withoutNutrition = if (r.browseStores) 0 else uniqueStores.count { s ->
            (r.brands.isEmpty() || s.brandSlug in r.brands) && eligible[s.brandSlug].isNullOrEmpty() &&
                CafeGeo.distanceM(lat, lng, s.latitude, s.longitude) <= r.radiusKm * 1000
        }
        fun drinkMetric(d: CafeDrinkResponse, metric: String): Pair<BigDecimal, BigDecimal>? {
            val value = when (metric) { "caffeine" -> if (d.caffeineStatus == CaffeineStatus.UNDISCLOSED) null else d.caffeineMg; "kcal" -> d.kcal; else -> d.sugarG } ?: return null
            return value to if (r.basis == "100ml") {
                if (d.volumeSource !in setOf(VolumeSource.ROW, VolumeSource.ADMIN_VERIFIED)) return null
                d.cupVolumeMl?.takeIf { it.signum() > 0 } ?: return null
            } else BigDecimal.ONE
        }
        fun compareNutrient(a: CafeDrinkResponse?, b: CafeDrinkResponse?, priority: String): Int {
            val metric = priority.substringBefore(":")
            val left = a?.let { drinkMetric(it, metric) }
            val right = b?.let { drinkMetric(it, metric) }
            return when {
                left == null && right == null -> 0
                left == null -> 1
                right == null -> -1
                else -> (left.first * right.second).compareTo(right.first * left.second) *
                    if (priority.endsWith(":desc")) -1 else 1
            }
        }
        val nutrientPriorities = priorities.filterNot { it.startsWith("distance:") }
        fun compareDrinks(a: CafeDrinkResponse?, b: CafeDrinkResponse?): Int =
            nutrientPriorities.firstNotNullOfOrNull { priority -> compareNutrient(a, b, priority).takeIf { it != 0 } } ?: 0
        // Broad criteria use one deterministic, eligible recipe per brand, computed once for all branches.
        // Keep the payload bounded: other recipes are explored through the common search controls.
        val defaults = if (filterOnly) eligible.mapValues { (_, options) -> options.minWithOrNull { a, b ->
            compareDrinks(a, b).takeIf { it != 0 } ?: a.drinkKey.compareTo(b.drinkKey)
        } } else emptyMap()
        val rows = uniqueStores.mapNotNull { s ->
            if (r.browseStores) return@mapNotNull item(s)
            val options = eligible[s.brandSlug] ?: return@mapNotNull null
            val distance = CafeGeo.distanceM(lat, lng, s.latitude, s.longitude)
            if (distance > r.radiusKm * 1000) return@mapNotNull null
            val explicit = options.firstOrNull { option -> selected.any { it.drinkKey == option.drinkKey } }
            val drink = explicit ?: if (filterOnly) defaults[s.brandSlug] else options.singleOrNull()
            item(s, drink, if (filterOnly) listOfNotNull(drink) else options.sortedWith(compareBy({ it.matchType?.ordinal ?: 3 }, { it.drinkKey })), explicit == null && drink != null)
        }
        val filtered = rows.filter { r.storeBrands.isEmpty() || it.brandSlug in r.storeBrands }
        val sorted = filtered.sortedWith { a, b ->
            val comparison = priorities.firstNotNullOfOrNull { priority ->
                val order = if (priority == "distance:asc") a.distanceM.compareTo(b.distanceM)
                    else compareNutrient(a.selectedDrink, b.selectedDrink, priority)
                order.takeIf { it != 0 }
            } ?: 0
            comparison.takeIf { it != 0 } ?: a.distanceM.compareTo(b.distanceM).takeIf { it != 0 } ?: a.brandSlug.compareTo(b.brandSlug).takeIf { it != 0 } ?: a.storeKey.compareTo(b.storeKey)
        }
        fun branch(store: CafeNearbyItem) = CafeNearbyBranch(store.storeKey, store.brandSlug, store.brandName, store.displayName, store.address, store.latitude, store.longitude, store.distanceM, store.supplementSource, store.sourceRecordKey)
        // Group the complete filtered radius before paging, so a busy brand cannot hide another brand.
        val groups = sorted.groupBy { it.brandSlug }.map { (slug, branches) ->
            val first = branches.first()
            CafeNearbyBrandGroup(slug, first.brandName, first.selectedDrink, first.variants, branches.sortedWith(compareBy({ it.distanceM }, { it.storeKey })).map(::branch))
        }
        val nearbyBrands = filtered.map { it.brandSlug }.toSet()
        val comparison = eligible.filterKeys { it in nearbyBrands }.values.flatten().distinctBy { it.drinkKey }
        val status = when { limited -> "LIMITED"; lat !in 33.0..39.0 || lng !in 124.0..132.0 -> "UNSUPPORTED"; age(meta) > 45 -> "STALE"; else -> "SUPPORTED" }
        return CafeNearbyResult(r.basis, r.sort, r.radiusKm, location.kind, area?.name, CafeCoverage(status, if (meta.sourceAsOf == null) "SOURCE_DATE_UNKNOWN; fetched-date age used" else "Nationwide source; mapped brands only", (if (r.browseStores) filtered.map { it.brandSlug }.distinct() else eligible.keys).sorted()), "소상공인시장진흥공단 상가정보", meta.sourceAsOf, meta.fetchedAt, meta.projectionAsOf, meta.mappingRuleVersion, if (limited) null else filtered.size, filtered.map { it.brandSlug }.distinct().size, r.page, r.size, (r.page + 1) * r.size < (if (r.groupByBrand) groups.size else filtered.size), if (r.groupByBrand) emptyList() else sorted.drop(r.page * r.size).take(r.size), nearbyStoresWithoutNutrition = withoutNutrition, brandCounts = rows.groupBy { it.brandSlug }.map { (slug, stores) -> CafeSearchBrandCount(slug, stores.first().brandName, stores.size) }.sortedBy { it.brandSlug }, brandGroups = if (r.groupByBrand) groups.drop(r.page * r.size).take(r.size) else emptyList(), mapStores = if (r.groupByBrand) sorted.map(::branch) else emptyList(), comparisonDrinks = comparison.take(2000), comparisonMetrics = comparison.map(CafeNearbyComparisonMetric::of), comparisonScope = if (limited) "PARTIAL_CANDIDATES" else "ALL_ELIGIBLE_NEARBY_RECIPES", supplementSources = listOfNotNull(supplement.source()))
    }
    companion object { val BRANDS = setOf("starbucks", "mega", "compose", "paik", "ediya", "twosome", "theventi", "dunkin", "parisbaguette", "gongcha", "paulbassett", "hollys", "pascucci", "uzi", "mammoth", "mammothexpress", "coffeebean", "dalkomm", "coffeebanhada", "yogerpresso", "coffeebay", "banapresso", "coffeenine", "tenpercent", "tomntoms", "customcoffee", "touslesjours", "coffeeni", "baekeok", "angelinus", "hasamdong", "theliter", "palgongtea", "droptop", "blushaak", "cafegate", "dessert39", "caffetiamo", "caffebene") }
}
