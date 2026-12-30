package com.kgd.ranking.application.cafe.service

import com.kgd.ranking.domain.cafe.model.CafeAlternativeMilk
import com.kgd.ranking.domain.cafe.model.CafeBrandSearch
import com.kgd.ranking.domain.cafe.model.CafeMatchReason
import com.kgd.ranking.domain.cafe.model.CafeNameSuggestions
import com.kgd.ranking.domain.cafe.model.CafeQueryIntent
import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.application.cafe.port.CafeDrinkRepositoryPort
import com.kgd.ranking.application.cafe.port.CafeStoreRepositoryPort
import com.kgd.ranking.application.cafe.usecase.GetCafeDrinksUseCase
import com.kgd.ranking.application.cafe.usecase.SyncCafeDrinksUseCase
import org.springframework.stereotype.Service
import org.springframework.transaction.annotation.Transactional

@Service
class CafeDrinkService(private val repository: CafeDrinkRepositoryPort, private val adminIngest: com.kgd.ranking.application.admin.usecase.CafeAdminIngestUseCase? = null, private val stores: CafeStoreRepositoryPort? = null) : SyncCafeDrinksUseCase, GetCafeDrinksUseCase {
    override fun execute(request: CafeDrinkBulkRequest): CafeDrinkBulkResult {
        adminIngest?.let { return it.sync(request) }
        val drinks = request.drinks.map { it.toDomain() }
        require(drinks.all { it.brandSlug.isNotBlank() && it.menuName.isNotBlank() }) { "Brand and menu required" }
        require(drinks.distinctBy { listOf(it.brandSlug, it.menuName, it.temperature.orEmpty(), it.sizeLabel.orEmpty(), it.caffeineStatus.name) }.size == drinks.size) {
            "Duplicate brand/menu/temperature/size/caffeineStatus"
        }
        val brands = drinks.map { it.brandSlug }.toSet()
        if (brands.isNotEmpty()) {
            repository.deleteByBrands(brands)
            repository.saveAll(drinks)
        }
        return CafeDrinkBulkResult(drinks.size, brands)
    }

    // 수집 주기는 주 단위라 화면마다 부르는 목록은 잠깐 보관해도 내용이 같다.
    private val storeCountList = Kept(LIST_TTL_MILLIS) { stores?.storeCounts().orEmpty() }
    private val brandList = Kept(LIST_TTL_MILLIS) { storeCountList.get().let { counts -> repository.brands().map { it.copy(storeCount = counts[it.brandSlug] ?: 0) } } }
    private val sharedNameList = Kept(LIST_TTL_MILLIS) { repository.sharedNames(2).map { it.drinkName to it.brandCount } }

    /** 검색어 속 온도·디카페인·무설탕 낱말을 조건으로 옮긴다. 화면에서 직접 고른 조건이 있으면 그쪽을 따른다. */
    private fun interpreted(query: CafeDrinkQuery): CafeDrinkQuery {
        val intent = CafeQueryIntent.of(query.q ?: return query)
        return query.copy(q = intent.text, temperature = query.temperature ?: intent.temperature,
            caffeine = query.caffeine ?: intent.caffeine.takeIf { query.caffeineStatus.isEmpty() }, maxSugar = query.maxSugar ?: intent.maxSugar)
    }
    private fun suggesting(page: CafeDrinkPage, query: CafeDrinkQuery): CafeDrinkPage {
        val typed = query.q?.takeIf { it.isNotBlank() } ?: return page
        if (page.totalElements > 0 || query.page > 0) return page
        val menu = CafeBrandSearch.split(typed)?.second?.takeIf { it.isNotBlank() }
        return page.copy(suggestions = CafeNameSuggestions.similar(menu ?: typed, sharedNameList.get(), includeSame = menu != null))
    }

    @Transactional("rankingTransactionManager", readOnly = true)
    override fun execute(query: CafeDrinkQuery) = interpreted(query).let { suggesting(repository.search(it), it) }
    @Transactional("rankingTransactionManager", readOnly = true)
    override fun find(drinkKey: String) = repository.find(drinkKey)
    @Transactional("rankingTransactionManager", readOnly = true)
    override fun names(q: String) = repository.names(CafeQueryIntent.of(q.take(120)).text.orEmpty())
    // 한 곳만 파는 이름까지 내주면 메뉴 전체 목록이 된다.
    @Transactional("rankingTransactionManager", readOnly = true)
    override fun sharedNames(minBrands: Int) = repository.sharedNames(minBrands.coerceAtLeast(2))
    @Transactional("rankingTransactionManager", readOnly = true)
    override fun compare(name: String, query: CafeDrinkQuery) = compareBy(name, interpreted(query))
    private fun compareBy(name: String, query: CafeDrinkQuery): List<CafeDrinkBrandVariants> {
        val rows = if (query.q.isNullOrBlank() && query.match == "all" && !query.includeRelated && !query.requiresAlternativeMilk && !query.nativeMilkOnly) repository.variants(name) else {
            val all = mutableListOf<CafeDrinkResponse>(); var page = 0
            do { val found = repository.search(query.copy(drinkName = name, page = page++, size = 200)); all += found.content } while (page * 200 < found.totalElements)
            all
        }
        val groups = rows.filter {
            (if (query.nativeMilkOnly) CafeAlternativeMilk.nativeQualifies(it.milkOptions?.status, it.milkOptions?.nativeMilk, query.milkOption) else !query.requiresAlternativeMilk || CafeAlternativeMilk.qualifies(it.milkOptions?.status, it.milkOptions?.options.orEmpty(), query.milkOption)) &&
            (query.brands.isEmpty() || it.brandSlug in query.brands) &&
                CafeQueryIntent.serves(it.temperature, query.temperature) &&
                (query.caffeineStatus.isEmpty() || it.caffeineStatus in query.caffeineStatus) &&
                (query.caffeine == null || when (query.caffeine) { "none" -> it.caffeineStatus.name in setOf("ZERO", "DECAF"); "zero" -> it.caffeineStatus.name == "ZERO"; "positive" -> it.caffeineStatus.name != "UNDISCLOSED" && it.caffeineMg?.signum() == 1; else -> it.caffeineStatus.name == "DECAF" }) &&
                (query.selectedGroups.isEmpty() || it.drinkGroup in query.selectedGroups) &&
                (query.sizeLabel == null || it.sizeLabel == query.sizeLabel) &&
                (query.maxKcal == null || it.kcal?.let { value -> value <= query.maxKcal } == true) &&
                (query.maxSugar == null || it.sugarG?.let { value -> value <= query.maxSugar } == true) &&
                (query.maxCaffeine == null || (it.caffeineStatus != com.kgd.ranking.domain.cafe.model.CaffeineStatus.UNDISCLOSED && it.caffeineMg?.let { value -> value <= query.maxCaffeine } == true))
        }.groupBy { it.brandSlug }.map { (brand, rows) ->
            val variants = selectVariants(rows, query)
            CafeDrinkBrandVariants(brand, variants.first().brandName, variants.first(), variants)
        }
        val order = metricOrder(query)
        return groups.sortedWith { a, b -> compareValues(tier(a.representative), tier(b.representative)).takeIf { it != 0 } ?: order.compare(a.representative, b.representative) }
    }
    /** Group the entire matching catalogue before sorting/paging; pages count brands. */
    @Transactional("rankingTransactionManager", readOnly = true)
    override fun grouped(query: CafeDrinkQuery) = groupedBy(interpreted(query))
    private fun groupedBy(query: CafeDrinkQuery): CafeDrinkPage {
        val all = mutableListOf<CafeDrinkResponse>()
        var page = 0
        do {
            val found = repository.search(query.copy(page = page, size = 200, brands = emptyList(), caffeine = if (query.caffeine == "decaf") null else query.caffeine))
            all += found.content
            page++
        } while (page * 200 < found.totalElements)
        val order = metricOrder(query)
        val eligible = all.filter { (if (query.nativeMilkOnly) CafeAlternativeMilk.nativeQualifies(it.milkOptions?.status, it.milkOptions?.nativeMilk, query.milkOption) else !query.requiresAlternativeMilk || CafeAlternativeMilk.qualifies(it.milkOptions?.status, it.milkOptions?.options.orEmpty(), query.milkOption)) && CafeQueryIntent.serves(it.temperature, query.temperature) && (query.caffeine != "decaf" || it.caffeineStatus == com.kgd.ranking.domain.cafe.model.CaffeineStatus.DECAF) }
        val excluded = all.map { it.brandSlug }.toSet() - eligible.map { it.brandSlug }.toSet()
        // A broad query (e.g. 라떼) should compare the same drink across cafes, so prefer names most cafes share.
        val coverage = eligible.groupBy { it.drinkName.ifBlank { it.menuName } }.mapValues { (_, rows) -> rows.map { it.brandSlug }.toSet().size }
        val brands = eligible.groupBy { it.brandSlug }.map { (slug, rows) ->
            val menus = rows.groupBy { it.drinkName.ifBlank { it.menuName } }.map { (_, variants) ->
                val sorted = selectVariants(variants, query)
                CafeDrinkBrandVariants(slug, sorted.first().brandName, sorted.first(), sorted)
            }.sortedWith(compareBy({ menuMatchRank(it.representative, query.q) }, { -(coverage[it.representative.drinkName.ifBlank { it.representative.menuName }] ?: 0) }, { compactName(it.representative.drinkName.ifBlank { it.representative.menuName }).length }, { it.representative.drinkName }, { it.representative.drinkKey }))
            CafeSearchBrand(slug, menus.first().brandName, menus)
        }.sortedWith { a, b -> compareValues(tier(a.menus.first().representative), tier(b.menus.first().representative)).takeIf { it != 0 } ?: order.compare(a.menus.first().representative, b.menus.first().representative) }
        val matching = brands.filter { query.brands.isEmpty() || it.brandSlug in query.brands }
        val slice = matching.drop(query.page * query.size).take(query.size)
        return suggesting(CafeDrinkPage(slice.map { it.menus.first().representative }, matching.size.toLong(), query.page, query.size,
            all.mapNotNull { it.sizeLabel }.distinct().sorted(), slice, matching.sumOf { it.menus.size },
            brands.map { CafeSearchBrandCount(it.brandSlug, it.brandName, it.menus.size) }, excluded.size), query)
    }

    /** 브랜드끼리 줄 세울 때, 같은 음료의 다른 표기(등록 별칭)는 이름이 같은 것과 한 묶음으로 본다. */
    private fun tier(row: CafeDrinkResponse) = if (row.matchReason == CafeMatchReason.REGISTERED_ALIAS) 0 else row.matchType?.ordinal ?: 3

    private fun compactName(name: String) = com.kgd.ranking.domain.cafe.model.CafeSearchNames.canonical(name)

    private fun menuMatchRank(row: CafeDrinkResponse, query: String?): Int {
        val name = row.drinkName.ifBlank { row.menuName }
        val q = query?.trim()?.takeIf { it.isNotEmpty() } ?: return 3
        return when {
            row.matchType != null -> row.matchType.ordinal
            name.equals(q, ignoreCase = true) -> 0
            compactName(name) == compactName(q) -> 1
            compactName(name).startsWith(compactName(q)) -> 2
            else -> 3
        }
    }

    /** Shared public serving policy for grouped search and exact-name comparison. */
    private fun selectVariants(rows: List<CafeDrinkResponse>, query: CafeDrinkQuery) =
        rows.sortedWith(representativeOrder(query.temperature))

    private fun representativeOrder(temperature: String?) = compareBy<CafeDrinkResponse>(
        { it.matchType?.ordinal ?: 3 },
        { if (it.caffeineStatus == com.kgd.ranking.domain.cafe.model.CaffeineStatus.DECAF) 1 else 0 },
        { if (it.temperature == (temperature ?: "ICE")) 0 else if (it.temperature in setOf("ICE", "HOT")) 1 else 2 },
        { it.cupVolumeMl?.takeIf { volume -> volume.signum() > 0 } ?: java.math.BigDecimal.valueOf(Long.MAX_VALUE) },
        { when (it.sizeLabel?.uppercase()?.substringBefore("(")) { "S", "SHORT" -> 0; "R", "REGULAR", "TALL", null, "" -> 1; "M" -> 2; "L", "LARGE", "GRANDE" -> 3; else -> 4 } },
        { it.sizeLabel.orEmpty() }, { it.drinkKey },
    )

    private fun metricOrder(query: CafeDrinkQuery): Comparator<CafeDrinkResponse> {
        val storeCounts = storeCountList.get()
        fun value(row: CafeDrinkResponse): Pair<java.math.BigDecimal, java.math.BigDecimal>? {
            // 비교에 넣을 수 없는 값은 수치를 밝히지 않은 것과 같이 맨 뒤로 보낸다.
            if (row.multiServing || (row.sugarDoubtful && query.sort !in setOf("caffeine", "kcal"))) return null
            val numerator = when (query.sort) { "caffeine" -> if (row.caffeineStatus == com.kgd.ranking.domain.cafe.model.CaffeineStatus.UNDISCLOSED) null else row.caffeineMg; "kcal" -> row.kcal; else -> row.sugarG } ?: return null
            val denominator = if (query.basis == "100ml" || query.sort == "sugarPer100ml") row.cupVolumeMl?.takeIf { it.signum() > 0 } ?: return null else java.math.BigDecimal.ONE
            return numerator to denominator
        }
        return Comparator { a, b ->
            val left = value(a); val right = value(b)
            val cmp = when { left == null && right == null -> 0; left == null -> 1; right == null -> -1; else -> (left.first * right.second).compareTo(right.first * left.second) * if (query.direction == "desc") -1 else 1 }
            // 수치가 같으면 매장이 많은 브랜드부터.
            cmp.takeIf { it != 0 } ?: compareValuesBy(a, b, { -(storeCounts[it.brandSlug] ?: 0L) }, { it.brandSlug }, { it.drinkName }, { it.drinkKey })
        }
    }
    @Transactional("rankingTransactionManager", readOnly = true)
    override fun groups() = repository.groups()
    @Transactional("rankingTransactionManager", readOnly = true)
    override fun brands() = brandList.get()

    private class Kept<T : Any>(private val ttlMillis: Long, private val load: () -> T) {
        @Volatile private var held: Pair<Long, T>? = null
        fun get(now: Long = System.currentTimeMillis()): T =
            held?.takeIf { now - it.first < ttlMillis }?.second ?: load().also { held = now to it }
    }
    private companion object { const val LIST_TTL_MILLIS = 300_000L }
}
