package com.kgd.search.domain.attraction.model

import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe

/** 횟수는 운영 연관 관광지 202611 실측이다. */
class AttractionCoVisitTest : BehaviorSpec({
    fun place(title: String, address: String, count: Int?, category: String = "history") = AttractionDocument(
        id = "$title@$address", contentId = "1", lang = "ko", title = title, latitude = 37.0, longitude = 127.0,
        address = address, category = category, coVisitCount = count,
    )
    fun List<AttractionDocument>.order(keyword: String) = AttractionCoVisit.orderSameNames(this, keyword) { it }.map { it.address }
    fun List<AttractionDocument>.suggest(prefix: String) =
        AttractionCoVisit.orderNamePrefixes(this, prefix, listOf("shopping", "food")) { it }.map { it.title }

    given("검색 결과에 이름이 같은 관광지가 여럿일 때") {
        then("많이 함께 간 곳이 앞에 온다") {
            listOf(
                place("용문사", "전남광주통합특별시 여수시", 0),
                place("용문사", "경기도 양평군", 27),
            ).order("용문사") shouldBe listOf("경기도 양평군", "전남광주통합특별시 여수시")
        }
        then("지역명이 앞에 붙고 괄호 표기가 뒤에 붙은 제목도 같은 이름이다") {
            listOf(
                place("법주사", "대구광역시 군위군", 0),
                place("보은 법주사 [유네스코 세계유산]", "충청북도 보은군", 23),
            ).order("법주사") shouldBe listOf("충청북도 보은군", "대구광역시 군위군")
        }
        then("앞말이 지역명이 아니면 다른 곳이라 자리를 바꾸지 않는다") {
            listOf(
                place("자유공원", "인천광역시 제물포구", 0),
                place("5·18 자유공원", "전남광주통합특별시 서구", 50),
            ).order("자유공원") shouldBe listOf("인천광역시 제물포구", "전남광주통합특별시 서구")
        }
        then("이름이 다른 문서의 자리는 그대로 두고 그 사이에서만 바꾼다") {
            listOf(
                place("보문사", "서울특별시 성북구", 0),
                place("보문산", "대전광역시 중구", 90),
                place("보문사", "인천광역시 강화군", 34),
            ).order("보문사") shouldBe listOf("인천광역시 강화군", "대전광역시 중구", "서울특별시 성북구")
        }
        then("하한 10회 미만끼리는 검색 순서를 지킨다 — 9회는 0회와 같고 10회부터 앞선다") {
            listOf(place("석굴암", "경상북도 경주시", 0), place("석굴암", "경기도 양주시", 9)).order("석굴암") shouldBe
                listOf("경상북도 경주시", "경기도 양주시")
            listOf(place("석굴암", "경상북도 경주시", 0), place("석굴암", "경기도 양주시", 10)).order("석굴암") shouldBe
                listOf("경기도 양주시", "경상북도 경주시")
        }
        then("횟수를 모르는 곳은 자리를 지킨다 — 서울 남산공원이 화순 남산공원에 밀리지 않는다") {
            listOf(place("남산공원", "서울특별시 중구", null), place("남산공원", "전남광주통합특별시 화순군", 10))
                .order("남산공원") shouldBe listOf("서울특별시 중구", "전남광주통합특별시 화순군")
        }
    }

    given("exact destination names") {
        val museum = place("수원화성박물관", "경기도 수원시", 100)
        val landmark = place("수원 화성 [유네스코 세계유산]", "경기도 수원시", null)
        then("normalized landmark beats museum without requiring co-visit evidence") {
            AttractionCoVisit.exactNamesFirst(listOf(museum, landmark), "수원 화성") { it } shouldBe listOf(landmark, museum)
        }
        then("museum query retains museum first") {
            AttractionCoVisit.exactNamesFirst(listOf(landmark, museum), "수원화성박물관") { it } shouldBe listOf(museum, landmark)
        }
    }

    given("색인에 싣는 값") {
        then("횟수가 모자란데 영상 조회가 많으면 모름이고, 나머지는 횟수 그대로다") {
            AttractionCoVisit.signal(0, widelyViewed = true) shouldBe null
            AttractionCoVisit.signal(9, widelyViewed = true) shouldBe null
            AttractionCoVisit.signal(10, widelyViewed = true) shouldBe 10
            AttractionCoVisit.signal(0, widelyViewed = false) shouldBe 0
        }
    }

    given("자동완성") {
        val typed = listOf(
            place("불국사", "서울특별시 강남구", 0),
            place("불국사한옥팜스테이", "경상북도 경주시", 0, "stay"),
            place("경주 불국사 [유네스코 세계유산]", "경상북도 경주시", 44),
        )
        then("이름을 다 치기 전에도 많이 함께 간 곳이 첫 줄이다") {
            typed.suggest("불국").first() shouldBe "경주 불국사 [유네스코 세계유산]"
            typed.suggest("불국사").first() shouldBe "경주 불국사 [유네스코 세계유산]"
        }
        then("상점·식당은 횟수가 많아도 앞으로 오지 않는다") {
            listOf(place("남문", "경기도 수원시", 0), place("남문시장 만두", "경기도 수원시", 80, "food")).suggest("남문") shouldBe
                listOf("남문", "남문시장 만두")
        }
    }
})
