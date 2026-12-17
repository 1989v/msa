package com.kgd.place.application.attraction.usecase

/** 관광지별 「함께 간 곳」 등장 횟수 — 재색인이 회차당 한 번 읽어 동명 관광지의 검색 순서에 쓴다. */
interface GetAttractionCoVisitsUseCase {
    fun execute(): Result

    /**
     * [counts] 는 관광지 id → 그곳을 연관 대상으로 가진 다른 출발의 수.
     * [widelyViewed] 는 영상 조회가 많은 관광지다 — 원천이 차량 이동 기록이라 걸어서 가는 도심 명소의 횟수가 비는데, 그런 곳을 가려내는 근거로 쓴다.
     */
    data class Result(val counts: Map<Long, Int>, val widelyViewed: Set<Long>)
}
