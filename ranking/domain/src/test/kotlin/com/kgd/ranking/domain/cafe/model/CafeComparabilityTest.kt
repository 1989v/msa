package com.kgd.ranking.domain.cafe.model

import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import java.math.BigDecimal

class CafeComparabilityTest : BehaviorSpec({
    fun doubtful(sugar: String?, kcal: String?) = CafeComparability.sugarContradictsEnergy(sugar?.let(::BigDecimal), kcal?.let(::BigDecimal))

    Given("당류와 열량이 함께 적힌 음료") {
        Then("당류만으로 셈한 열량이 표기 열량을 크게 넘으면 의심 수치로 본다") {
            doubtful("230", "228") shouldBe true
            doubtful("174", "561") shouldBe true
        }
        Then("반올림으로 조금 어긋난 값은 의심하지 않는다") {
            doubtful("43.5", "158.9") shouldBe false
            doubtful("56.6", "224") shouldBe false
            doubtful("1", "0") shouldBe false
            doubtful("17", "64") shouldBe false
        }
        Then("한쪽이 없으면 판정하지 않는다") {
            doubtful(null, "100") shouldBe false
            doubtful("30", null) shouldBe false
        }
    }
    Given("용기 이름이 든 메뉴") {
        Then("원액·보틀·버킷은 여러 잔 분량으로 보고, 큰 컵 한 잔은 그렇게 보지 않는다") {
            listOf("콜드브루 원액", "시그니처 더 블랙 콜드 브루 보틀", "IB 자이언트 버킷 아메리카노").forEach { CafeComparability.multiServing(it) shouldBe true }
            listOf("아메리카노 1L (DRIP)", "빽사이즈 원조커피(ICED)", "I-빅포즈 카페라떼", "기운내라임 병음료").forEach { CafeComparability.multiServing(it) shouldBe false }
        }
    }
})
