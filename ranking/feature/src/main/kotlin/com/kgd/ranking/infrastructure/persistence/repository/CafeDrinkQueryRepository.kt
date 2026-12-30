package com.kgd.ranking.infrastructure.persistence.repository

import com.kgd.ranking.domain.cafe.model.CafeAlternativeMilk
import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.domain.cafe.model.*
import com.kgd.ranking.application.cafe.port.CafeSearchConceptPort
import com.querydsl.core.types.dsl.CaseBuilder
import com.querydsl.core.types.dsl.BooleanExpression
import com.querydsl.core.types.dsl.Expressions
import com.kgd.ranking.infrastructure.persistence.entity.CafeEffectiveDrinkJpaEntity
import com.querydsl.core.BooleanBuilder
import com.querydsl.core.types.dsl.PathBuilder
import com.querydsl.jpa.impl.JPAQueryFactory
import org.springframework.beans.factory.annotation.Qualifier
import org.springframework.data.domain.Pageable
import org.springframework.stereotype.Repository
import java.math.BigDecimal
import java.time.LocalDate

/** Filters and pagination run in the DB; count omits sorting and pagination. */
@Repository
class CafeDrinkQueryRepository(@Qualifier("rankingQueryFactory") private val queryFactory: JPAQueryFactory, private val concepts: CafeSearchConceptPort? = null, private val milk: CafeRefreshEvidenceProvider? = null) {
    private val drink = PathBuilder(CafeEffectiveDrinkJpaEntity::class.java, "drink")
    // Every public read starts from this predicate.
    private val published = drink.getString("brandSlug").notIn(CafeBrandHold.slugs)
        .or(drink.getString("sourceUrl").startsWith(CafeBrandHold.PUBLIC_DATA_URL_PREFIX))

    // Stored drinkName already contains literal presentation normalization, never synonym replacement.
    private val canonicalName = drink.getString("drinkName").lower()
    private fun dictionary() = concepts?.dictionary() ?: CafeSearchDictionary()
    private fun keyPredicate(key: String): BooleanExpression? {
        val fields = CafeDrinkKey.fields(key) ?: return null
        return drink.getString("brandSlug").eq(fields[0]).and(drink.getString("menuName").eq(fields[1]))
            .and(drink.getString("temperature").eq(fields[2])).and(drink.getString("sizeLabel").eq(fields[3]))
            .and(drink.getEnum("caffeineStatus", CaffeineStatus::class.java).eq(CaffeineStatus.valueOf(fields[4])))
    }
    private fun tierPredicate(q: String, type: CafeMatchType, dictionary: CafeSearchDictionary): BooleanExpression {
        val literal = canonicalName.eq(CafeSearchNames.canonical(q))
        if (type == CafeMatchType.EXACT) return literal
        val concept = CafeSemanticSearch.concept(q, dictionary) ?: return literal.and(literal.not())
        val relatedQuery = CafeSemanticSearch.isRelatedQuery(q, concept)
        val names = if (relatedQuery) { if (type == CafeMatchType.RELATED) concept.aliases + concept.relatedAliases else emptyList() }
            else if (type == CafeMatchType.RELATED) concept.relatedAliases else concept.aliases
        var predicate = canonicalName.`in`(names.map(CafeSearchNames::canonical))
        // An explicit assignment overrides the seeded name classification for that stable row.
        dictionary.concepts.forEach { owner -> owner.assignments.forEach { assignment -> keyPredicate(assignment.drinkKey)?.let { key ->
            predicate = if (owner.id == concept.id && (if (relatedQuery) type == CafeMatchType.RELATED else assignment.matchType == type)) predicate.or(key) else predicate.and(key.not())
        } } }
        dictionary.excludedDrinkKeys.forEach { key -> keyPredicate(key)?.let { predicate = predicate.and(it.not()) } }
        return predicate.and(literal.not())
    }
    private fun searchPredicate(q: String, exactName: Boolean, match: String, includeRelated: Boolean, dictionary: CafeSearchDictionary): BooleanExpression {
        val exact = tierPredicate(q, CafeMatchType.EXACT, dictionary)
        val similar = tierPredicate(q, CafeMatchType.SIMILAR, dictionary)
        val related = tierPredicate(q, CafeMatchType.RELATED, dictionary)
        return when (match) {
            "exact" -> exact
            "similar" -> similar
            "related" -> related
            else -> {
                var result = exact.or(similar)
                if (includeRelated) result = result.or(related)
                // Known concepts have deliberately closed membership; unknown input keeps literal partial search.
                if (!exactName && CafeSemanticSearch.concept(q, dictionary) == null) {
                    result = result.or(canonicalName.contains(CafeSearchNames.canonical(q)))
                        .or(drink.getString("menuName").containsIgnoreCase(q)).or(drink.getString("displayName").containsIgnoreCase(q))
                        .or(drink.getString("menuNameEn").containsIgnoreCase(q))
                }
                result
            }
        }
    }
    private fun evidence() = milk?.products() ?: CafeMilkEvidence.products
    private fun annotate(row: CafeDrinkResponse, q: String?, dictionary: CafeSearchDictionary, products: List<CafeMilkEvidence.Product>): CafeDrinkResponse {
        val name = row.drinkName.ifBlank { row.menuName }
        val concept = if (q == null) CafeSemanticSearch.assignedConcept(name, row.drinkKey, dictionary)
            else if (row.drinkKey in dictionary.excludedDrinkKeys) null else CafeSemanticSearch.concept(q, dictionary)
        return CafeMilkEvidence.annotate(row.copy(matchType = q?.let { CafeSemanticSearch.classify(it, name, row.drinkKey, dictionary) }, conceptId = concept?.id, matchReason = q?.let { CafeSemanticSearch.reason(it, name, row.drinkKey, dictionary) },
            matchRank = q?.let { CafeSemanticSearch.rank(it, name, row.drinkKey, dictionary) }), products)
    }

    fun search(query: CafeDrinkQuery, pageable: Pageable): CafeDrinkPage {
        val where = BooleanBuilder()
        val milkProducts = evidence()
        val storedDictionary = dictionary()
        val selectedConcept = query.drinkName?.let { CafeSemanticSearch.concept(it, storedDictionary) }
        // A seeded literal recipe such as 스타벅스돌체라떼 keeps its established exact tier.
        val brandTerm = query.q?.takeIf { it.isNotBlank() && CafeSemanticSearch.concept(it, storedDictionary) == null }?.let(CafeBrandSearch::split)
        val typed = (brandTerm?.second ?: query.q)?.takeIf { it.isNotBlank() }
        // Selecting a proposed family is deliberate. Retain the typed identity for EXACT ranking,
        // while scoping semantic expansion to that selected family only, without persisting an alias.
        val dictionary = if (typed != null && selectedConcept != null && CafeSemanticSearch.concept(typed, storedDictionary) == null &&
            (selectedConcept.aliases + selectedConcept.queryAliases).any { CafeSearchNames.canonical(it).contains(CafeSearchNames.canonical(typed)) })
            storedDictionary.copy(concepts = storedDictionary.concepts.map { if (it.id == selectedConcept.id) it.copy(queryAliases = it.queryAliases + typed) else it })
        else storedDictionary
        val term = typed ?: query.drinkName
        brandTerm?.let { where.and(drink.getString("brandSlug").eq(it.first)) }
        query.drinkName?.let { where.and(searchPredicate(it, true, if (query.q.isNullOrBlank()) query.match else "all", query.includeRelated || query.match == "related", dictionary)) }
        typed?.let { input ->
            val menu = searchPredicate(input, false, query.match, query.includeRelated, dictionary)
            val brands = if (brandTerm == null) CafeBrandSearch.matching(input) else emptyList()
            where.and(if (brands.isEmpty()) menu else menu.or(drink.getString("brandSlug").`in`(brands)))
        }
        if (query.requiresAlternativeMilk || query.nativeMilkOnly) {
            val evidence = BooleanBuilder()
            milkProducts.filter { if (query.nativeMilkOnly) CafeAlternativeMilk.nativeQualifies(it.status, it.nativeMilk, query.milkOption) else CafeAlternativeMilk.qualifies(it.status, it.options, query.milkOption) }.forEach { product -> product.recipes.forEach { recipe ->
                keyPredicate(recipe.drinkKey)?.let { key ->
                    var exact = key.and(drink.getString("sourceUrl").eq(product.sourceUrl)).and(drink.getString("temperature").eq(recipe.temperature.orEmpty())).and(drink.getString("sizeLabel").eq(recipe.sizeLabel.orEmpty()))
                    fun number(field: String, value: BigDecimal?) = drink.getNumber(field, BigDecimal::class.java).let { if (value == null) it.isNull else it.eq(value) }
                    exact = exact.and(number("volumeMl", recipe.volumeMl))
                    if (recipe.strict) exact = exact.and(number("kcal", recipe.kcal)).and(number("sugarG", recipe.sugarG)).and(number("caffeineMg", recipe.caffeineMg))
                        .and(drink.getEnum("caffeineStatus", CaffeineStatus::class.java).eq(CaffeineStatus.valueOf(requireNotNull(recipe.caffeineStatus))))
                    evidence.or(exact)
                }
            } }
            where.and(if (evidence.hasValue()) evidence else canonicalName.isNull.and(canonicalName.isNotNull))
        }
        if (query.brands.isNotEmpty()) where.and(drink.getString("brandSlug").`in`(query.brands))
        if (query.selectedGroups.isNotEmpty()) where.and(drink.getString("drinkGroup").`in`(query.selectedGroups))
        // 온도를 밝히지 않은 메뉴는 어느 쪽에서도 빠지지 않는다.
        query.temperature?.let { where.and(drink.getString("temperature").`in`(it, "")) }
        query.maxSugar?.let { where.and(drink.getNumber("sugarG", BigDecimal::class.java).loe(it)) }
        query.maxCaffeine?.let {
            where.and(drink.getNumber("caffeineMg", BigDecimal::class.java).loe(it))
                .and(drink.getEnum("caffeineStatus", CaffeineStatus::class.java).ne(CaffeineStatus.UNDISCLOSED))
        }
        if (query.caffeine == "positive") where.and(drink.getNumber("caffeineMg", BigDecimal::class.java).gt(BigDecimal.ZERO))
            .and(drink.getEnum("caffeineStatus", CaffeineStatus::class.java).ne(CaffeineStatus.UNDISCLOSED))
        val statuses = when (query.caffeine) {
            "none" -> listOf(CaffeineStatus.ZERO, CaffeineStatus.DECAF)
            "zero" -> listOf(CaffeineStatus.ZERO)
            "decaf" -> listOf(CaffeineStatus.DECAF)
            else -> query.caffeineStatus
        }
        if (statuses.isNotEmpty()) where.and(drink.getEnum("caffeineStatus", CaffeineStatus::class.java).`in`(statuses))
        query.maxKcal?.let { where.and(drink.getNumber("kcal", BigDecimal::class.java).loe(it)) }
        // Facets cover all matching rows, independently of pagination and selected size.
        val sizeLabels = queryFactory.select(drink.getString("sizeLabel")).distinct().from(drink).where(published).where(where)
            .orderBy(drink.getString("sizeLabel").asc()).fetch().filterNotNull().filter { it.isNotBlank() }
        query.sizeLabel?.let { where.and(drink.getString("sizeLabel").eq(it)) }
        val field = when (query.sort) {
            "caffeine" -> "caffeineMg"
            "kcal" -> "kcal"
            else -> "sugarG"
        }
        val sourceMetric = drink.getNumber(field, BigDecimal::class.java)
        // A status explicitly marked undisclosed is unavailable even if a source numeric value exists.
        val disclosed = if (query.sort == "caffeine") Expressions.numberTemplate(BigDecimal::class.java,
            "case when {0} = {1} then null else {2} end",
            drink.getEnum("caffeineStatus", CaffeineStatus::class.java), CaffeineStatus.UNDISCLOSED, sourceMetric)
        else sourceMetric
        // 한 잔 기준 비교에 넣을 수 없는 값은 수치를 밝히지 않은 것과 같이 맨 뒤로 보낸다. 판정 기준은 CafeComparability 와 같다.
        var incomparable: BooleanExpression = CafeComparability.multiServingWords.map { drink.getString("menuName").contains(it) }.reduce(BooleanExpression::or)
        if (field == "sugarG") incomparable = incomparable.or(Expressions.booleanTemplate("{0} * {2} > {1} * {3} + {4}",
            drink.getNumber("sugarG", BigDecimal::class.java), drink.getNumber("kcal", BigDecimal::class.java),
            CafeComparability.KCAL_PER_SUGAR_GRAM, CafeComparability.ENERGY_TOLERANCE_RATIO, CafeComparability.ENERGY_TOLERANCE_KCAL))
        val raw = Expressions.numberTemplate(BigDecimal::class.java, "case when {0} then null else {1} end", incomparable, disclosed)
        // Compute before sorting: persisted concentrations are rounded to four decimals.
        val metric = if (query.basis == "100ml" || query.sort == "sugarPer100ml")
            Expressions.numberTemplate(BigDecimal::class.java,
                "case when {1} > 0 and {2} in ({3}, {4}) then {0} * 100.0 / {1} else null end",
                raw, drink.getNumber("cupVolumeMl", BigDecimal::class.java), drink.getEnum("volumeSource", VolumeSource::class.java), VolumeSource.ROW, VolumeSource.ADMIN_VERIFIED)
        else raw
        val relevance = if (term == null) CaseBuilder().`when`(canonicalName.isNull).then(0).otherwise(0) else CaseBuilder()
            .`when`(tierPredicate(term, CafeMatchType.EXACT, dictionary)).then(0)
            .`when`(tierPredicate(term, CafeMatchType.SIMILAR, dictionary)).then(1).otherwise(2)
        val ordered = queryFactory.selectFrom(drink).where(published).where(where)
            .orderBy(relevance.asc(), (if (query.direction == "desc") metric.desc() else metric.asc()).nullsLast(), drink.getString("brandSlug").asc(),
                drink.getString("menuName").asc(), drink.getString("temperature").asc(),
                drink.getString("sizeLabel").asc(), drink.getEnum("caffeineStatus", CaffeineStatus::class.java).asc())
        // 쪽을 나누지 않으면 맞는 행을 한 번에 다 읽는다. 그때 건수는 읽은 행 수다.
        val content = (if (pageable.isPaged) ordered.offset(pageable.offset).limit(pageable.pageSize.toLong()) else ordered).fetch()
        val count = if (pageable.isPaged) queryFactory.select(drink.count()).from(drink).where(published).where(where).fetchOne() ?: 0L else content.size.toLong()
        return CafeDrinkPage(content.map { annotate(CafeDrinkResponse.of(it.toDomain()), term, dictionary, milkProducts) }, count, query.page, query.size, sizeLabels)
    }

    fun find(key: String): CafeDrinkResponse? {
        val fields = CafeDrinkKey.fields(key) ?: return null
        val row = queryFactory.selectFrom(drink).where(published).where(
            drink.getString("brandSlug").eq(fields[0]), drink.getString("menuName").eq(fields[1]),
            drink.getString("temperature").eq(fields[2]), drink.getString("sizeLabel").eq(fields[3]),
            drink.getEnum("caffeineStatus", CaffeineStatus::class.java).eq(CaffeineStatus.valueOf(fields[4])),
        ).fetchOne()
        return row?.toDomain()?.takeIf { CafeDrinkKey.of(it) == key }?.let(CafeDrinkResponse::of)?.let { CafeMilkEvidence.annotate(it, evidence()) }
    }

    fun names(q: String): List<CafeDrinkNameCount> {
        val dictionary = dictionary()
        val brandTerm = q.takeIf { CafeSemanticSearch.concept(it, dictionary) == null }?.let(CafeBrandSearch::split)
        val input = brandTerm?.second ?: q
        val concept = CafeSemanticSearch.concept(input, dictionary)
        var predicate = searchPredicate(input, false, "all", false, dictionary)
        // Partial text may propose a bounded family; only an explicit selection expands search results.
        if (concept == null && input.isNotBlank()) dictionary.concepts.filter { c -> c.searchVisible && (c.aliases + c.queryAliases).any { CafeSearchNames.canonical(it).contains(CafeSearchNames.canonical(input)) } }.forEach { c ->
            predicate = predicate.or(tierPredicate(c.aliases.first(), CafeMatchType.EXACT, dictionary))
                .or(tierPredicate(c.aliases.first(), CafeMatchType.SIMILAR, dictionary))
        }
        brandTerm?.let { predicate = predicate.and(drink.getString("brandSlug").eq(it.first)) }
        val name = canonicalName
        val brands = drink.getString("brandSlug").countDistinct()
        val count = drink.count()
        val tier = CaseBuilder().`when`(tierPredicate(input, CafeMatchType.EXACT, dictionary)).then(0)
            .`when`(tierPredicate(input, CafeMatchType.SIMILAR, dictionary)).then(1).otherwise(3).min()
        // SQL projects only grouped names/counts and materializes at most twenty rows (never raw nutrition).
        var priority = CaseBuilder().`when`(canonicalName.isNull).then(0)
        dictionary.concepts.filter { it.searchVisible && it.searchPriority != 0 }.sortedByDescending { it.searchPriority }.forEach { c ->
            priority = priority.`when`(tierPredicate(c.aliases.first(), CafeMatchType.EXACT, dictionary).or(tierPredicate(c.aliases.first(), CafeMatchType.SIMILAR, dictionary))).then(c.searchPriority)
        }
        val priorityOrder = priority.otherwise(0).max()
        val explicitSimilar = BooleanBuilder()
        dictionary.concepts.forEach { c -> c.assignments.filter { it.matchType == CafeMatchType.SIMILAR }.forEach { assignment ->
            keyPredicate(assignment.drinkKey)?.let(explicitSimilar::or)
        } }
        val similar = tierPredicate(input, CafeMatchType.SIMILAR, dictionary)
        val reason = CaseBuilder().`when`(tierPredicate(input, CafeMatchType.EXACT, dictionary)).then(0)
            .`when`(if (explicitSimilar.hasValue()) similar.and(explicitSimilar) else canonicalName.isNull.and(canonicalName.isNotNull)).then(2)
            .`when`(similar).then(1).otherwise(4).min()
        val menus = queryFactory.select(name, brands, count, tier, reason).from(drink).where(published).where(predicate).groupBy(name)
            .orderBy(tier.asc(), priorityOrder.desc(), brands.desc(), count.desc(), name.asc()).limit(20).fetch().map { row ->
                CafeDrinkNameCount(row.get(name)!!, row.get(brands)!!.toInt(), row.get(count)!!,
                    when (row.get(tier)) { 0 -> CafeMatchType.EXACT; 1 -> CafeMatchType.SIMILAR; else -> null }, concept?.id,
                    matchReason = when (row.get(reason)) { 0 -> CafeMatchReason.EXACT_NAME; 1 -> CafeMatchReason.REGISTERED_ALIAS; 2 -> CafeMatchReason.SIMILAR; else -> null })
            }
        val brandSlugs = CafeBrandSearch.matching(q)
        val slug = drink.getString("brandSlug")
        val brandName = drink.getString("brandName")
        val suggestions = if (brandSlugs.isEmpty()) emptyList() else queryFactory.select(slug, brandName, count).from(drink).where(published)
            .where(slug.`in`(brandSlugs)).groupBy(slug, brandName).orderBy(brandName.asc()).limit(20).fetch().map {
                CafeDrinkNameCount(it.get(brandName)!!, 1, it.get(count)!!, brandSlug = it.get(slug))
            }
        return (suggestions + menus).take(20)
    }

    /** 여러 브랜드가 함께 파는 음료 이름. 자동완성과 달리 검색어 없이 기준을 넘는 이름을 모두 돌려준다. */
    fun sharedNames(minBrands: Int): List<CafeDrinkNameCount> {
        val brands = drink.getString("brandSlug").countDistinct()
        val count = drink.count()
        return queryFactory.select(canonicalName, brands, count).from(drink).where(published).where(canonicalName.isNotNull)
            .groupBy(canonicalName).having(brands.goe(minBrands.toLong()))
            .orderBy(brands.desc(), count.desc(), canonicalName.asc()).fetch()
            .map { CafeDrinkNameCount(it.get(canonicalName)!!, it.get(brands)!!.toInt(), it.get(count)!!) }
    }

    fun variants(name: String): List<CafeDrinkResponse> {
        val dictionary = dictionary()
        val milkProducts = evidence()
        return queryFactory.selectFrom(drink).where(published).where(searchPredicate(name, true, "all", false, dictionary)).fetch()
            .map { annotate(CafeDrinkResponse.of(it.toDomain()), name, dictionary, milkProducts) }
    }

    fun groups(): List<CafeGroupCount> {
        val group = drink.getString("drinkGroup")
        return queryFactory.select(group, drink.count()).from(drink).where(published).groupBy(group).orderBy(group.asc())
            .fetch().map { CafeGroupCount(it.get(group)!!, it.get(drink.count())!!) }
    }

    fun brands(): List<CafeBrandCount> {
        // Source links vary by menu; return every distinct official URL and the latest check date.
        val slug = drink.getString("brandSlug")
        val name = drink.getString("brandName")
        val url = drink.getString("sourceUrl")
        val checked = drink.getDate("checkedAt", LocalDate::class.java)
        return queryFactory.select(slug, name, url, checked, drink.count()).from(drink).where(published)
            .groupBy(slug, name, url, checked).fetch().groupBy { it.get(slug)!! }.map { (brand, rows) ->
                CafeBrandCount(brand, rows.first().get(name)!!, rows.sumOf { it.get(drink.count())!! },
                    rows.mapNotNull { it.get(url) }.distinct().sorted(), rows.mapNotNull { it.get(checked) }.max())
            }.sortedBy { it.brandSlug }
    }
}
