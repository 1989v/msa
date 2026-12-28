package com.kgd.ranking.domain.cafe.model

/**
 * 공식 사이트 값을 쓰지 않고 식약처 공공데이터 행만 공개하는 브랜드. 다른 출처의 행은 저장돼 있어도 공개 조회에서 뺀다.
 * 수집기 `cafe_public_nutrition.py` 의 BRANDS 와 같은 목록이다.
 */
object CafeBrandHold {
    const val PUBLIC_DATA_URL_PREFIX = "https://www.data.go.kr/"
    val slugs: Set<String> = setOf(
        "starbucks", "banapresso", "dalkomm", "yogerpresso", "hollys", "angelinus", "coffeeni",
        "theliter", "palgongtea", "droptop", "blushaak", "cafegate", "dessert39", "caffetiamo",
        "caffebene",
    )
}
