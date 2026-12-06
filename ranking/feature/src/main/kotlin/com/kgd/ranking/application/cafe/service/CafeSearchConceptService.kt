package com.kgd.ranking.application.cafe.service

import com.kgd.ranking.application.admin.dto.AdminConflict
import com.kgd.ranking.application.admin.port.RankingAdminPort
import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.application.cafe.port.*
import com.kgd.ranking.application.cafe.usecase.CafeSearchConceptUseCase
import com.kgd.ranking.domain.cafe.model.*
import org.springframework.stereotype.Service
import org.springframework.transaction.annotation.Transactional

@Service
class CafeSearchConceptService(private val concepts: CafeSearchConceptPort, private val admin: RankingAdminPort,
    private val drinks: CafeDrinkRepositoryPort) : CafeSearchConceptUseCase {
    @Transactional("rankingTransactionManager", readOnly = true)
    override fun dictionary() = concepts.dictionary()

    override fun replace(request: CafeSearchDictionary, actor: Long): CafeSearchDictionary = admin.atomic {
        val current = concepts.dictionary()
        if (current.revision != request.revision) throw AdminConflict("Search dictionary changed; reload before editing")
        require(request.concepts.size <= 100 && request.excludedDrinkKeys.size <= 200
            && request.concepts.sumOf { it.assignments.size } <= 200
            && request.concepts.sumOf { it.aliases.size + it.relatedAliases.size + it.queryAliases.size } <= 1000)
        require(request.excludedDrinkKeys.distinct().size == request.excludedDrinkKeys.size)
        require(request.excludedDrinkKeys.all { CafeDrinkKey.fields(it) != null })
        require(request.concepts.map { it.id }.distinct().size == request.concepts.size) { "Duplicate concept ID" }
        request.concepts.forEach { owner ->
            val label = CafeSearchNames.canonical(owner.label)
            require(request.concepts.none { other -> other.id != owner.id && (other.aliases + other.relatedAliases + other.queryAliases + other.label).any { CafeSearchNames.canonical(it) == label } }) { "Label collides with another concept" }
        }
        val aliases = mutableSetOf<String>()
        val keys = mutableSetOf<String>()
        request.concepts.forEach { concept ->
            require(concept.id.matches(Regex("[a-z0-9][a-z0-9-]{0,79}")))
            require(concept.searchPriority in -1000..1000)
            require(concept.label.isNotBlank() && concept.label.length <= 120)
            require(concept.aliases.isNotEmpty() && concept.aliases.size <= 100 && concept.relatedAliases.size <= 100 && concept.assignments.size <= 200 && concept.queryAliases.size <= 100)
            (concept.aliases + concept.relatedAliases + concept.queryAliases).forEach { alias ->
                require(alias.isNotBlank() && alias.length <= 120)
                require(aliases.add(CafeSearchNames.canonical(alias))) { "Duplicate normalized alias" }
            }
            concept.assignments.forEach { assignment ->
                require(assignment.matchType != CafeMatchType.EXACT) { "Exact identity is literal, not editable" }
                require(keys.add(assignment.drinkKey)) { "Duplicate menu assignment" }
                // Existing assignments survive ingestion disappearance. New assignments must be real stable keys.
                require(current.concepts.any { c -> c.assignments.any { it.drinkKey == assignment.drinkKey } } || drinks.find(assignment.drinkKey) != null) { "Unknown menu key" }
            }
        }
        require(keys.none { it in request.excludedDrinkKeys }) { "Assigned menu cannot also be excluded" }
        require(actor > 0)
        val saved = request.copy(revision = current.revision + 1)
        concepts.save(saved)
        saved
    }

    @Transactional("rankingTransactionManager", readOnly = true)
    override fun menus(q: String, unassigned: Boolean, page: Int, size: Int): CafeDrinkPage {
        require(page >= 0 && size in 1..200 && q.length <= 120)
        val dictionary = concepts.dictionary()
        val all = mutableListOf<CafeDrinkResponse>()
        var next = 0
        do {
            val found = drinks.search(CafeDrinkQuery(q = q.takeIf { it.isNotBlank() }, size = 200, page = next++))
            all += found.content
        } while (next * 200 < found.totalElements)
        val rows = all.map { row ->
            val concept = CafeSemanticSearch.assignedConcept(row.drinkName, row.drinkKey, dictionary)
            row.copy(conceptId = concept?.id)
        }.filter { !unassigned || it.conceptId == null }
        return CafeDrinkPage(rows.drop(page * size).take(size), rows.size.toLong(), page, size)
    }

    @Transactional("rankingTransactionManager", readOnly = true)
    override fun preview(request: CafeDrinkQuery) = drinks.search(request)
}
