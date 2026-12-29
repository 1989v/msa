package com.kgd.ranking.domain.cafe.model

import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe

class CafeNameSuggestionsTest : BehaviorSpec({
    val names = listOf("아메리카노" to 29, "꿀아메리카노" to 5, "바닐라라떼" to 23, "카페라떼" to 32, "자몽에이드" to 12, "레몬에이드" to 9)
    Given("결과가 없는 검색어") {
        Then("자모 한두 개가 다른 이름을 가까운 순으로 내준다") {
            CafeNameSuggestions.similar("아메리카느", names) shouldBe listOf("아메리카노")
            CafeNameSuggestions.similar("바닐라라떄", names) shouldBe listOf("바닐라라떼")
            CafeNameSuggestions.similar("아이스 아메리카느", names) shouldBe listOf("아메리카노")
        }
        Then("같은 이름은 브랜드 낱말을 떼어 냈을 때만 내준다") {
            CafeNameSuggestions.similar("자몽에이드", names) shouldBe emptyList()
            CafeNameSuggestions.similar("자몽에이드", names, includeSame = true) shouldBe listOf("자몽에이드")
        }
        Then("멀리 떨어진 이름과 너무 짧은 검색어에는 내주지 않는다") {
            CafeNameSuggestions.similar("흑임자빙수", names) shouldBe emptyList()
            CafeNameSuggestions.similar("ㅇ", names) shouldBe emptyList()
        }
    }
})
