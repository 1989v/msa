package com.kgd.place.presentation.map

import com.kgd.place.application.map.usecase.AcquireMapLoadUseCase
import com.kgd.place.domain.map.model.PaidMapProvider
import com.kgd.place.presentation.map.controller.MapLoadController
import com.kgd.place.presentation.map.controller.MapLoadRequest
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.every
import io.mockk.mockk
import io.mockk.verify

class MapLoadControllerTest : BehaviorSpec({

    val browser = "Mozilla/5.0 (iPhone; CPU iPhone OS 19_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/19.1 Mobile/15E148 Safari/604.1"
    val yeti = "Mozilla/5.0 (compatible; Yeti/1.1; +https://naver.me/spd)"

    fun useCase(chosen: PaidMapProvider?) = mockk<AcquireMapLoadUseCase>().also { every { it.execute(any()) } returns chosen }

    Given("화면이 띄울 지도를 물을 때") {
        Then("상한 안이면 네이버, 닿았으면 무료 지도를 답하고 응답은 캐시하지 않는다") {
            val response = MapLoadController(useCase(PaidMapProvider.NAVER)).acquire(browser, null)
            response.body?.data?.map shouldBe "NAVER"
            response.headers.cacheControl shouldBe "no-store"
            MapLoadController(useCase(null)).acquire(browser, null).body?.data?.map shouldBe "OPEN"
        }
        Then("화면이 보낸 확인 값을 그대로 넘긴다") {
            val useCase = useCase(null)
            MapLoadController(useCase).acquire(browser, MapLoadRequest("token"))
            verify(exactly = 1) { useCase.execute("token") }
        }
        Then("크롤러와 UA 없는 요청은 띄우지 않고 사용량도 올리지 않는다") {
            listOf(yeti, null).forEach { userAgent ->
                val useCase = useCase(PaidMapProvider.NAVER)
                MapLoadController(useCase).acquire(userAgent, null).body?.data?.map shouldBe "NONE"
                verify(exactly = 0) { useCase.execute(any()) }
            }
        }
    }
})
