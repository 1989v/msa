package com.kgd.place.application.attraction.service

import com.kgd.place.application.attraction.port.AttractionLinkRepositoryPort
import com.kgd.place.application.attraction.port.AttractionRelatedRepositoryPort
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.every
import io.mockk.mockk

class AttractionCoVisitServiceTest : BehaviorSpec({
    Given("재색인이 함께 간 곳 신호를 물을 때") {
        Then("등장 횟수와, 영상 조회 합이 100만 이상인 관광지를 함께 준다") {
            val related = mockk<AttractionRelatedRepositoryPort> { every { countCoVisits() } returns mapOf(4621L to 44) }
            val links = mockk<AttractionLinkRepositoryPort> { every { findIdsWithVideoViewsAtLeast(1_000_000) } returns setOf(9L) }

            val result = AttractionCoVisitService(related, links).execute()

            result.counts shouldBe mapOf(4621L to 44)
            result.widelyViewed shouldBe setOf(9L)
        }
    }
})
