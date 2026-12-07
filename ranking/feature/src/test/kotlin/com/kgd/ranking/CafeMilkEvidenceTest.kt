package com.kgd.ranking

import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.domain.cafe.model.*
import com.kgd.ranking.infrastructure.persistence.entity.CafeEffectiveDrinkJpaEntity
import com.kgd.ranking.infrastructure.persistence.repository.CafeDrinkQueryRepository
import com.kgd.ranking.infrastructure.persistence.repository.CafeMilkEvidence
import com.querydsl.jpa.impl.JPAQueryFactory
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import org.hibernate.cfg.Configuration
import org.springframework.data.domain.PageRequest
import java.math.BigDecimal

class CafeMilkEvidenceTest : BehaviorSpec({
    val factory = Configuration().addAnnotatedClass(CafeEffectiveDrinkJpaEntity::class.java)
        .setProperty("hibernate.connection.driver_class", "org.h2.Driver")
        .setProperty("hibernate.connection.url", "jdbc:h2:mem:cafe-milk;DB_CLOSE_DELAY=-1")
        .setProperty("hibernate.hbm2ddl.auto", "create-drop").buildSessionFactory()
    val em = factory.createEntityManager()
    val repository = CafeDrinkQueryRepository(JPAQueryFactory(em))
    val product = CafeMilkEvidence.products.first { it.status == "verified" }
    val recipe = product.recipes.first()
    val fields = CafeDrinkKey.fields(recipe.drinkKey)!!
    val source = cafeItem(product.brandSlug, fields[1]).copy(temperature = recipe.temperature,
        sizeLabel = recipe.sizeLabel, volumeMl = recipe.volumeMl, sourceUrl = product.sourceUrl,
        caffeineStatus = CaffeineStatus.valueOf(fields[4]))
    beforeSpec {
        em.transaction.begin()
        listOf(source, source.copy(menuName = "미확인 동일 원문"), source.copy(menuName = "다른 출처", sourceUrl = "https://example.org/unknown"),
            source.copy(menuName = "다른 제공량", volumeMl = BigDecimal("999"))).forEach { em.persist(CafeEffectiveDrinkJpaEntity.fromDomain(it.toDomain())) }
        em.transaction.commit(); em.clear()
    }
    afterSpec { em.close(); factory.close() }
    Given("one official audited source and exact recipe tuple") {
        Then("search filters before paging and annotates list, detail and exact variants consistently") {
            val result = repository.search(CafeDrinkQuery(verifiedAlternativeMilk = true, size = 1), PageRequest.of(0,1))
            result.totalElements shouldBe 1
            result.content.single().drinkKey shouldBe recipe.drinkKey
            result.content.single().milkOptions?.status shouldBe "verified"
            repository.find(recipe.drinkKey)?.milkOptions?.options shouldBe product.options
            repository.variants(source.menuName).single().milkOptions?.sourceUrl shouldBe product.sourceUrl
            repository.search(CafeDrinkQuery(verifiedAlternativeMilk = true, brands = listOf("starbucks")), PageRequest.of(0,20)).totalElements shouldBe 0
        }
        Then("typed substitutions imply verification and count before paging while unsupported types stay empty") {
            listOf("lactose-free", "oat").forEach { type ->
                val result = repository.search(CafeDrinkQuery(milkOption = type, size = 1), PageRequest.of(0, 1))
                result.totalElements shouldBe 1
                result.content.single().drinkKey shouldBe recipe.drinkKey
                repository.search(CafeDrinkQuery(milkOption = type, verifiedAlternativeMilk = true), PageRequest.of(0, 20)).totalElements shouldBe 1
            }
            listOf("soy", "almond").forEach { type ->
                repository.search(CafeDrinkQuery(milkOption = type), PageRequest.of(0, 20)).totalElements shouldBe 0
            }
            io.kotest.assertions.throwables.shouldThrow<IllegalArgumentException> { CafeDrinkQuery(milkOption = "low-fat") }
            CafeAlternativeMilk.qualifies("verified", listOf("low-fat")) shouldBe false
            CafeAlternativeMilk.qualifies("native", listOf("oat")) shouldBe false
            CafeAlternativeMilk.qualifies("unavailable", listOf("oat")) shouldBe false
            CafeAlternativeMilk.qualifies(null, listOf("oat")) shouldBe false
            CafeAlternativeMilk.qualifies("verified", listOf("soy"), "soy") shouldBe true
            CafeAlternativeMilk.qualifies("verified", listOf("almond"), "almond") shouldBe true
        }
        Then("same product URL sibling sizes cannot mask a renewed exact tuple or its linked reference recipes") {
            val row = CafeDrinkResponse.of(source.toDomain())
            val sibling = product.copy(recipes = listOf(recipe.copy(drinkKey = "other-size", sizeLabel = "other")))
            val renewed = product.copy(recipes = listOf(recipe.copy(strict = true, kcal = row.kcal, sugarG = row.sugarG, caffeineMg = row.caffeineMg, caffeineStatus = row.caffeineStatus.name, lactoseFreeRecipeKey = "linked-lactose", oatRecipeKey = "linked-oat")))
            CafeMilkEvidence.annotate(row, listOf(sibling, renewed)).milkOptions?.lactoseFreeRecipeKey shouldBe "linked-lactose"
            CafeMilkEvidence.annotate(row, listOf(sibling, renewed)).milkOptions?.oatRecipeKey shouldBe "linked-oat"
            CafeMilkEvidence.annotate(row.copy(kcal = BigDecimal("999")), listOf(sibling, renewed)).milkOptions shouldBe null
            val unknownVolume = renewed.copy(recipes = listOf(renewed.recipes.single().copy(volumeMl = null)))
            CafeMilkEvidence.annotate(row.copy(volumeMl = null), listOf(unknownVolume)).milkOptions?.status shouldBe "verified"
        }
        Then("same name without source and serving tuple cannot inherit evidence") {
            val row = CafeDrinkResponse.of(source.toDomain())
            CafeMilkEvidence.annotate(row.copy(sourceUrl = "https://example.org/unknown")).milkOptions shouldBe null
            CafeMilkEvidence.annotate(row.copy(volumeMl = BigDecimal("999"))).milkOptions shouldBe null
            CafeMilkEvidence.annotate(row.copy(sizeLabel = "unverified")).milkOptions shouldBe null
            CafeMilkEvidence.annotate(row.copy(temperature = "unverified")).milkOptions shouldBe null
            CafeMilkEvidence.annotate(row.copy(brandSlug = "mammoth")).milkOptions shouldBe null
        }
    }
})
