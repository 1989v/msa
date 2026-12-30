package com.kgd.ranking

import com.kgd.ranking.application.cafe.dto.CafeDrinkQuery
import com.kgd.ranking.application.cafe.port.CafeDrinkRepositoryPort
import com.kgd.ranking.application.cafe.port.CafeStoreRepositoryPort
import com.kgd.ranking.application.cafe.service.CafeDrinkService
import com.kgd.ranking.infrastructure.persistence.entity.CafeEffectiveDrinkJpaEntity
import com.kgd.ranking.infrastructure.persistence.repository.CafeDrinkQueryRepository
import com.querydsl.jpa.impl.JPAQueryFactory
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.every
import io.mockk.mockk
import org.hibernate.cfg.Configuration
import org.springframework.data.domain.PageRequest
import org.springframework.data.domain.Pageable
import java.math.BigDecimal

// 엔제리너스·스타벅스는 식약처 자료 행만 공개된다.
private const val PUBLIC_DATA = "https://www.data.go.kr/data/15127578/openapi.do"

class CafeComparisonOrderTest : BehaviorSpec({
    val factory = Configuration().addAnnotatedClass(CafeEffectiveDrinkJpaEntity::class.java)
        .setProperty("hibernate.connection.driver_class", "org.h2.Driver")
        .setProperty("hibernate.connection.url", "jdbc:h2:mem:cafe-comparison-order;DB_CLOSE_DELAY=-1")
        .setProperty("hibernate.hbm2ddl.auto", "create-drop")
        .buildSessionFactory()
    val em = factory.createEntityManager()
    val repository = CafeDrinkQueryRepository(JPAQueryFactory(em))
    val port = mockk<CafeDrinkRepositoryPort>()
    every { port.search(any()) } answers { firstArg<CafeDrinkQuery>().let { repository.search(it, PageRequest.of(it.page, it.size)) } }
    every { port.searchAll(any()) } answers { repository.search(firstArg(), Pageable.unpaged()).content }
    every { port.variants(any()) } answers { repository.variants(firstArg()) }
    every { port.sharedNames(any()) } answers { repository.sharedNames(firstArg()) }
    every { port.brands() } answers { repository.brands() }
    val stores = mockk<CafeStoreRepositoryPort>()
    every { stores.storeCounts() } returns mapOf("mega" to 4292L, "compose" to 3052L, "starbucks" to 2261L, "paik" to 1784L, "angelinus" to 196L)
    val service = CafeDrinkService(port, stores = stores)

    fun drink(brand: String, name: String, sugar: String, kcal: String, caffeine: String = "150") =
        cafeItem(brand, name).copy(sugarG = BigDecimal(sugar), kcal = BigDecimal(kcal), caffeineMg = BigDecimal(caffeine))
    beforeSpec {
        em.transaction.begin()
        listOf(
            drink("angelinus", "아메리카노", "0", "10").copy(sourceUrl = PUBLIC_DATA), drink("paik", "아메리카노", "2", "15"), drink("compose", "아메리카노", "0", "10"),
            drink("starbucks", "카페 아메리카노", "0", "10").copy(sourceUrl = PUBLIC_DATA), drink("mega", "아메리카노", "0", "10"),
            drink("mega", "믹스커피", "30", "200"), drink("coffeebanhada", "믹스커피", "230", "228"), drink("compose", "믹스커피", "45", "260"),
            drink("pascucci", "콜드브루 원액", "0", "51", caffeine = "937.6"), drink("paulbassett", "콜드브루", "0", "10", caffeine = "200"),
            drink("mega", "콜드브루", "0", "10", caffeine = "260"),
            drink("compose", "녹차라떼", "30", "250"), drink("mega", "말차라떼", "20", "200"),
        ).forEach { em.persist(CafeEffectiveDrinkJpaEntity.fromDomain(it.toDomain())) }
        em.transaction.commit()
        em.clear()
    }
    afterSpec { em.close(); factory.close() }

    Given("당류가 같은 아메리카노를 파는 여러 브랜드") {
        val expected = listOf("mega", "compose", "starbucks", "angelinus", "paik")
        Then("수치가 같으면 매장이 많은 브랜드부터 나오고, 「카페 아메리카노」처럼 달리 적은 같은 음료도 그 순서에 섞인다") {
            service.grouped(CafeDrinkQuery(q = "아메리카노", size = 200)).brandGroups!!.map { it.brandSlug } shouldBe expected
        }
        Then("이름이 다른 별칭은 수치가 낮아도 이름이 같은 메뉴 뒤에 온다") {
            val found = service.grouped(CafeDrinkQuery(q = "녹차라떼"))
            found.brandGroups!!.map { it.brandSlug } shouldBe listOf("compose", "mega")
            found.brandGroups!!.map { it.menus.first().representative.matchRank } shouldBe listOf(0, 1)
        }
        Then("음료 이름별 비교도 같은 순서다") {
            service.compare("아메리카노", CafeDrinkQuery()).map { it.brandSlug } shouldBe expected
        }
        Then("브랜드 목록에 매장 수가 붙고, 매장 자료가 없는 브랜드는 0이다") {
            service.brands().associate { it.brandSlug to it.storeCount }.let {
                it["mega"] shouldBe 4292L
                it["coffeebanhada"] shouldBe 0L
            }
        }
    }
    Given("당류 수치가 열량과 맞지 않는 음료") {
        Then("값은 공식 자료 그대로 두고 표시만 붙인다") {
            val row = service.execute(CafeDrinkQuery(q = "믹스커피", brands = listOf("coffeebanhada"))).content.single()
            row.sugarDoubtful shouldBe true
            row.sugarG!!.compareTo(BigDecimal("230")) shouldBe 0
            service.execute(CafeDrinkQuery(q = "믹스커피", brands = listOf("mega"))).content.single().sugarDoubtful shouldBe false
        }
        Then("당류 높은 순과 낮은 순 어느 쪽에서도 맨 뒤다") {
            listOf("desc" to listOf("compose", "mega", "coffeebanhada"), "asc" to listOf("mega", "compose", "coffeebanhada")).forEach { (direction, order) ->
                service.execute(CafeDrinkQuery(q = "믹스커피", sort = "sugar", direction = direction)).content.map { it.brandSlug } shouldBe order
                service.grouped(CafeDrinkQuery(q = "믹스커피", sort = "sugar", direction = direction)).brandGroups!!.map { it.brandSlug } shouldBe order
            }
        }
        Then("칼로리 순서에는 그대로 들어간다") {
            service.grouped(CafeDrinkQuery(q = "믹스커피", sort = "kcal", direction = "desc")).brandGroups!!.map { it.brandSlug } shouldBe listOf("compose", "coffeebanhada", "mega")
        }
    }
    Given("여러 잔으로 나눠 마시는 제품") {
        Then("카페인 높은 순에서 한 잔짜리 음료 뒤로 가고 표시가 붙는다") {
            // 검색어 없이 분류로 묻는다 — 이름 일치 등급이 같아야 수치 순서만 남는다.
            val query = CafeDrinkQuery(groups = listOf("콜드브루"), sort = "caffeine", direction = "desc")
            val found = service.grouped(query)
            found.brandGroups!!.map { it.brandSlug } shouldBe listOf("mega", "paulbassett", "pascucci")
            found.brandGroups!!.last().menus.single().representative.multiServing shouldBe true
            service.execute(query).content.map { it.brandSlug } shouldBe listOf("mega", "paulbassett", "pascucci")
        }
    }
})
