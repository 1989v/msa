package com.kgd.ranking.domain.cafe.model

/** Search equivalence only: stored recipe names and stable detail keys remain unchanged. */
object CafeSearchNames {
    val aliases = listOf(
        "greentea" to "녹차", "matcha" to "녹차", "말차" to "녹차",
        "americano" to "아메리카노", "cafelatte" to "카페라떼", "cafélatte" to "카페라떼",
        "vanilla" to "바닐라", "latte" to "라떼",
    )
    fun canonical(value: String): String = aliases.fold(DrinkNames.normalize(value).lowercase()) { name, (alias, canonical) -> name.replace(alias, canonical) }
}
