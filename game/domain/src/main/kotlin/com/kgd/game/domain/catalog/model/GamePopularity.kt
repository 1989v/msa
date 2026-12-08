package com.kgd.game.domain.catalog.model

/**
 * 인기 점수 — 최근 기간의 플레이와 찜 수를 더하고 평점을 곱해 매긴다.
 *
 * 플레이는 연 횟수에 실제로 논 판을 얹는다(이번 주 인기와 같은 무게, [GameStats.ENGAGED_WEIGHT]).
 * 찜 하나는 끝까지 논 한 판(연 것 1 + 논 것 2)과 같은 무게다. 찜은 기간으로 자르지 않는다 — 지금 아껴 둔 사람의 수다.
 * 평점은 표가 적을수록 기준 평점 쪽으로 당긴 값을 쓴다 — 한 표짜리 만점이 백 표짜리 9점을 이기지 않게.
 * 평점이 앞의 합을 뒤집지는 못한다: 곱하는 값이 1 ~ 2 사이라, 두 배 넘게 더 많이 놀고 찜한 게임은 평점과 무관하게 앞선다.
 */
object GamePopularity {
    /** 플레이를 세는 기간(일) */
    const val WINDOW_DAYS = 90L

    /** 찜 하나의 무게 — 끝까지 논 한 판과 같다 */
    const val FAVORITE_WEIGHT = 1L + GameStats.ENGAGED_WEIGHT

    /** 평점에 미리 얹어 두는 기준 표의 수 */
    const val RATING_PRIOR_VOTES = 5L

    /** 기준 표 한 장의 점수 (10점 만점) */
    const val RATING_PRIOR_SCORE = 7L

    private const val RATING_MAX = 10.0

    fun score(recentPlays: Long, recentEngaged: Long, favorites: Long, ratingSum: Long, ratingCount: Long): Double =
        (recentPlays + GameStats.ENGAGED_WEIGHT * recentEngaged + FAVORITE_WEIGHT * favorites) *
            (1.0 + adjustedRating(ratingSum, ratingCount) / RATING_MAX)

    /** 표가 적으면 기준 평점에 가깝고, 표가 쌓일수록 실제 평균에 가까워진다 */
    fun adjustedRating(ratingSum: Long, ratingCount: Long): Double =
        (ratingSum + RATING_PRIOR_SCORE * RATING_PRIOR_VOTES).toDouble() / (ratingCount + RATING_PRIOR_VOTES)
}
