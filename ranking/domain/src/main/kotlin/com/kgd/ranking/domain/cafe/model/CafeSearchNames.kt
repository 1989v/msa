package com.kgd.ranking.domain.cafe.model

/** Literal search identity only. Recipe equivalence lives in the curated dictionary, never replacement. */
object CafeSearchNames {
    // 목록 하나를 만들 때 같은 메뉴명과 별칭을 행마다 다시 정규화한다. 결과는 입력만으로 정해지므로 짧은 이름은 기억해 둔다.
    // 사용자가 친 검색어도 여기를 지나므로 길이와 개수에 상한을 둔다.
    private const val KEPT_LENGTH = 80
    private const val KEPT_NAMES = 20_000
    private val kept = java.util.concurrent.ConcurrentHashMap<String, String>()
    fun canonical(value: String): String {
        if (value.length > KEPT_LENGTH) return DrinkNames.normalize(value).lowercase()
        kept[value]?.let { return it }
        val canonical = DrinkNames.normalize(value).lowercase()
        if (kept.size >= KEPT_NAMES) kept.clear()
        kept[value] = canonical
        return canonical
    }
}

enum class CafeMatchType { EXACT, SIMILAR, RELATED }
enum class CafeMatchReason { EXACT_NAME, REGISTERED_ALIAS, SIMILAR, RELATED }
data class CafeConceptAssignment(val drinkKey: String, val matchType: CafeMatchType)
data class CafeSearchConcept(val id: String, val label: String, val aliases: List<String>,
    val relatedAliases: List<String> = emptyList(), val assignments: List<CafeConceptAssignment> = emptyList(), val queryAliases: List<String> = emptyList(),
    val searchVisible: Boolean = true, val searchPriority: Int = 0)
data class CafeSearchDictionary(val revision: Long = 0, val concepts: List<CafeSearchConcept> = CafeSearchSeeds.concepts, val excludedDrinkKeys: List<String> = emptyList())

/** Bounded deliberate recipes. An ingredient substring never assigns an arbitrary menu to a recipe. */
object CafeSearchSeeds {
    val concepts = listOf(
        CafeSearchConcept("americano", "아메리카노", listOf("아메리카노", "americano", "카페아메리카노", "아메리카노(ESP)", "아메리카노(DRIP)")),
        CafeSearchConcept("cafe-latte", "카페라떼", listOf("카페라떼", "cafelatte", "cafélatte", "카페라떼(ESP)", "카페라떼(DRIP)")),
        CafeSearchConcept("green-tea-latte", "말차·녹차라떼", listOf("녹차라떼", "말차라떼", "그린티라떼", "제주말차라떼", "제주첫물말차라떼", "제주그린티라떼", "Green Tea Latte", "Matcha Latte"), listOf("말차크림라떼", "리얼말차콜드브루", "제주말차라떼프라페", "말차초코라떼", "우지딥말차베리라떼"), queryAliases = listOf("녹차", "말차", "그린티", "green tea", "matcha")),
        CafeSearchConcept("condensed-milk-latte", "연유·돌체라떼", listOf("연유라떼", "돌체라떼", "카페돌체라떼", "스타벅스돌체라떼", "연유카페라떼"), listOf("연유콜드브루", "돌체콜드브루"), queryAliases = listOf("연유", "돌체")),
        CafeSearchConcept("vanilla-latte", "바닐라라떼", listOf("바닐라라떼", "바닐라빈라떼", "바닐라빈카페라떼", "Vanilla Latte", "바닐라카페라떼(ESP)", "바닐라카페라떼(DRIP)"), listOf("바닐라크림라떼"), queryAliases = listOf("바닐라", "바닐라빈")),
        CafeSearchConcept("cafe-mocha", "카페모카", listOf("카페모카", "모카라떼", "Cafe Mocha", "Café Mocha", "카페모카(ESP)", "카페모카(DRIP)"), listOf("화이트초콜릿모카")),
        CafeSearchConcept("black-sesame-latte", "흑임자·검은깨라떼", listOf("흑임자라떼", "검은깨라떼"), listOf("흑임자크림라떼", "흑임자카페라떼"), queryAliases = listOf("흑임자", "검은깨")),
    )
}

object CafeSemanticSearch {
    fun concept(query: String, dictionary: CafeSearchDictionary): CafeSearchConcept? {
        val normalized = CafeSearchNames.canonical(query)
        return dictionary.concepts.firstOrNull { c ->
            c.searchVisible && (c.aliases + c.relatedAliases + c.queryAliases + c.label).any { CafeSearchNames.canonical(it) == normalized }
        } ?: dictionary.concepts.filter { c -> c.searchVisible && c.assignments.any { CafeDrinkKey.fields(it.drinkKey)?.getOrNull(1)?.let(CafeSearchNames::canonical) == normalized } }.singleOrNull()
    }
    fun isRelatedQuery(query: String, concept: CafeSearchConcept): Boolean {
        val normalized = CafeSearchNames.canonical(query)
        // A stable-key exception for one brand cannot redefine an established ordinary query alias.
        if ((concept.aliases + concept.queryAliases + concept.label).any { CafeSearchNames.canonical(it) == normalized }) return false
        return concept.relatedAliases.any { CafeSearchNames.canonical(it) == normalized } || concept.assignments.any {
            it.matchType == CafeMatchType.RELATED && CafeDrinkKey.fields(it.drinkKey)?.getOrNull(1)?.let(CafeSearchNames::canonical) == normalized
        }
    }
    fun classify(query: String, name: String, key: String, dictionary: CafeSearchDictionary): CafeMatchType? {
        if (CafeSearchNames.canonical(query) == CafeSearchNames.canonical(name)) return CafeMatchType.EXACT
        val concept = concept(query, dictionary) ?: return null
        if (key in dictionary.excludedDrinkKeys) return null
        dictionary.concepts.firstOrNull { c -> c.assignments.any { it.drinkKey == key } }?.let { owner ->
            return if (owner.id == concept.id) {
                if (isRelatedQuery(query, concept)) CafeMatchType.RELATED
                else owner.assignments.first { it.drinkKey == key }.matchType
            } else null
        }
        val normalized = CafeSearchNames.canonical(name)
        val relatedQuery = isRelatedQuery(query, concept)
        if (relatedQuery && (concept.aliases + concept.relatedAliases).any { CafeSearchNames.canonical(it) == normalized }) return CafeMatchType.RELATED
        return when {
            concept.aliases.any { CafeSearchNames.canonical(it) == normalized } -> CafeMatchType.SIMILAR
            concept.relatedAliases.any { CafeSearchNames.canonical(it) == normalized } -> CafeMatchType.RELATED
            else -> null
        }
    }
    /** Explain the proven path without changing broad historical matching tiers. */
    fun reason(query: String, name: String, key: String, dictionary: CafeSearchDictionary): CafeMatchReason? =
        when (classify(query, name, key, dictionary)) {
            CafeMatchType.EXACT -> CafeMatchReason.EXACT_NAME
            CafeMatchType.RELATED -> CafeMatchReason.RELATED
            CafeMatchType.SIMILAR -> if (dictionary.concepts.any { c -> c.assignments.any { it.drinkKey == key && it.matchType == CafeMatchType.SIMILAR } })
                CafeMatchReason.SIMILAR else CafeMatchReason.REGISTERED_ALIAS
            null -> null
        }

    /**
     * 브랜드끼리 줄 세울 때의 가까움(0이 가장 가깝다). 입력한 이름을 그대로 품은 등록 별칭(`카페 아메리카노`)은
     * 같은 음료를 달리 적은 것이라 이름이 같은 메뉴와 한 묶음이고, 이름이 다른 별칭(`말차라떼`)은 그 뒤다.
     */
    fun rank(query: String, name: String, key: String, dictionary: CafeSearchDictionary): Int? =
        when (reason(query, name, key, dictionary)) {
            CafeMatchReason.EXACT_NAME -> 0
            CafeMatchReason.REGISTERED_ALIAS -> CafeSearchNames.canonical(name).let { stored ->
                CafeSearchNames.canonical(query).let { typed -> if (stored.contains(typed) || typed.contains(stored)) 0 else 1 }
            }
            CafeMatchReason.SIMILAR -> 1
            CafeMatchReason.RELATED -> 2
            null -> null
        }

    fun assignedConcept(name: String, key: String, dictionary: CafeSearchDictionary): CafeSearchConcept? {
        if (key in dictionary.excludedDrinkKeys) return null
        return dictionary.concepts.firstOrNull { c -> c.assignments.any { it.drinkKey == key } }
            ?: dictionary.concepts.firstOrNull { c -> (c.aliases + c.relatedAliases).any { CafeSearchNames.canonical(it) == CafeSearchNames.canonical(name) } }
    }
}
