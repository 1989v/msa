package com.kgd.ranking.domain.cafe.model

/** 이용 허락을 기다리는 브랜드. 저장된 음료는 남기고 공개 조회에서만 뺀다. 수집기의 HELD_BRANDS 와 같은 목록이다. */
object CafeBrandHold {
    val slugs: Set<String> = setOf("starbucks", "dalkomm", "yogerpresso")
}
