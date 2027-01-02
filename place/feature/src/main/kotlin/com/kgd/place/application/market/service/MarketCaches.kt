package com.kgd.place.application.market.service

/** 공개 시장 화면의 캐시 이름. 시장을 바꾸는 저장이 커밋된 뒤 그 시장의 키를 지운다(ADR-0124). */
object MarketCaches {
    /** 관광지 콘텐츠 번호 → 시장 id 표 하나. 시장이 아닌 관광지를 MySQL 없이 가려낸다. */
    const val IDS = "placeMarketIds"
    const val IDS_KEY = "all"

    /** 화면 응답 본문. 키는 `시장 id:언어`. */
    const val PAGE = "placeMarketPage"

    val LANGUAGES = listOf("ko", "en")
}
