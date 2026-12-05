package com.kgd.ranking

import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.application.cafe.port.*
import com.kgd.ranking.application.cafe.service.*
import com.kgd.ranking.application.cafe.usecase.*
import com.kgd.ranking.infrastructure.persistence.entity.CafeEffectiveDrinkJpaEntity
import com.kgd.ranking.infrastructure.persistence.repository.CafeDrinkQueryRepository
import com.querydsl.jpa.impl.JPAQueryFactory
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.*
import org.hibernate.cfg.Configuration
import org.springframework.data.domain.PageRequest
import java.time.Instant
import java.time.LocalDate

class CafeSearchAliasTest : BehaviorSpec({
    val factory=Configuration().addAnnotatedClass(CafeEffectiveDrinkJpaEntity::class.java)
        .setProperty("hibernate.connection.driver_class","org.h2.Driver")
        .setProperty("hibernate.connection.url","jdbc:h2:mem:cafe-alias;DB_CLOSE_DELAY=-1")
        .setProperty("hibernate.hbm2ddl.auto","create-drop").buildSessionFactory()
    val em=factory.createEntityManager()
    val repository=CafeDrinkQueryRepository(JPAQueryFactory(em))
    val actualNames=setOf("말차 라떼","녹차라떼","Green Tea Latte")
    beforeSpec {
        em.transaction.begin()
        (listOf(cafeItem("starbucks","말차 라떼"),cafeItem("mega","녹차라떼"),cafeItem("uzi","Green Tea Latte")) +
            (1..24).map { cafeItem("starbucks","말차 과일${it}라떼") }).forEach { em.persist(CafeEffectiveDrinkJpaEntity.fromDomain(it.toDomain())) }
        em.transaction.commit();em.clear()
    }
    afterSpec { em.close();factory.close() }
    Given("more than twenty real tea names across both aliases") {
        Then("groups aliases and distinct brands in SQL before autocomplete limit") {
            listOf("말차","녹차","matcha","green tea").forEach { q ->
                val names=repository.names(q)
                names.size shouldBe 20
                val canonical=names.single { it.drinkName=="녹차라떼" }
                canonical.brandCount shouldBe 3
                canonical.rowCount shouldBe 3
                names.any { it.drinkName.contains("말차") } shouldBe false
            }
        }
        Then("search and exact comparison include every recipe while keeping original names") {
            listOf("말차라떼","녹차 라떼","matcha latte","green tea latte").forEach { q ->
                repository.search(CafeDrinkQuery(q=q),PageRequest.of(0,200)).content.map { it.menuName }.toSet() shouldBe actualNames
                repository.variants(q).map { it.menuName }.toSet() shouldBe actualNames
            }
        }
        Then("nearby exact-name matching uses the same canonical set and serving choices") {
            val drinks=mockk<CafeDrinkRepositoryPort>()
            every { drinks.variants(any()) } answers { repository.variants(firstArg()) }
            val compared=CafeDrinkService(drinks).compare("말차라떼",CafeDrinkQuery())
            val keys=compared.map { it.representative.drinkKey }
            keys.forEach { key -> every { drinks.find(key) } returns compared.single { it.representative.drinkKey==key }.representative }
            val stores=mockk<CafeStoreRepositoryPort>()
            every { stores.metadata() } returns CafeSnapshotMeta("v1",LocalDate.now(),Instant.now(),Instant.now(),"v1")
            every { stores.areas(null) } returns listOf(CafeArea("1100000000","서울","PROVINCE",null,37.5,127.0,"https://www.data.go.kr"))
            every { stores.candidates(any(),any(),any(),any(),any()) } returns compared.map { CafeStoreRecord(it.brandSlug,it.brandSlug,it.brandName,it.brandName,null,"서울 강남구",37.5,127.0,"1168000000","CONFIRMED",emptyMap()) }
            val result=CafeNearbyService(stores,drinks,true).search(CafeNearbyRequest(CafeLocation("CURRENT",37.5,127.0),drinkName="녹차라떼",selectedDrinkKeys=keys,groupByBrand=true))
            result.radiusKm shouldBe 0.5
            result.matchedBrands shouldBe 3
            result.brandGroups.mapNotNull { it.selectedDrink?.menuName }.toSet() shouldBe actualNames
        }
    }
})
