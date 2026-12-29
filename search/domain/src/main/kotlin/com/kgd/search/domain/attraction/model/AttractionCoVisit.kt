package com.kgd.search.domain.attraction.model

import java.util.Locale

/**
 * 이름이 같은 관광지의 순서 — 다른 관광지에 간 사람들이 많이 함께 들른 곳을 앞에 둔다.
 *
 * 「용문사」는 전국에 다섯 곳이고 제목 일치 점수는 거의 같아, 검색 점수만으로는 어느 곳을 찾는지 가를 수 없다.
 * 신호는 관광공사 연관 관광지(차량 이동 기록)에서 이 관광지가 다른 출발지의 목록에 오른 횟수다.
 *
 * 값은 세 가지다: [MIN_COUNT] 이상은 그 횟수, 미만은 모두 같은 값(표본이 작아 순서를 정할 근거가 못 된다), null 은 모름.
 * 모름은 자리를 지킨다 — 원천이 차량 기록이라 경복궁·서울 남산공원처럼 걸어서 가는 도심 명소는 횟수가 0에 가깝다.
 * 0으로 보고 내리면 「남산공원」 첫 줄이 서울이 아닌 곳이 된다.
 */
object AttractionCoVisit {

    /** 순서를 바꿀 근거로 치는 최소 횟수. */
    const val MIN_COUNT = 10

    private val BRACKETED = Regex("""\[[^\]]*]|\([^)]*\)|（[^）]*）""")
    private val SPACES = Regex("\\s+")

    /**
     * 색인에 싣는 값. 횟수가 모자라는데 영상 조회가 많은 곳([widelyViewed])은 원천이 못 재는 곳으로 보고 null 로 둔다.
     */
    fun signal(count: Int, widelyViewed: Boolean): Int? = if (count < MIN_COUNT && widelyViewed) null else count

    /** 검색 결과 — 이름이 검색어와 같은 곳끼리만, 그들이 차지한 자리 안에서 다시 놓는다. 나머지 문서의 자리는 그대로다. */
    fun <T> orderSameNames(items: List<T>, keyword: String, documentOf: (T) -> AttractionDocument): List<T> =
        reorder(items, documentOf) { nameMatches(it, keyword) { name, wanted -> name == wanted } }

    /**
     * 자동완성 — 이름이 입력으로 시작하는 곳끼리. 상점·식당([excludedCategories])은 자리를 지킨다:
     * 이동 기록에는 쇼핑몰·맛집이 많이 잡혀 함께 놓으면 관광지를 밀어낸다.
     */
    fun <T> orderNamePrefixes(
        items: List<T>,
        prefix: String,
        excludedCategories: Collection<String>,
        documentOf: (T) -> AttractionDocument,
    ): List<T> = reorder(items, documentOf) { doc ->
        doc.category !in excludedCategories && nameMatches(doc, prefix) { name, typed -> name.startsWith(typed) }
    }

    /** Stable exact-name promotion after relevance/LTR; retains order among equal matches. */
    fun <T> exactNamesFirst(items: List<T>, keyword: String, documentOf: (T) -> AttractionDocument): List<T> =
        items.sortedByDescending { nameMatches(documentOf(it), keyword) { name, wanted -> name == wanted } }

    private fun <T> reorder(items: List<T>, documentOf: (T) -> AttractionDocument, eligible: (AttractionDocument) -> Boolean): List<T> {
        val slots = items.indices.filter { i -> documentOf(items[i]).let { it.coVisitCount != null && eligible(it) } }
        if (slots.size < 2) return items
        val ordered = slots.sortedByDescending { i -> documentOf(items[i]).coVisitCount!!.let { if (it < MIN_COUNT) 0 else it } }
        val result = items.toMutableList()
        slots.zip(ordered).forEach { (slot, from) -> result[slot] = items[from] }
        return result
    }

    /**
     * 괄호 표기를 뗀 제목에서, 앞쪽 어절을 떼어 낸 나머지가 [test] 를 통과하나. 떼어 낸 어절은 주소에 나오는 지역명이어야 한다 —
     * 「경주 불국사」는 「불국사」와 같은 이름이지만 「5·18 자유공원」은 「자유공원」과 다른 곳이다.
     */
    private fun nameMatches(doc: AttractionDocument, text: String, test: (String, String) -> Boolean): Boolean {
        val wanted = compact(text)
        if (wanted.isEmpty()) return false
        val words = doc.title.replace(BRACKETED, " ").trim().split(SPACES).filter { it.isNotEmpty() }
        val address = doc.address.orEmpty()
        return words.indices.any { i ->
            words.take(i).all { it in address } && test(compact(words.drop(i).joinToString("")), wanted)
        }
    }

    private fun compact(s: String) = s.replace(SPACES, "").lowercase(Locale.ROOT)
}
