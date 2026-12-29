package com.kgd.ranking.domain.cafe.model

import java.math.BigDecimal

/** 검색어에 섞인 온도·카페인·당류 낱말을 조건으로 읽고, 이름을 찾는 데 쓸 나머지 글자를 돌려준다. */
data class CafeQueryIntent(val text: String?, val temperature: String? = null, val caffeine: String? = null, val maxSugar: BigDecimal? = null) {
    companion object {
        // 낱말 하나가 통째로 줄임말일 때만 풀어 쓴다. 이름 속 일부 글자는 건드리지 않는다.
        private val abbreviations = mapOf(
            "아아" to "아이스 아메리카노", "뜨아" to "핫 아메리카노", "따아" to "핫 아메리카노",
            "아바라" to "아이스 바닐라라떼", "아라" to "아이스 카페라떼",
            "자허블" to "자몽허니블랙티", "민초" to "민트초코", "돌라" to "돌체라떼",
        )
        private val hot = setOf("hot", "핫", "따뜻한", "뜨거운")
        private val ice = setOf("ice", "iced", "아이스", "차가운", "시원한")
        private val decaf = setOf("디카페인", "decaf")
        private val caffeineFree = setOf("무카페인", "논카페인", "노카페인")
        private val sugarFree = setOf("무설탕", "무가당", "노슈가")
        private val filler = setOf("음료", "메뉴")

        /** 온도를 밝히지 않은 메뉴는 어느 온도를 골라도 남긴다. */
        fun serves(rowTemperature: String?, wanted: String?) = wanted == null || rowTemperature.isNullOrEmpty() || rowTemperature == wanted

        fun of(query: String): CafeQueryIntent {
            val words = query.trim().replace(Regex("카페인\\s*없는"), "무카페인").split(Regex("\\s+")).filter { it.isNotEmpty() }
                .flatMap { abbreviations[it]?.split(" ") ?: listOf(it) }
            var temperature: String? = null
            var caffeine: String? = null
            var maxSugar: BigDecimal? = null
            val names = words.mapNotNull { word ->
                when (val lower = word.lowercase()) {
                    in hot -> { temperature = temperature ?: "HOT"; null }
                    in ice -> { temperature = temperature ?: "ICE"; null }
                    in decaf -> { caffeine = "decaf"; null }
                    in caffeineFree -> { caffeine = caffeine ?: "zero"; null }
                    in sugarFree -> { maxSugar = BigDecimal.ZERO; null }
                    // 붙여 쓴 「디카페인아메리카노」도 같은 뜻이다.
                    else -> if (lower.startsWith("디카페인") && lower.length > 4) { caffeine = "decaf"; word.drop(4) } else word
                }
            }
            val conditioned = temperature != null || caffeine != null || maxSugar != null
            val text = names.filterNot { conditioned && it in filler }.joinToString(" ").ifBlank { null }
            return CafeQueryIntent(text, temperature, caffeine, maxSugar)
        }
    }
}
