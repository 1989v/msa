package com.kgd.ranking

import com.kgd.ranking.application.cafe.dto.CafeBrandCount
import com.kgd.ranking.application.cafe.dto.CafeDrinkNameCount
import com.kgd.ranking.application.cafe.dto.CafeDrinkPage
import com.kgd.ranking.application.cafe.dto.CafeDrinkQuery
import com.kgd.ranking.application.cafe.port.CafeDrinkRepositoryPort
import com.kgd.ranking.application.cafe.service.CafeDrinkService
import com.kgd.ranking.domain.cafe.model.CafeMatchType
import com.kgd.ranking.infrastructure.persistence.entity.CafeEffectiveDrinkJpaEntity
import com.kgd.ranking.infrastructure.persistence.repository.CafeDrinkQueryRepository
import com.querydsl.jpa.impl.JPAQueryFactory
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.every
import io.mockk.mockk
import io.mockk.slot
import io.mockk.verify
import org.hibernate.cfg.Configuration
import org.springframework.data.domain.PageRequest
import java.math.BigDecimal
import java.time.LocalDate

// 스타벅스·요거프레소는 식약처 자료 행만 공개된다.
private const val PUBLIC_DATA = "https://www.data.go.kr/data/15127578/openapi.do"

class CafeSearchQualityTest : BehaviorSpec({
    val factory = Configuration().addAnnotatedClass(CafeEffectiveDrinkJpaEntity::class.java)
        .setProperty("hibernate.connection.driver_class", "org.h2.Driver")
        .setProperty("hibernate.connection.url", "jdbc:h2:mem:cafe-search-quality;DB_CLOSE_DELAY=-1")
        .setProperty("hibernate.hbm2ddl.auto", "create-drop")
        .buildSessionFactory()
    val em = factory.createEntityManager()
    val repository = CafeDrinkQueryRepository(JPAQueryFactory(em))
    fun search(query: CafeDrinkQuery) = repository.search(query, PageRequest.of(0, 50))
    beforeSpec {
        em.transaction.begin()
        listOf(
            cafeItem("compose", "아메리카노"), cafeItem("mega", "아메리카노"),
            cafeItem("starbucks", "카페 아메리카노").copy(sourceUrl = PUBLIC_DATA), cafeItem("ediya", "(L) HOT 카페 아메리카노").copy(temperature = "HOT", sizeLabel = "L"),
            cafeItem("gongcha", "아메리카노 (ESP)"), cafeItem("paik", "헤이즐넛 아메리카노"),
            cafeItem("compose", "I-캬라멜마끼아또"), cafeItem("mega", "카라멜 마끼아또"),
            cafeItem("yogerpresso", "딸기 스무디").copy(temperature = null, sourceUrl = PUBLIC_DATA), cafeItem("mega", "딸기 스무디").copy(temperature = "HOT"),
            cafeItem("paik", "카페라떼").copy(menuNameEn = "Caffe Latte"),
        ).forEach { em.persist(CafeEffectiveDrinkJpaEntity.fromDomain(it.toDomain())) }
        em.transaction.commit()
        em.clear()
    }
    afterSpec { em.close(); factory.close() }

    Given("브랜드마다 이름을 조금씩 다르게 적은 같은 음료") {
        Then("「아메리카노」는 「카페 아메리카노」와 「아메리카노 (ESP)」를 별칭으로 함께 찾고 다른 레시피는 넣지 않는다") {
            val found = search(CafeDrinkQuery(q = "아메리카노"))
            found.content.associate { it.brandSlug to it.matchType } shouldBe mapOf(
                "compose" to CafeMatchType.EXACT, "mega" to CafeMatchType.EXACT,
                "starbucks" to CafeMatchType.SIMILAR, "ediya" to CafeMatchType.SIMILAR, "gongcha" to CafeMatchType.SIMILAR,
            )
        }
        Then("브랜드 이름이나 줄임말을 앞에 붙여도 그 브랜드의 음료가 나온다") {
            search(CafeDrinkQuery(q = "스타벅스 아메리카노")).content.map { it.menuName } shouldBe listOf("카페 아메리카노")
            search(CafeDrinkQuery(q = "이디야 아메리카노")).content.map { it.brandSlug } shouldBe listOf("ediya")
            search(CafeDrinkQuery(q = "메가 아메리카노")).content.map { it.brandSlug } shouldBe listOf("mega")
        }
        Then("「캬라멜」로 적은 메뉴도 「카라멜마끼아또」 한 이름으로 묶인다") {
            search(CafeDrinkQuery(q = "카라멜마끼아또")).content.map { it.brandSlug }.toSet() shouldBe setOf("compose", "mega")
            repository.sharedNames(2).map { it.drinkName }.contains("카라멜마끼아또") shouldBe true
        }
        Then("영문 메뉴 이름의 일부로도 찾는다") {
            search(CafeDrinkQuery(q = "latte")).content.map { it.menuName } shouldBe listOf("카페라떼")
        }
    }
    Given("온도를 밝히지 않은 메뉴가 있는 브랜드") {
        Then("ICE와 HOT 어느 쪽을 골라도 그 메뉴는 남고 반대 온도만 빠진다") {
            search(CafeDrinkQuery(q = "딸기 스무디", temperature = "ICE")).content.map { it.brandSlug } shouldBe listOf("yogerpresso")
            search(CafeDrinkQuery(q = "딸기 스무디", temperature = "HOT")).content.map { it.brandSlug }.toSet() shouldBe setOf("yogerpresso", "mega")
        }
    }
    Given("조건 낱말이나 줄임말이 든 검색어") {
        val port = mockk<CafeDrinkRepositoryPort>()
        val asked = slot<CafeDrinkQuery>()
        every { port.search(capture(asked)) } returns CafeDrinkPage(emptyList(), 0, 0, 20)
        every { port.searchAll(capture(asked)) } returns emptyList()
        every { port.sharedNames(2) } returns listOf(CafeDrinkNameCount("아메리카노", 29, 110), CafeDrinkNameCount("자몽에이드", 12, 27))
        every { port.names(any()) } returns emptyList()
        every { port.brands() } returns listOf(CafeBrandCount("mega", "메가MGC커피", 1, emptyList(), LocalDate.of(2026, 12, 1)))
        val service = CafeDrinkService(port)
        Then("저장소에는 이름만 넘기고 온도·디카페인·당류는 조건으로 넘긴다") {
            service.execute(CafeDrinkQuery(q = "아아"))
            asked.captured shouldBe CafeDrinkQuery(q = "아메리카노", temperature = "ICE")
            service.execute(CafeDrinkQuery(q = "디카페인 아메리카노"))
            asked.captured shouldBe CafeDrinkQuery(q = "아메리카노", caffeine = "decaf")
            service.execute(CafeDrinkQuery(q = "무설탕 라떼"))
            asked.captured shouldBe CafeDrinkQuery(q = "라떼", maxSugar = BigDecimal.ZERO)
            service.names("아이스 바닐라")
            verify { port.names("바닐라") }
        }
        Then("화면에서 직접 고른 온도가 검색어의 낱말보다 앞선다") {
            service.execute(CafeDrinkQuery(q = "아이스 아메리카노", temperature = "HOT"))
            asked.captured shouldBe CafeDrinkQuery(q = "아메리카노", temperature = "HOT")
        }
        Then("결과가 없으면 글자가 거의 같은 이름을 내주고, 브랜드를 붙인 검색어에는 그 이름 자체를 내준다") {
            service.execute(CafeDrinkQuery(q = "아메리카느")).suggestions shouldBe listOf("아메리카노")
            service.grouped(CafeDrinkQuery(q = "스타벅스 자몽에이드")).suggestions shouldBe listOf("자몽에이드")
            service.execute(CafeDrinkQuery(q = "아메리카느", page = 1)).suggestions shouldBe emptyList()
        }
        Then("브랜드 목록은 보관한 것을 다시 내준다") {
            service.brands() shouldBe service.brands()
            verify(exactly = 1) { port.brands() }
        }
    }
})
