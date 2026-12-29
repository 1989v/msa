package com.kgd.ranking.domain.cafe.model

/** 결과가 없는 검색어와 글자가 거의 같은 음료 이름을 찾는다. 한글은 자모 단위로 견준다. */
object CafeNameSuggestions {
    private fun jamo(text: String) = buildString {
        text.forEach { char ->
            if (char in '\uAC00'..'\uD7A3') {
                val index = char - '\uAC00'
                append('\u1100' + index / 588)
                append('\u1161' + index % 588 / 28)
                if (index % 28 > 0) append('\u11A7' + index % 28)
            } else append(char)
        }
    }

    private fun distance(a: String, b: String): Int {
        var previous = IntArray(b.length + 1) { it }
        a.forEachIndexed { i, left ->
            val current = IntArray(b.length + 1)
            current[0] = i + 1
            b.forEachIndexed { j, right ->
                current[j + 1] = minOf(previous[j + 1] + 1, current[j] + 1, previous[j] + if (left == right) 0 else 1)
            }
            previous = current
        }
        return previous[b.length]
    }

    /** [names] 는 이름과 그 이름을 파는 브랜드 수. [includeSame] 은 브랜드 낱말을 떼어 낸 이름이 그대로 있을 때 그 이름도 내준다. */
    fun similar(query: String, names: List<Pair<String, Int>>, includeSame: Boolean = false, limit: Int = 3): List<String> {
        val typed = jamo(CafeSearchNames.canonical(query))
        if (typed.length < 4) return emptyList()
        val allowed = if (typed.length >= 6) 2 else 1
        return names.map { (name, brands) -> Triple(name, distance(typed, jamo(name.lowercase())), brands) }
            .filter { it.second <= allowed && (includeSame || it.second > 0) }
            .sortedWith(compareBy({ it.second }, { -it.third }, { it.first })).take(limit).map { it.first }
    }
}
