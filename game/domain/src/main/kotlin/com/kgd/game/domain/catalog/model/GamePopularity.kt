package com.kgd.game.domain.catalog.model

/**
 * 인기 점수 — 최근 기간의 플레이에 평점을 곱해 매긴다.
 *
 * 플레이는 연 횟수에 실제로 논 판을 얹는다(이번 주 인기와 같은 무게, [GameStats.ENGAGED_WEIGHT]).
 * 평점은 표가 적을수록 기준 평점 쪽으로 당긴 값을 쓴다 — 한 표짜리 만점이 백 표짜리 9점을 이기지 않게.
 * 평점이 플레이를 뒤집지는 못한다: 곱하는 값이 1 ~ 2 사이라, 두 배 넘게 더 많이 논 게임은 평점과 무관하게 앞선다.
 */
object GamePopularity {
    /** 플레이를 세는 기간(일) */
    const val WINDOW_DAYS = 90L

    /** 평점에 미리 얹어 두는 기준 표의 수 */
    const val RATING_PRIOR_VOTES = 5L

    /** 기준 표 한 장의 점수 (10점 만점) */
    const val RATING_PRIOR_SCORE = 7L

    private const val RATING_MAX = 10.0

    fun score(recentPlays: Long, recentEngaged: Long, ratingSum: Long, ratingCount: Long): Double =
        (recentPlays + GameStats.ENGAGED_WEIGHT * recentEngaged) * (1.0 + adjustedRating(ratingSum, ratingCount) / RATING_MAX)

    /** 표가 적으면 기준 평점에 가깝고, 표가 쌓일수록 실제 평균에 가까워진다 */
    fun adjustedRating(ratingSum: Long, ratingCount: Long): Double =
        (ratingSum + RATING_PRIOR_SCORE * RATING_PRIOR_VOTES).toDouble() / (ratingCount + RATING_PRIOR_VOTES)
}
