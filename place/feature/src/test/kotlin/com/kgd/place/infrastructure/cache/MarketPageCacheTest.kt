package com.kgd.place.infrastructure.cache

import com.kgd.place.application.market.port.MarketPageCachePort
import com.kgd.place.application.market.port.MarketQueryPort
import com.kgd.place.application.market.service.MarketPageLoader
import com.kgd.place.application.market.service.MarketPageService
import com.kgd.place.application.market.usecase.QueryMarketUseCase
import com.kgd.place.application.market.usecase.ReadMarketPageUseCase
import com.kgd.place.domain.market.model.Market
import com.kgd.place.domain.market.model.MarketType
import com.kgd.place.presentation.market.controller.MarketController
import io.kotest.assertions.throwables.shouldThrow
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.ints.shouldBeLessThan
import io.kotest.matchers.shouldBe
import io.kotest.matchers.shouldNotBe
import io.mockk.clearMocks
import io.mockk.every
import io.mockk.mockk
import io.mockk.verify
import org.springframework.context.annotation.AnnotationConfigApplicationContext
import org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get
import org.springframework.test.web.servlet.setup.MockMvcBuilders
import org.springframework.transaction.TransactionDefinition
import org.springframework.transaction.support.AbstractPlatformTransactionManager
import org.springframework.transaction.support.DefaultTransactionStatus
import org.springframework.transaction.support.TransactionTemplate
import tools.jackson.module.kotlin.jacksonMapperBuilder

/** 실제 [RegionCacheConfig] 를 올리고 레디스만 바이트를 들고 있는 대역으로 바꾼다. */
class MarketPageCacheTest : BehaviorSpec({
    val query = mockk<QueryMarketUseCase>()
    val markets = mockk<MarketQueryPort>()
    val writer = InMemoryCacheWriter()
    val ctx = AnnotationConfigApplicationContext().apply {
        beanFactory.registerSingleton("query", query)
        beanFactory.registerSingleton("markets", markets)
        beanFactory.registerSingleton("writer", writer)
        register(RegionCacheTest.TestBeans::class.java, RegionCacheConfig::class.java,
            MarketPageLoader::class.java, MarketPageService::class.java, MarketPageCacheAdapter::class.java)
        beanFactory.registerSingleton("transactionManager", MemoryTransactionManager())
        refresh()
    }
    val cache = ctx.getBean(MarketPageCachePort::class.java)
    val transaction = TransactionTemplate(MemoryTransactionManager())
    val mvc = MockMvcBuilders.standaloneSetup(
        MarketController(ctx.getBean(ReadMarketPageUseCase::class.java), query, jacksonMapperBuilder().build())).build()
    fun body(id: String, vararg params: Pair<String, String>): String = mvc.perform(
        get("/api/v1/place/markets/$id").apply { params.forEach { (k, v) -> param(k, v) } }).andReturn().response
        .also { it.status shouldBe 200; it.contentType shouldBe "application/json" }.getContentAsString(Charsets.UTF_8)
    fun result(name: String) = QueryMarketUseCase.MarketResult(Market("c-1", name, MarketType.MIXED, id = 1), emptyList(), emptyList())

    beforeEach {
        writer.store.clear(); writer.failing = false
        clearMocks(query, markets)
        every { markets.findMarketIds() } returns mapOf("c-1" to 1L)
        every { query.find("c-1", any(), any()) } returns result("광명시장")
    }

    given("공개 시장 화면") {
        then("처음 한 번만 저장소를 읽고, 다시 읽어도 본문이 같다") {
            val first = body("c-1")
            body("c-1") shouldBe first
            first.contains("광명시장") shouldBe true
            verify(exactly = 1) { query.find("c-1", false, "ko"); markets.findMarketIds() }
            writer.store.keys shouldBe setOf("placeMarketIds::all", "placeMarketPage::1:ko")
        }
        then("시장이 아닌 관광지는 번호표만 읽고 끝난다") {
            repeat(3) { body("not-market-$it") shouldBe """{"success":true,"data":null,"error":null}""" }
            verify(exactly = 1) { markets.findMarketIds() }
            verify(exactly = 0) { query.find(any(), any(), any()) }
            writer.store.keys shouldBe setOf("placeMarketIds::all")
        }
        then("언어마다 따로 담고, 구역 밖 가게까지 묻는 요청은 담지 않는다") {
            every { query.find("c-1", false, "en") } returns result("English")
            body("c-1") shouldNotBe body("c-1", "lang" to "en")
            repeat(2) { body("c-1", "includeOutside" to "true") }
            verify(exactly = 2) { query.find("c-1", true, "ko") }
            writer.store.keys shouldBe setOf("placeMarketIds::all", "placeMarketPage::1:ko", "placeMarketPage::1:en")
        }
        then("레디스가 응답하지 않으면 저장소에서 읽고, 지우기도 예외를 내지 않는다") {
            writer.failing = true
            repeat(2) { body("c-1").contains("광명시장") shouldBe true }
            cache.evictPage(1); cache.evictIds()
            verify(exactly = 2) { query.find("c-1", false, "ko") }
        }
    }

    given("시장을 바꾸는 저장") {
        then("커밋된 뒤에 두 언어를 모두 지워 새 값이 나간다") {
            body("c-1"); body("c-1", "lang" to "en")
            transaction.execute {
                cache.evictPage(1)
                writer.store.containsKey("placeMarketPage::1:ko") shouldBe true
            }
            every { query.find("c-1", any(), any()) } returns result("새 이름")
            body("c-1").contains("새 이름") shouldBe true
            body("c-1", "lang" to "en").contains("새 이름") shouldBe true
        }
        then("되돌린 저장은 지우지 않는다") {
            body("c-1")
            shouldThrow<IllegalStateException> { transaction.execute { cache.evictPage(1); error("rollback") } }
            writer.store.containsKey("placeMarketPage::1:ko") shouldBe true
        }
        then("새 시장이 생기면 번호표를 다시 읽는다") {
            body("c-2").contains("\"data\":null") shouldBe true
            every { markets.findMarketIds() } returns mapOf("c-1" to 1L, "c-2" to 2L)
            every { query.find("c-2", false, "ko") } returns result("둘째 시장")
            cache.evictIds()
            body("c-2").contains("둘째 시장") shouldBe true
        }
    }

    given("담아 두는 모양") {
        then("압축해서 담고, 다른 코드가 만든 본문은 없는 값으로 읽는다") {
            val page = "가게 ".repeat(5_000).toByteArray()
            val stored = MarketPageSerializer(1).serialize(page)
            stored.size shouldBeLessThan page.size / 10
            MarketPageSerializer(1).deserialize(stored) shouldBe page
            MarketPageSerializer(2).deserialize(stored) shouldBe null
        }
        then("배포로 시장 코드가 바뀌면 옛 본문 대신 새로 만든다") {
            writer.store["placeMarketPage::1:ko"] = MarketPageSerializer(MarketPageSerializer.codeVersion + 1).serialize("옛 본문".toByteArray())
            body("c-1").contains("광명시장") shouldBe true
        }
    }
}) {
    private class MemoryTransactionManager : AbstractPlatformTransactionManager() {
        override fun doGetTransaction(): Any = Any()
        override fun doBegin(transaction: Any, definition: TransactionDefinition) = Unit
        override fun doCommit(status: DefaultTransactionStatus) = Unit
        override fun doRollback(status: DefaultTransactionStatus) = Unit
    }
}
