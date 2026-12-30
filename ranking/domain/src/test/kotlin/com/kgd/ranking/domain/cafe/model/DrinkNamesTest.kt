package com.kgd.ranking.domain.cafe.model

import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe

class DrinkNamesTest : BehaviorSpec({
    Given("boundary presentation tokens") {
        Then("temperature and explicit size strip repeatedly while recipe words stay") {
            listOf("H-아메리카노", "I-아메리카노", "(L) HOT 아메리카노", "아메리카노 (R)", "(EX) 아메리카노", "아메리카노 (EX)").forEach {
                DrinkNames.normalize(it) shouldBe "아메리카노"
            }
            listOf("빅 아메리카노", "빽사이즈 아메리카노", "아이스크림 라떼", "아메리카노 (오리지널)").forEach {
                DrinkNames.normalize(it) shouldBe it.replace(" ", "")
            }
            listOf("디카페인 아메리카노", "I-디카페인 아메리카노", "디카페인아메리카노").forEach { DrinkNames.normalize(it) shouldBe "아메리카노" }
            DrinkNames.normalize("디카페인") shouldBe "디카페인"
            listOf("카라멜 마키아또", "카라멜마끼아또", "아이스 카라멜 마끼야또").forEach { DrinkNames.normalize(it) shouldBe "카라멜마끼아또" }
            listOf("I-캬라멜마끼아또", "캐러멜 마키아또").forEach { DrinkNames.normalize(it) shouldBe "카라멜마끼아또" }
            DrinkNames.normalize("바닐라 라테") shouldBe "바닐라라떼"
            listOf("I-바닐라라떼", "아이스 바닐라 라떼", "(L) ICED 바닐라 라떼").forEach { DrinkNames.normalize(it) shouldBe "바닐라라떼" }
            listOf("(EX) HOT 연유 카페 라떼", "(EX) ICED 연유 카페 라떼", "연유 카페 라떼 (EX)").forEach { DrinkNames.normalize(it) shouldBe "연유카페라떼" }
            DrinkNames.normalize("  (L)  ICE   연유 라떼  ") shouldBe "연유라떼"
            DrinkNames.normalize(DrinkNames.normalize("(L) HOT 라떼")) shouldBe "라떼"
            listOf("연유라떼(라지/점보)", "연유라떼(미디엄/라지)", "연유라떼(라지)", "연유라떼(K)").forEach { DrinkNames.normalize(it) shouldBe "연유라떼" }
            listOf("원조빽스치노(BASIC)", "퐁당치노(바닐라)", "케냐(DripCoffee)").forEach { DrinkNames.normalize(it) shouldBe it }
        }
    }
    Given("정규화한 결과를 기억해 두는 검색용 이름") {
        Then("같은 이름을 다시 물어도, 기억할 개수를 넘겨도, 기억하지 않는 긴 이름도 정규화한 그대로다") {
            val names = listOf("ICE 카페 라테", "(HOT) 캬라멜 마키아또", "아메리카노 L", "Café Latte", "디카페인 바닐라라떼")
            fun expected(name: String) = DrinkNames.normalize(name).lowercase()
            repeat(2) { names.forEach { CafeSearchNames.canonical(it) shouldBe expected(it) } }
            (1..20_100).forEach { CafeSearchNames.canonical("메뉴 $it") shouldBe "메뉴$it" }
            names.forEach { CafeSearchNames.canonical(it) shouldBe expected(it) }
            val long = "ICE " + "바닐라 라테".repeat(20)
            CafeSearchNames.canonical(long) shouldBe expected(long)
        }
    }
})
