package com.kgd.ranking.infrastructure.persistence.repository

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
class CafeDrinkQueryRepository(@Qualifier("rankingQueryFactory") private val queryFactory: JPAQueryFactory, private val concepts: CafeSearchConceptPort? = null) {
    private val drink = PathBuilder(CafeEffectiveDrinkJpaEntity::class.java, "drink")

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

                }
                result
            }
        }
    }
    private fun annotate(row: CafeDrinkResponse, q: String?, dictionary: CafeSearchDictionary): CafeDrinkResponse {
        val name = row.drinkName.ifBlank { row.menuName }
        val concept = if (q == null) CafeSemanticSearch.assignedConcept(name, row.drinkKey, dictionary)
            else if (row.drinkKey in dictionary.excludedDrinkKeys) null else CafeSemanticSearch.concept(q, dictionary)
        return row.copy(matchType = q?.let { CafeSemanticSearch.classify(it, name, row.drinkKey, dictionary) }, conceptId = concept?.id)
    }

    fun search(query: CafeDrinkQuery, pageable: Pageable): CafeDrinkPage {
        val where = BooleanBuilder()
        val storedDictionary = dictionary()
        val selectedConcept = query.drinkName?.let { CafeSemanticSearch.concept(it, storedDictionary) }
        val typed = query.q?.takeIf { it.isNotBlank() }
        // Selecting a proposed family is deliberate. Retain the typed identity for EXACT ranking,
        // while scoping semantic expansion to that selected family only, without persisting an alias.
        val dictionary = if (typed != null && selectedConcept != null && CafeSemanticSearch.concept(typed, storedDictionary) == null &&
            (selectedConcept.aliases + selectedConcept.queryAliases).any { CafeSearchNames.canonical(it).contains(CafeSearchNames.canonical(typed)) })
            storedDictionary.copy(concepts = storedDictionary.concepts.map { if (it.id == selectedConcept.id) it.copy(queryAliases = it.queryAliases + typed) else it })
        else storedDictionary
        val term = query.q?.takeIf { it.isNotBlank() } ?: query.drinkName
        query.drinkName?.let { where.and(searchPredicate(it, true, if (query.q.isNullOrBlank()) query.match else "all", query.includeRelated || query.match == "related", dictionary)) }
        query.q?.takeIf { it.isNotBlank() }?.let { where.and(searchPredicate(it, false, query.match, query.includeRelated, dictionary)) }
        if (query.brands.isNotEmpty()) where.and(drink.getString("brandSlug").`in`(query.brands))
        if (query.selectedGroups.isNotEmpty()) where.and(drink.getString("drinkGroup").`in`(query.selectedGroups))
        query.temperature?.let { where.and(drink.getString("temperature").eq(it)) }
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
        val sizeLabels = queryFactory.select(drink.getString("sizeLabel")).distinct().from(drink).where(where)
            .orderBy(drink.getString("sizeLabel").asc()).fetch().filterNotNull().filter { it.isNotBlank() }
        query.sizeLabel?.let { where.and(drink.getString("sizeLabel").eq(it)) }
        val field = when (query.sort) {
            "caffeine" -> "caffeineMg"
            "kcal" -> "kcal"
            else -> "sugarG"
        }
        val sourceMetric = drink.getNumber(field, BigDecimal::class.java)
        // A status explicitly marked undisclosed is unavailable even if a source numeric value exists.
        val raw = if (query.sort == "caffeine") Expressions.numberTemplate(BigDecimal::class.java,
            "case when {0} = {1} then null else {2} end",
            drink.getEnum("caffeineStatus", CaffeineStatus::class.java), CaffeineStatus.UNDISCLOSED, sourceMetric)
        else sourceMetric
        // Compute before sorting: persisted concentrations are rounded to four decimals.
        val metric = if (query.basis == "100ml" || query.sort == "sugarPer100ml")
            Expressions.numberTemplate(BigDecimal::class.java,
                "case when {1} > 0 and {2} in ({3}, {4}) then {0} * 100.0 / {1} else null end",
                raw, drink.getNumber("cupVolumeMl", BigDecimal::class.java), drink.getEnum("volumeSource", VolumeSource::class.java), VolumeSource.ROW, VolumeSource.ADMIN_VERIFIED)
        else raw
        val relevance = if (term == null) CaseBuilder().`when`(canonicalName.isNull).then(0).otherwise(0) else CaseBuilder()
            .`when`(tierPredicate(term, CafeMatchType.EXACT, dictionary)).then(0)
            .`when`(tierPredicate(term, CafeMatchType.SIMILAR, dictionary)).then(1).otherwise(2)
        val content = queryFactory.selectFrom(drink).where(where)
            .orderBy(relevance.asc(), (if (query.direction == "desc") metric.desc() else metric.asc()).nullsLast(), drink.getString("brandSlug").asc(),
                drink.getString("menuName").asc(), drink.getString("temperature").asc(),
                drink.getString("sizeLabel").asc(), drink.getEnum("caffeineStatus", CaffeineStatus::class.java).asc())
            .offset(pageable.offset).limit(pageable.pageSize.toLong()).fetch()
        val count = queryFactory.select(drink.count()).from(drink).where(where).fetchOne() ?: 0L
        return CafeDrinkPage(content.map { annotate(CafeDrinkResponse.of(it.toDomain()), term, dictionary) }, count, query.page, query.size, sizeLabels)
    }

    fun find(key: String): CafeDrinkResponse? {
        val fields = CafeDrinkKey.fields(key) ?: return null
        val row = queryFactory.selectFrom(drink).where(
            drink.getString("brandSlug").eq(fields[0]), drink.getString("menuName").eq(fields[1]),
            drink.getString("temperature").eq(fields[2]), drink.getString("sizeLabel").eq(fields[3]),
            drink.getEnum("caffeineStatus", CaffeineStatus::class.java).eq(CaffeineStatus.valueOf(fields[4])),
        ).fetchOne()
        return row?.toDomain()?.takeIf { CafeDrinkKey.of(it) == key }?.let(CafeDrinkResponse::of)
    }

    fun names(q: String): List<CafeDrinkNameCount> {
        val dictionary = dictionary()
        val concept = CafeSemanticSearch.concept(q, dictionary)
        var predicate = searchPredicate(q, false, "all", false, dictionary)
        // Partial text may propose a bounded family; only an explicit selection expands search results.
        if (concept == null && q.isNotBlank()) dictionary.concepts.filter { c -> (c.aliases + c.queryAliases).any { CafeSearchNames.canonical(it).contains(CafeSearchNames.canonical(q)) } }.forEach { c ->
            predicate = predicate.or(tierPredicate(c.aliases.first(), CafeMatchType.EXACT, dictionary))
                .or(tierPredicate(c.aliases.first(), CafeMatchType.SIMILAR, dictionary))
        }
        val name = canonicalName
        val brands = drink.getString("brandSlug").countDistinct()
        val count = drink.count()
        val tier = CaseBuilder().`when`(tierPredicate(q, CafeMatchType.EXACT, dictionary)).then(0)
            .`when`(tierPredicate(q, CafeMatchType.SIMILAR, dictionary)).then(1).otherwise(3).min()
        // SQL projects only grouped names/counts and materializes at most twenty rows (never raw nutrition).
        return queryFactory.select(name, brands, count, tier).from(drink).where(predicate).groupBy(name)
            .orderBy(tier.asc(), brands.desc(), count.desc(), name.asc()).limit(20).fetch().map { row ->
                CafeDrinkNameCount(row.get(name)!!, row.get(brands)!!.toInt(), row.get(count)!!,
                    when (row.get(tier)) { 0 -> CafeMatchType.EXACT; 1 -> CafeMatchType.SIMILAR; else -> null }, concept?.id)
            }
    }

    fun variants(name: String): List<CafeDrinkResponse> {
        val dictionary = dictionary()
        return queryFactory.selectFrom(drink).where(searchPredicate(name, true, "all", false, dictionary)).fetch()
            .map { annotate(CafeDrinkResponse.of(it.toDomain()), name, dictionary) }
    }

    fun groups(): List<CafeGroupCount> {
        val group = drink.getString("drinkGroup")
        return queryFactory.select(group, drink.count()).from(drink).groupBy(group).orderBy(group.asc())
            .fetch().map { CafeGroupCount(it.get(group)!!, it.get(drink.count())!!) }
    }

    fun brands(): List<CafeBrandCount> {
        // Source links vary by menu; return every distinct official URL and the latest check date.
        val slug = drink.getString("brandSlug")
        val name = drink.getString("brandName")
        val url = drink.getString("sourceUrl")
        val checked = drink.getDate("checkedAt", LocalDate::class.java)
        return queryFactory.select(slug, name, url, checked, drink.count()).from(drink)
            .groupBy(slug, name, url, checked).fetch().groupBy { it.get(slug)!! }.map { (brand, rows) ->
                CafeBrandCount(brand, rows.first().get(name)!!, rows.sumOf { it.get(drink.count())!! },
                    rows.mapNotNull { it.get(url) }.distinct().sorted(), rows.mapNotNull { it.get(checked) }.max())
            }.sortedBy { it.brandSlug }
    }
}
