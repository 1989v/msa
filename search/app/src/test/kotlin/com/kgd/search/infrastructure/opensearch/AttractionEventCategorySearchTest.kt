package com.kgd.search.infrastructure.opensearch

import com.kgd.search.application.attraction.config.AttractionHybridProperties
import com.kgd.search.application.attraction.service.SearchAttractionService
import com.kgd.search.application.attraction.usecase.CategoryLexiconUseCase
import com.kgd.search.application.attraction.usecase.SearchAttractionUseCase
import com.kgd.search.application.queryvector.config.QueryVectorProperties
import com.kgd.search.domain.attraction.model.EventCategory
import com.kgd.search.domain.query.model.QueryIntent
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.micrometer.core.instrument.simple.SimpleMeterRegistry
import io.mockk.mockk
import org.opensearch.client.opensearch.core.SearchRequest
import tools.jackson.databind.JsonNode
import tools.jackson.databind.ObjectMapper
import java.time.Clock
import java.time.Instant
import java.time.ZoneOffset

/** Runs the real application service and adapter, then inspects their emitted OpenSearch requests.
 * As in the event-range tests, fixtures evaluate the serialized term predicates, not a second
 * implementation of category selection. OpenSearch transport is mocked; no live index is needed. */
class AttractionEventCategorySearchTest : BehaviorSpec({
    val json = ObjectMapper()
    // Independent expected field names, rather than deriving expectations from enum depth.
    val categories = listOf(
        Triple(EventCategory.FESTIVAL, "lclsSystm2", "EV01"),
        Triple(EventCategory.PERFORMANCE, "lclsSystm2", "EV02"),
        Triple(EventCategory.EXHIBITION, "lclsSystm3", "EV030100"),
        Triple(EventCategory.FAIR, "lclsSystm3", "EV030200"),
        Triple(EventCategory.SPORTS, "lclsSystm3", "EV030300"),
        Triple(EventCategory.OTHER, "lclsSystm3", "EV030400"),
    )

    fun sourceTerms(node: JsonNode): List<Pair<String, String>> = buildList {
        fun walk(n: JsonNode) {
            if (n.isObject) n.properties().forEach { (key, value) ->
                if (key == "term") value.properties().forEach { (field, term) ->
                    if (field.startsWith("lclsSystm")) add(field to term["value"].asString())
                }
                walk(value)
            }
            if (n.isArray) n.forEach(::walk)
        }
        walk(node)
    }

    categories.forEach { (category, field, code) ->
        listOf("relevance", "distance", "eventStart", "clicked", "saved").forEach { sort ->
            given("${category.code} with sort=$sort") {
                then("applies exact source predicates to the list, total-hit count and facet count, regardless of title") {
                    val (adapter, requests) = AttractionSearchRequestSnapshots.adapter()
                    val service = SearchAttractionService(
                        adapter, mockk(relaxed = true),
                        object : CategoryLexiconUseCase {
                            override fun lexicon(lang: String?) = QueryIntent.Lexicon.EMPTY
                        },
                        AttractionHybridProperties(enabled = false), QueryVectorProperties(), SimpleMeterRegistry(),
                        Clock.fixed(Instant.parse("2026-12-09T00:00:00Z"), ZoneOffset.UTC),
                    )
                    service.execute(SearchAttractionUseCase.Query(
                        lang = "ko", category = "festival", eventStatus = "ONGOING", eventCategory = category,
                        sidoCode = "11", sort = sort, page = 1, size = 20, attributeFacets = true,
                        lat = if (sort == "distance") 37.5 else null, lng = if (sort == "distance") 127.0 else null,
                    ))
                    requests.main.size shouldBe 1
                    requests.count.size shouldBe 1
                    val main = json.readTree(requests.main.single().toJsonString())
                    main["from"].asInt() shouldBe 20
                    main["size"].asInt() shouldBe 20
                    val fixtures = listOf(
                        mapOf("title" to "페인터즈", field to code), // Contains none of the category labels.
                        mapOf("title" to "축제 공연 전시회 박람회 스포츠경기 기타행사 소개", field to "EV999999"),
                        mapOf("title" to "축제 공연 전시회 박람회 스포츠경기 기타행사 소개"), // Missing source classification.
                    )
                    (requests.main + requests.count).forEach { request: SearchRequest ->
                        val root = json.readTree(request.toJsonString())
                        val predicates = sourceTerms(root["query"])
                        predicates shouldBe listOf(field to code)
                        val admitted = fixtures.filter { document -> predicates.all { (key, value) -> document[key] == value } }
                        admitted.map { it["title"] } shouldBe listOf("페인터즈")
                        request.toJsonString().contains("multi_match") shouldBe false
                        request.toJsonString().contains("match_all") shouldBe true
                        request.toJsonString().contains("eventEndEffective") shouldBe true
                        request.toJsonString().contains("ldongRegnCd") shouldBe true
                    }
                }
            }
        }
    }
})
