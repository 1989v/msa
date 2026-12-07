package com.kgd.game.domain.catalog.model

import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.doubles.plusOrMinus
import io.kotest.matchers.comparables.shouldBeGreaterThan
import io.kotest.matchers.shouldBe

class GamePopularityTest : BehaviorSpec({

    given("인기 점수를 매길 때") {
        `when`("평가가 없는 게임이면") {
            then("기준 평점으로 친다 — 연 횟수에 실제로 논 판을 얹고 1.7 을 곱한다") {
                GamePopularity.adjustedRating(ratingSum = 0, ratingCount = 0) shouldBe 7.0
                // (10 + 2×5) × (1 + 7/10)
                GamePopularity.score(recentPlays = 10, recentEngaged = 5, ratingSum = 0, ratingCount = 0) shouldBe (34.0 plusOrMinus 1e-9)
            }
        }

        `when`("표가 적은 만점과 표가 많은 9점을 견주면") {
            then("표가 많은 쪽의 평점이 더 높게 잡힌다") {
                val oneVoteTen = GamePopularity.adjustedRating(ratingSum = 10, ratingCount = 1)
                val hundredVotesNine = GamePopularity.adjustedRating(ratingSum = 900, ratingCount = 100)
                oneVoteTen shouldBe (7.5 plusOrMinus 1e-9)
                hundredVotesNine shouldBeGreaterThan oneVoteTen
            }
        }

        `when`("두 배 넘게 더 많이 논 게임이면") {
            then("평점이 낮아도 앞선다") {
                val playedMore = GamePopularity.score(recentPlays = 21, recentEngaged = 0, ratingSum = 1, ratingCount = 1)
                val lovedMore = GamePopularity.score(recentPlays = 10, recentEngaged = 0, ratingSum = 1000, ratingCount = 100)
                playedMore shouldBeGreaterThan lovedMore
            }
        }

        `when`("최근에 한 판도 열리지 않았으면") {
            then("평점이 높아도 점수는 0 이다") {
                GamePopularity.score(recentPlays = 0, recentEngaged = 0, ratingSum = 100, ratingCount = 10) shouldBe 0.0
            }
        }
    }
})
