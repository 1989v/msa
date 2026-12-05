package com.kgd.ranking.domain.cafe.model

/** Fixed cardinality; only representative menu codes enter the anonymous daily counter. */
enum class CafeShortcut(val key: String, val label: String, val query: String, val aliases: List<String> = listOf(query)) {
    AMERICANO("americano", "아메리카노", "아메리카노", listOf("아메리카노", "americano")),
    LATTE("latte", "카페라떼", "카페라떼", listOf("카페라떼", "카페라테", "cafe latte", "café latte")),
    VANILLA("vanilla", "바닐라라떼", "바닐라라떼", listOf("바닐라라떼", "바닐라라테", "vanilla latte")),
    GREEN("green-tea", "말차·녹차", "녹차", listOf("녹차", "말차", "녹차라떼", "말차라떼", "matcha", "green tea", "matcha latte", "green tea latte")),
    COLD_BREW("cold-brew", "콜드브루", "콜드브루", listOf("콜드브루", "cold brew")),
    CHOCOLATE("chocolate", "초콜릿", "초콜릿", listOf("초콜릿", "초코", "chocolate")),
    STRAWBERRY("strawberry", "딸기", "딸기"),
    LEMON("lemon", "레몬", "레몬");

    companion object {
        fun fromKey(key: String) = entries.find { it.key == key }
        fun resolve(query: String) = entries.find { term -> term.aliases.any { CafeSearchNames.canonical(it) == CafeSearchNames.canonical(query) } }
    }
}
