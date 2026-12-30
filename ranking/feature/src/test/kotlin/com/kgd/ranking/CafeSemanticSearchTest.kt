package com.kgd.ranking

import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.application.cafe.port.*
import com.kgd.ranking.application.cafe.service.*
import com.kgd.ranking.application.admin.port.RankingAdminPort
import com.kgd.ranking.application.admin.dto.AdminConflict
import com.kgd.ranking.domain.cafe.model.*
import com.kgd.ranking.infrastructure.persistence.adapter.CafeSearchConceptAdapter
import com.kgd.ranking.infrastructure.persistence.entity.CafeEffectiveDrinkJpaEntity
import com.kgd.ranking.infrastructure.persistence.entity.RankingAdminRecord
import com.kgd.ranking.infrastructure.persistence.repository.*
import com.kgd.ranking.presentation.controller.CafeSearchConceptController
import com.kgd.common.exception.ForbiddenException
import com.kgd.common.exception.UnauthorizedException
import com.querydsl.jpa.impl.JPAQueryFactory
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.assertions.throwables.shouldThrow
import io.kotest.matchers.shouldBe
import io.mockk.*
import org.hibernate.cfg.Configuration
import org.springframework.data.domain.PageRequest
import tools.jackson.databind.json.JsonMapper
import java.math.BigDecimal
import java.util.Optional

class CafeSemanticSearchTest : BehaviorSpec({
    val factory = Configuration().addAnnotatedClass(CafeEffectiveDrinkJpaEntity::class.java)
        .setProperty("hibernate.connection.driver_class", "org.h2.Driver")
        .setProperty("hibernate.connection.url", "jdbc:h2:mem:cafe-semantic;DB_CLOSE_DELAY=-1")
        .setProperty("hibernate.hbm2ddl.auto", "create-drop").buildSessionFactory()
    val em = factory.createEntityManager()
    var dictionary = CafeSearchDictionary()
    val concepts = object : CafeSearchConceptPort {
        override fun dictionary() = dictionary
        override fun save(dictionary: CafeSearchDictionary) { /* used only through mocked persistence below */ }
    }
    val repository = CafeDrinkQueryRepository(JPAQueryFactory(em), concepts)
    val fixtures = listOf(
        cafeItem("a", "녹차라떼").copy(sugarG = BigDecimal("20")),
        cafeItem("b", "말차 라떼").copy(sugarG = BigDecimal("1")),
        cafeItem("c", "제주말차라떼").copy(sugarG = BigDecimal("2")),
        cafeItem("tea", "녹차").copy(sugarG = BigDecimal.ZERO),
        cafeItem("tea", "그린티").copy(sugarG = BigDecimal.ZERO),
        cafeItem("cream", "말차크림라떼"),
        cafeItem("fruit", "말차망고치즈라떼"),
        cafeItem("new", "브랜드 특별 음료"),
        cafeItem("juice", "제주감귤주스"),
        cafeItem("cream-other", "딸기크림라떼"),
        cafeItem("beans", "바닐라빈카페라떼"),
        cafeItem("milk", "연유카페라떼"),
        cafeItem("mocha", "카페 모카"),
        cafeItem("sesame", "흑임자라떼"),
        cafeItem("paulbassett", "카페라떼"),
        cafeItem("coffeebean", "카페라떼"),
    )
    fun search(q: String, match: String = "all", related: Boolean = false, page: Int = 0, size: Int = 200) = repository.search(CafeDrinkQuery(q = q, match = match, includeRelated = related, page = page, size = size), PageRequest.of(page, size))
    beforeSpec {
        em.transaction.begin()
        fixtures.forEach { em.persist(CafeEffectiveDrinkJpaEntity.fromDomain(it.toDomain())) }
        em.transaction.commit(); em.clear()
    }
    afterSpec { em.close(); factory.close() }
    afterEach { dictionary = CafeSearchDictionary() }
    Given("finite deliberate recipes and literal identity") {
        Then("full latte excludes plain tea and unknown ingredient combinations, exact ranks before less sugar") {
            search("녹차라떼").content.map { it.brandSlug } shouldBe listOf("a", "b", "c")
            search("녹차라떼").content.map { it.matchType } shouldBe listOf(CafeMatchType.EXACT, CafeMatchType.SIMILAR, CafeMatchType.SIMILAR)
            search("녹차라떼").content.map { it.matchReason } shouldBe listOf(CafeMatchReason.EXACT_NAME, CafeMatchReason.REGISTERED_ALIAS, CafeMatchReason.REGISTERED_ALIAS)
            repository.names("녹차라떼").first { it.drinkName == "녹차라떼" }.matchReason shouldBe CafeMatchReason.EXACT_NAME
            repository.names("녹차라떼").first { it.drinkName == "말차라떼" }.matchReason shouldBe CafeMatchReason.REGISTERED_ALIAS
            search("녹차라떼", size = 1).totalElements shouldBe 3
            search("녹차라떼", page = 1, size = 1).content.single().brandSlug shouldBe "b"
            repository.variants("그린티라떼").map { it.brandSlug }.toSet() shouldBe setOf("a", "b", "c")
        }
        Then("bare and English query aliases resolve recipes without making plain tea a latte alias") {
            search("녹차").content.map { it.brandSlug }.toSet() shouldBe setOf("a", "b", "c", "tea")
            listOf("말차", "matcha", "green tea", "matcha latte", "그린티라떼").forEach { q ->
                search(q).content.map { it.brandSlug }.toSet() shouldBe setOf("a", "b", "c")
            }
            repository.names("녹차").first().drinkName shouldBe "녹차"
            repository.names("녹차라떼").first().drinkName shouldBe "녹차라떼"
        }
        Then("related is deliberate and opt-in, unknown partial remains literal") {
            search("녹차라떼", "related").content.map { it.brandSlug } shouldBe listOf("cream")
            search("녹차라떼", "related").content.single().matchReason shouldBe CafeMatchReason.RELATED
            search("녹차라떼", related = true).content.map { it.brandSlug } shouldBe listOf("a", "b", "c", "cream")
            search("말차망고").content.single().brandSlug shouldBe "fruit"
            search("말차망고").content.single().matchReason shouldBe null
            search("녹차라떼", "exact").content.single().brandSlug shouldBe "a"
            search("녹차라떼", "similar").content.map { it.brandSlug } shouldBe listOf("b", "c")
            repository.search(CafeDrinkQuery(q = "녹차", drinkName = "말차라떼", match = "similar"), PageRequest.of(0, 20)).totalElements shouldBe 3
        }
        Then("related actual recipes never promote the base recipe to similar, and broad partials preserve literal hits") {
            search("말차크림라떼").content.map { it.brandSlug } shouldBe listOf("cream")
            search("말차크림라떼", "similar").totalElements shouldBe 0
            search("말차크림라떼", "related").content.map { it.brandSlug }.toSet() shouldBe setOf("a", "b", "c")
            repository.names("말차크림라떼").map { it.drinkName } shouldBe listOf("말차크림라떼")
            search("제주").content.any { it.brandSlug == "juice" && it.matchType == null } shouldBe true
            search("제주").content.map { it.brandSlug }.toSet() shouldBe setOf("juice", "c")
            repository.names("제주").any { it.drinkName == "녹차라떼" } shouldBe true
            search("크림").content.any { it.brandSlug == "cream-other" && it.matchType == null } shouldBe true
            repository.search(CafeDrinkQuery(q = "제주", drinkName = "녹차라떼"), PageRequest.of(0, 20)).content.map { it.brandSlug }.toSet() shouldBe setOf("a", "b", "c")
        }
        Then("approved recipe-specific synonyms work without arbitrary ingredient replacements") {
            listOf("바닐라라떼" to "beans", "돌체라떼" to "milk", "cafe mocha" to "mocha", "검은깨라떼" to "sesame").forEach { (q, brand) -> search(q).content.single().brandSlug shouldBe brand }
            repository.names("바닐라").any { it.drinkName == "바닐라빈카페라떼" } shouldBe true
            listOf("연유" to "돌체라떼", "검은" to "검은깨라떼").forEach { (typed, selected) ->
                val names = repository.names(typed)
                names.isNotEmpty() shouldBe true
                repository.search(CafeDrinkQuery(q = typed, drinkName = selected), PageRequest.of(0, 20)).totalElements shouldBe 1
            }
        }
        Then("one brand key reclassification cannot change ordinary alias identity for other brands") {
            val key = CafeDrinkKey.of(fixtures.single { it.brandSlug == "b" }.toDomain())
            dictionary = dictionary.copy(concepts = dictionary.concepts.map { if (it.id == "green-tea-latte") it.copy(assignments = listOf(CafeConceptAssignment(key, CafeMatchType.RELATED))) else it })
            search("말차라떼", "similar").content.map { it.brandSlug }.toSet() shouldBe setOf("a", "c")
            search("말차라떼").content.first().brandSlug shouldBe "b"
            search("말차라떼").content.first().matchType shouldBe CafeMatchType.EXACT
        }
        Then("manual stable keys reclassify, exclude, and participate in autocomplete immediately") {
            val key = CafeDrinkKey.of(fixtures.single { it.brandSlug == "new" }.toDomain())
            dictionary = dictionary.copy(concepts = dictionary.concepts.map { if (it.id == "green-tea-latte") it.copy(assignments = listOf(CafeConceptAssignment(key, CafeMatchType.RELATED))) else it })
            search("녹차라떼", "related").content.map { it.brandSlug }.toSet() shouldBe setOf("cream", "new")
            search("브랜드특별음료").content.map { it.brandSlug } shouldBe listOf("new")
            search("브랜드특별음료", "related").content.any { it.brandSlug == "a" } shouldBe true
            dictionary = dictionary.copy(concepts = dictionary.concepts.map { if (it.id == "green-tea-latte") it.copy(assignments = listOf(CafeConceptAssignment(key, CafeMatchType.SIMILAR))) else it }, excludedDrinkKeys = listOf(CafeDrinkKey.of(fixtures.first { it.brandSlug == "b" }.toDomain())))
            search("녹차라떼").content.map { it.brandSlug }.toSet() shouldBe setOf("a", "c", "new")
            repository.names("녹차라떼").any { it.drinkName == "브랜드특별음료" && it.matchType == CafeMatchType.SIMILAR } shouldBe true
            search("녹차라떼").content.single { it.brandSlug == "new" }.matchReason shouldBe CafeMatchReason.SIMILAR
            repository.names("녹차라떼").single { it.drinkName == "브랜드특별음료" }.matchReason shouldBe CafeMatchReason.SIMILAR
        }
    }
    Given("shared brand and administrator search intent") {
        Then("brand exact, aliases, partial and mixed search resolve actual menus with filters") {
            listOf("폴바셋", "폴 바셋", "paulbassett", "폴바").forEach { q ->
                search(q).content.map { it.brandSlug }.toSet() shouldBe setOf("paulbassett")
                val suggestion = repository.names(q).single { it.brandSlug == "paulbassett" }
                repository.search(CafeDrinkQuery(brands = listOf(suggestion.brandSlug!!)), PageRequest.of(0,20)).content.map { it.brandSlug }.toSet() shouldBe setOf("paulbassett")
            }
            search("폴바셋 카페라떼").content.map { it.brandSlug } shouldBe listOf("paulbassett")
            repository.names("폴바셋 카페라떼").map { it.drinkName } shouldBe listOf("카페라떼")
            repository.names("폴바셋").filter { it.brandSlug == null }.all { suggestion ->
                repository.search(CafeDrinkQuery(q = "폴바셋", drinkName = suggestion.drinkName), PageRequest.of(0,20)).totalElements > 0
            } shouldBe true
            search("커피빈").content.map { it.brandSlug } shouldBe listOf("coffeebean")
            repository.search(CafeDrinkQuery(q = "폴바셋", brands = listOf("coffeebean")), PageRequest.of(0,20)).totalElements shouldBe 0
        }
        Then("hidden dictionary expansion disappears but real literal recipes remain") {
            dictionary = dictionary.copy(concepts = dictionary.concepts.map { if (it.id == "green-tea-latte") it.copy(searchVisible = false) else it })
            search("matcha").totalElements shouldBe 0
            search("녹차라떼").content.map { it.brandSlug } shouldBe listOf("a")
            repository.names("matcha").isEmpty() shouldBe true
        }
        Then("user priority sorts suggestions within relevance tier only") {
            dictionary = dictionary.copy(concepts = dictionary.concepts.map { it.copy(searchPriority = if (it.id == "vanilla-latte") 999 else 0) })
            repository.names("라떼").first().drinkName shouldBe "바닐라빈카페라떼"
            repository.names("녹차라떼").first().drinkName shouldBe "녹차라떼"
        }
    }
    Given("verified serving volume public policy") {
        Then("raw estimates remain stored but all public concentrations and SQL sorting suppress them before pagination") {
            em.transaction.begin()
            val rows = listOf(
                cafeItem("estimate", "__verified unknown").copy(volumeMl = null, servingBasis = "100g", sugarG = BigDecimal("1")),
                cafeItem("twosome", "__verified cup").copy(volumeMl = null, sizeLabel = "R", sugarG = BigDecimal("1")),
                cafeItem("verified", "__verified measured").copy(volumeMl = BigDecimal("200"), sugarG = BigDecimal("20"), kcal = BigDecimal("200")),
            )
            rows.forEach { em.persist(CafeEffectiveDrinkJpaEntity.fromDomain(it.toDomain())) }; em.transaction.commit(); em.clear()
            listOf("asc", "desc").forEach { direction -> listOf("sugar", "caffeine", "kcal").forEach { sort ->
                val query = CafeDrinkQuery(q = "__verified", basis = "100ml", direction = direction, sort = sort, size = 1)
                repository.search(query, PageRequest.of(0, 1)).content.single().brandSlug shouldBe "verified"
                val next = repository.search(query.copy(page = 1), PageRequest.of(1, 1))
                next.totalElements shouldBe 3
                next.content.single().cupVolumeMl shouldBe null
                next.content.single().sugarPer100ml shouldBe null
                next.content.single().caffeinePer100ml shouldBe null
                next.content.single().kcalPer100ml shouldBe null
            } }
        }
        Then("positive caffeine excludes unknown and zero, includes positive decaf") {
            val rows = search("녹차라떼").content
            val result = repository.search(CafeDrinkQuery(q = "녹차라떼", caffeine = "positive"), PageRequest.of(0, 20))
            result.content.map { it.drinkKey } shouldBe rows.map { it.drinkKey }
        }
    }
    Given("guarded persistent dictionary editing") {
        val records = mockk<RankingAdminRecordRepository>()
        val savedRecords = mutableMapOf<String, RankingAdminRecord>()
        every { records.findById(any()) } answers { Optional.ofNullable(savedRecords[firstArg()]) }
        every { records.save(any()) } answers { firstArg<RankingAdminRecord>().also { savedRecords[it.id] = it } }
        val mapper = JsonMapper.builder().findAndAddModules().build()
        val storage = CafeSearchConceptAdapter(records, mapper)
        val admin = mockk<RankingAdminPort>()
        every { admin.atomic<CafeSearchDictionary>(any(), any()) } answers { secondArg<() -> CafeSearchDictionary>().invoke() }
        val drinks = mockk<CafeDrinkRepositoryPort>()
        val service = CafeSearchConceptService(storage, admin, drinks)
        Then("shipped seed can save, reload new adapter, reject stale revision and normalized duplicates") {
            val seed = storage.dictionary()
            val saved = service.replace(seed, 1)
            saved.revision shouldBe 1
            CafeSearchConceptAdapter(records, mapper).dictionary() shouldBe saved
            shouldThrow<AdminConflict> { service.replace(seed, 1) }
            val duplicate = saved.copy(concepts = saved.concepts + CafeSearchConcept("duplicate", "Other", listOf(" 녹차 라떼 ")))
            shouldThrow<IllegalArgumentException> { service.replace(duplicate, 1) }
            storage.dictionary() shouldBe saved
        }
        Then("old persisted JSON keeps seed visibility and priority defaults; new values persist") {
            val old = mapper.writeValueAsString(CafeSearchDictionary()).replace(Regex(",\"searchVisible\":true"), "").replace(Regex(",\"searchPriority\":0"), "")
            val restored = mapper.readValue(old, CafeSearchDictionary::class.java)
            restored.concepts.all { it.searchVisible && it.searchPriority == 0 } shouldBe true
            val current = storage.dictionary()
            val saved = service.replace(current.copy(concepts = current.concepts.map { it.copy(searchVisible = false, searchPriority = 9) }), 1)
            CafeSearchConceptAdapter(records, mapper).dictionary() shouldBe saved
        }
        Then("both read and write require gateway administrator identity") {
            val controller = CafeSearchConceptController(service)
            shouldThrow<UnauthorizedException> { controller.read(null, "ROLE_ADMIN") }
            shouldThrow<ForbiddenException> { controller.read("1", "ROLE_USER") }
            shouldThrow<ForbiddenException> { controller.replace(storage.dictionary(), "1", "ROLE_USER") }
        }
    }
})
