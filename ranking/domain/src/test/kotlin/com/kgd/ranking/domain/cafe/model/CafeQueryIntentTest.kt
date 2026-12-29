package com.kgd.ranking.domain.cafe.model

import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import java.math.BigDecimal

class CafeQueryIntentTest : BehaviorSpec({
    Given("온도·카페인·당류 낱말이 섞인 검색어") {
        Then("낱말은 조건이 되고 나머지 글자만 이름으로 남는다") {
            CafeQueryIntent.of("아이스 아메리카노") shouldBe CafeQueryIntent("아메리카노", temperature = "ICE")
            CafeQueryIntent.of("따뜻한 아메리카노") shouldBe CafeQueryIntent("아메리카노", temperature = "HOT")
            CafeQueryIntent.of("디카페인 아메리카노") shouldBe CafeQueryIntent("아메리카노", caffeine = "decaf")
            CafeQueryIntent.of("디카페인아메리카노") shouldBe CafeQueryIntent("아메리카노", caffeine = "decaf")
            CafeQueryIntent.of("스타벅스 ICED 디카페인 카페 라떼") shouldBe CafeQueryIntent("스타벅스 카페 라떼", temperature = "ICE", caffeine = "decaf")
            CafeQueryIntent.of("카페인 없는 음료") shouldBe CafeQueryIntent(null, caffeine = "zero")
            CafeQueryIntent.of("무설탕") shouldBe CafeQueryIntent(null, maxSugar = BigDecimal.ZERO)
            CafeQueryIntent.of("디카페인") shouldBe CafeQueryIntent(null, caffeine = "decaf")
        }
        Then("줄임말은 낱말 하나가 통째로 같을 때만 풀어 쓴다") {
            CafeQueryIntent.of("아아") shouldBe CafeQueryIntent("아메리카노", temperature = "ICE")
            CafeQueryIntent.of("스벅 뜨아") shouldBe CafeQueryIntent("스벅 아메리카노", temperature = "HOT")
            CafeQueryIntent.of("아바라") shouldBe CafeQueryIntent("바닐라라떼", temperature = "ICE")
            CafeQueryIntent.of("자허블") shouldBe CafeQueryIntent("자몽허니블랙티")
            CafeQueryIntent.of("민초 프라페") shouldBe CafeQueryIntent("민트초코 프라페")
        }
        Then("이름의 일부인 글자와 조건 없는 검색어는 그대로 둔다") {
            listOf("아이스티", "아이스크림 라떼", "핫초코", "복숭아 아이스티", "음료", "제로 콜라").forEach { CafeQueryIntent.of(it) shouldBe CafeQueryIntent(it) }
            CafeQueryIntent.of("  ") shouldBe CafeQueryIntent(null)
        }
    }
    Given("온도를 고른 조회") {
        Then("온도를 밝히지 않은 메뉴는 남기고 다른 온도만 뺀다") {
            CafeQueryIntent.serves("ICE", "ICE") shouldBe true
            CafeQueryIntent.serves(null, "ICE") shouldBe true
            CafeQueryIntent.serves("", "HOT") shouldBe true
            CafeQueryIntent.serves("HOT", "ICE") shouldBe false
            CafeQueryIntent.serves("HOT", null) shouldBe true
        }
    }
})
