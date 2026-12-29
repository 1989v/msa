package com.kgd.ranking

import com.kgd.ranking.application.cafe.port.CafeDrinkRepositoryPort
import com.kgd.ranking.application.cafe.service.CafeDrinkService
import com.kgd.ranking.infrastructure.persistence.entity.CafeEffectiveDrinkJpaEntity
import com.kgd.ranking.infrastructure.persistence.repository.CafeDrinkQueryRepository
import com.querydsl.jpa.impl.JPAQueryFactory
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.every
import io.mockk.mockk
import io.mockk.verify
import org.hibernate.cfg.Configuration

class CafeSharedNamesTest : BehaviorSpec({
    val factory = Configuration().addAnnotatedClass(CafeEffectiveDrinkJpaEntity::class.java)
        .setProperty("hibernate.connection.driver_class", "org.h2.Driver")
        .setProperty("hibernate.connection.url", "jdbc:h2:mem:cafe-shared;DB_CLOSE_DELAY=-1")
        .setProperty("hibernate.hbm2ddl.auto", "create-drop")
        .buildSessionFactory()
    val em = factory.createEntityManager()
    val repository = CafeDrinkQueryRepository(JPAQueryFactory(em))
    beforeSpec {
        em.transaction.begin()
        // 자동완성 상한(스무 개)을 넘겨도 전부 나오는지 보려고 두 곳이 함께 파는 이름을 스물다섯 개 둔다.
        (1..25).forEach { n -> listOf("a", "b").forEach { brand -> em.persist(CafeEffectiveDrinkJpaEntity.fromDomain(cafeItem(brand, "공통음료$n").toDomain())) } }
        listOf("a", "b", "c").forEach { brand -> em.persist(CafeEffectiveDrinkJpaEntity.fromDomain(cafeItem(brand, "아메리카노").toDomain())) }
        em.persist(CafeEffectiveDrinkJpaEntity.fromDomain(cafeItem("a", "아메리카노").copy(sizeLabel = "Grande").toDomain()))
        em.persist(CafeEffectiveDrinkJpaEntity.fromDomain(cafeItem("a", "한곳음료").toDomain()))
        em.transaction.commit()
        em.clear()
    }
    afterSpec { em.close(); factory.close() }
    Given("세 곳, 두 곳, 한 곳이 파는 음료 이름") {
        Then("기준 브랜드 수를 넘는 이름을 상한 없이 돌려주고 브랜드 수가 많은 순으로 놓는다") {
            val shared = repository.sharedNames(2)
            shared.size shouldBe 26
            shared.first().drinkName shouldBe "아메리카노"
            shared.first().brandCount shouldBe 3
            shared.first().rowCount shouldBe 4L
            shared.none { it.drinkName == "한곳음료" } shouldBe true
            repository.sharedNames(3).map { it.drinkName } shouldBe listOf("아메리카노")
            repository.names("").size shouldBe 20
        }
        Then("한 곳만 파는 이름은 기준을 낮춰 요청해도 내주지 않는다") {
            val port = mockk<CafeDrinkRepositoryPort>()
            every { port.sharedNames(any()) } returns emptyList()
            CafeDrinkService(port).sharedNames(1)
            verify { port.sharedNames(2) }
        }
    }
})
