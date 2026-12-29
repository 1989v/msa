package com.kgd.search.presentation.search.controller

import com.kgd.search.application.attraction.usecase.NearbyAttractionsUseCase
import com.kgd.search.application.attraction.usecase.SearchAttractionUseCase
import com.kgd.search.application.attraction.usecase.SuggestAttractionUseCase
import com.kgd.search.domain.query.model.QueryIntent
import com.kgd.search.domain.attraction.model.EventCategory
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.clearMocks
import io.mockk.every
import io.mockk.mockk
import io.mockk.slot
import io.mockk.verify
import org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get
import org.springframework.test.web.servlet.setup.MockMvcBuilders
import tools.jackson.databind.ObjectMapper

/** 속성 패싯 파라미터가 유스케이스 질의로 그대로 묶이고, 건수가 응답의 `attributeFacets` 로 나가는지 본다. */
class AttractionSearchControllerTest : BehaviorSpec({
    val search = mockk<SearchAttractionUseCase>()
    val suggest = mockk<SuggestAttractionUseCase>()
    val nearby = mockk<NearbyAttractionsUseCase>()
    val mvc = MockMvcBuilders.standaloneSetup(AttractionSearchController(search, suggest, nearby, mockk(relaxed = true)))
        .setControllerAdvice(com.kgd.common.exception.GlobalExceptionHandler())
        .build()
    val json = ObjectMapper()

    fun result(facets: SearchAttractionUseCase.AttributeFacets? = null) = SearchAttractionUseCase.Result(
        searchId = "s", attractions = emptyList(), totalElements = 0, totalPages = 0, currentPage = 0,
        attributeFacets = facets,
    )

    beforeTest { clearMocks(search) }

    given("opt-in map projection") {
        val attraction = SearchAttractionUseCase.AttractionSearchResult(
            id = "1", contentId = "1", lang = "ko", title = "test", latitude = 37.0, longitude = 127.0,
            links = "links", imagesRaw = "images", introRaw = "intro", infoRaw = "info",
            source = "TOURAPI", copyrightDivCd = "1", imageUrl = "photo", overview = "summary",
        )
        then("only opt-in clears raw data while keeping attribution and legacy response") {
            every { search.execute(any()) } returns result().copy(attractions = listOf(attraction))
            val lean = json.readTree(mvc.perform(get("/api/search/attractions").param("view", "map")).andReturn().response.contentAsString)["data"]["attractions"][0]
            listOf("links", "imagesRaw", "introRaw", "infoRaw").forEach { lean[it].isNull shouldBe true }
            lean["source"].asString() shouldBe "TOURAPI"
            lean["copyrightDivCd"].asString() shouldBe "1"
            lean["imageUrl"].asString() shouldBe "photo"
            val full = json.readTree(mvc.perform(get("/api/search/attractions")).andReturn().response.contentAsString)["data"]["attractions"][0]
            full["links"].asString() shouldBe "links"
            full["imagesRaw"].asString() shouldBe "images"
        }
    }

    given("explicit eventCategory") {
        EventCategory.entries.forEach { category ->
            then("accepts ${category.code} as a typed exact source category") {
                val query = slot<SearchAttractionUseCase.Query>()
                every { search.execute(capture(query)) } returns result()
                val response = mvc.perform(get("/api/search/attractions")
                    .param("eventCategory", category.code).param("eventStatus", "ONGOING")
                    .param("category", "festival").param("sort", "clicked")).andReturn().response
                response.status shouldBe 200
                query.captured.eventCategory shouldBe category
                query.captured.keyword shouldBe null
            }
        }
        listOf("EV03", "EV02,EV01", "공연", "lclsSystm2", "", "EV030500").forEach { code ->
            then("rejects unsupported code '$code' without falling back to text or unfiltered results") {
                val response = mvc.perform(get("/api/search/attractions").param("eventCategory", code)).andReturn().response
                response.status shouldBe 400
                verify(exactly = 0) { search.execute(any()) }
            }
        }
    }

    given("상세 · 주변 탐색 (ADR-0105)") {
        val doc = SearchAttractionUseCase.AttractionSearchResult(
            id = "6", contentId = "126081", lang = "ko", title = "해운대해수욕장", latitude = 35.16, longitude = 129.16,
        )
        `when`("상세를 찾으면") {
            then("엣지가 1시간 쥐는 공개 캐시 헤더가 붙는다") {
                every { search.findById("6") } returns doc
                val res = mvc.perform(get("/api/search/attractions/6")).andReturn().response
                res.status shouldBe 200
                res.getHeader("Cache-Control") shouldBe "max-age=60, public, s-maxage=3600, stale-while-revalidate=600"
            }
        }
        `when`("주변을 찾으면") {
            then("네 묶음을 같은 캐시 헤더로 낸다 — 줄마다 지도·목록에 쓰는 필드만") {
                val heavy = doc.copy(imagesRaw = "[{\"originimgurl\":\"x\"}]", links = "[]", introRaw = "{}", overview = "소개")
                every { nearby.nearby("6") } returns NearbyAttractionsUseCase.Nearby(listOf(NearbyAttractionsUseCase.NearbyPlace.of(heavy)), emptyList(), emptyList(), emptyList())
                val res = mvc.perform(get("/api/search/attractions/6/nearby")).andReturn().response
                res.status shouldBe 200
                res.getHeader("Cache-Control") shouldBe "max-age=60, public, s-maxage=3600, stale-while-revalidate=600"
                val body = json.readTree(res.contentAsString)
                body["data"]["sights"][0]["id"].asText() shouldBe "6"
                val row = body["data"]["sights"][0]
                row["title"].asText() shouldBe "해운대해수욕장"
                listOf("imagesRaw", "links", "introRaw", "overview").forEach { row.has(it) shouldBe false }
            }
        }
        `when`("없는 관광지면") {
            then("404 이고 캐시 헤더를 붙이지 않는다 — 엣지가 「없음」을 쥐지 않게") {
                every { search.findById("404") } returns null
                every { nearby.nearby("404") } returns null
                for (path in listOf("/api/search/attractions/404", "/api/search/attractions/404/nearby")) {
                    val res = mvc.perform(get(path)).andReturn().response
                    res.status shouldBe 404
                    res.getHeader("Cache-Control") shouldBe null
                }
            }
        }
    }

    given("속성 패싯 파라미터") {
        `when`("전부 주면") {
            then("같은 이름의 질의 필드로 묶인다") {
                val captured = slot<SearchAttractionUseCase.Query>()
                every { search.execute(capture(captured)) } returns result()

                val status = mvc.perform(
                    get("/api/search/attractions")
                        .param("keyword", "한옥")
                        .param("openToday", "true")
                        .param("parking", "YES")
                        .param("creditCard", "YES")
                        .param("strollerRental", "YES")
                        .param("pet", "ALLOWED,PARTIAL")
                        .param("admission", "FREE")
                        .param("facets", "true"),
                ).andReturn().response.status

                status shouldBe 200
                with(captured.captured) {
                    openToday shouldBe true
                    parking shouldBe "YES"
                    creditCard shouldBe "YES"
                    strollerRental shouldBe "YES"
                    pet shouldBe "ALLOWED,PARTIAL"
                    admission shouldBe "FREE"
                    attributeFacets shouldBe true
                }
            }
        }
        `when`("하나도 주지 않으면") {
            then("고르지 않은 상태로 간다") {
                val captured = slot<SearchAttractionUseCase.Query>()
                every { search.execute(capture(captured)) } returns result()

                mvc.perform(get("/api/search/attractions").param("keyword", "한옥")).andReturn()

                captured.captured shouldBe SearchAttractionUseCase.Query(keyword = "한옥")
            }
        }
    }

    given("원래 검색어 검색 exact") {
        `when`("exact=true 를 주면") {
            then("질의의 exact 로 묶인다") {
                val captured = slot<SearchAttractionUseCase.Query>()
                every { search.execute(capture(captured)) } returns result()

                val status = mvc.perform(
                    get("/api/search/attractions").param("keyword", "경복굼").param("exact", "true"),
                ).andReturn().response.status

                status shouldBe 200
                captured.captured.exact shouldBe true
            }
        }
        `when`("exact 를 주지 않으면") {
            then("false 로 간다 — 교정을 받는 기본 검색") {
                val captured = slot<SearchAttractionUseCase.Query>()
                every { search.execute(capture(captured)) } returns result()

                mvc.perform(get("/api/search/attractions").param("keyword", "경복굼")).andReturn()

                captured.captured.exact shouldBe false
            }
        }
        `when`("불리언이 아닌 값을 주면") {
            then("400 이고 유스케이스를 부르지 않는다") {
                val status = mvc.perform(
                    get("/api/search/attractions").param("keyword", "경복굼").param("exact", "maybe"),
                ).andReturn().response.status

                status shouldBe 400
                verify(exactly = 0) { search.execute(any()) }
            }
        }
    }

    given("건수가 있는 결과") {
        `when`("응답을 받으면") {
            then("attributeFacets 아래 속성 → 값 → 건수로 나간다") {
                every { search.execute(any()) } returns result(
                    SearchAttractionUseCase.AttributeFacets(
                        openToday = 18534,
                        parking = mapOf("YES" to 31605L),
                        creditCard = mapOf("YES" to 15864L),
                        strollerRental = mapOf("YES" to 12L),
                        pet = mapOf("ALLOWED" to 9070L, "PARTIAL" to 503L),
                        admission = mapOf("FREE" to 1127L),
                    ),
                )

                val body = mvc.perform(get("/api/search/attractions")).andReturn()
                    .response.getContentAsString(Charsets.UTF_8)

                val facets = json.readTree(body)["data"]["attributeFacets"]
                facets["openToday"].asLong() shouldBe 18534
                facets["parking"]["YES"].asLong() shouldBe 31605
                facets["pet"]["PARTIAL"].asLong() shouldBe 503
                facets["admission"]["FREE"].asLong() shouldBe 1127
            }
        }
    }
    given("행사 파라미터") {
        `when`("eventStatus·sort=eventStart 를 주면") {
            then("값 그대로 질의로 묶인다 — 판정·무시는 서비스가 한다") {
                val captured = slot<SearchAttractionUseCase.Query>()
                every { search.execute(capture(captured)) } returns result()

                mvc.perform(
                    get("/api/search/attractions").param("category", "festival")
                        .param("eventStatus", "WEEKEND").param("sort", "eventStart"),
                ).andReturn()

                captured.captured.eventStatus shouldBe "WEEKEND"
                captured.captured.sort shouldBe "eventStart"
            }
        }
        `when`("결과에 행사 기간·코스 구성이 있으면") {
            then("eventStart·eventEnd 는 yyyy-MM-dd, courseStops 는 순서 목록으로 나간다") {
                val base = SearchAttractionUseCase.AttractionSearchResult(
                    id = "1", contentId = "c", lang = "ko", title = "t", latitude = 0.0, longitude = 0.0,
                )
                every { search.execute(any()) } returns result().copy(
                    attractions = listOf(
                        base.copy(eventStart = java.time.LocalDate.of(2026, 10, 1), eventEnd = java.time.LocalDate.of(2026, 10, 12)),
                        base.copy(id = "2", courseStops = listOf(
                            SearchAttractionUseCase.CourseStop(0, "9", "경복궁", 7L),
                            SearchAttractionUseCase.CourseStop(1, "10", "다음 장소", 8L, 37.58, 126.98),
                        )),
                    ),
                )

                val body = mvc.perform(get("/api/search/attractions")).andReturn().response.getContentAsString(Charsets.UTF_8)

                val items = json.readTree(body)["data"]["attractions"]
                items[0]["eventStart"].asString() shouldBe "2026-10-01"
                items[0]["eventEnd"].asString() shouldBe "2026-10-12"
                items[1]["courseStops"][0]["name"].asString() shouldBe "경복궁"
                items[1]["courseStops"][0]["attractionId"].asLong() shouldBe 7
                items[1]["courseStops"][0].has("latitude") shouldBe false
                items[1]["courseStops"][0].has("longitude") shouldBe false
                items[1]["courseStops"][1]["latitude"].asDouble() shouldBe 37.58
                items[1]["courseStops"][1]["longitude"].asDouble() shouldBe 126.98
            }
        }
    }

    given("조건어 해석·해제") {
        `when`("keepConditionWords·skipCondition 을 주면") {
            then("질의로 묶이고 skipCondition 은 파라미터 이름으로 축을 고른다(여럿·쉼표·모르는 이름은 버림)") {
                val captured = slot<SearchAttractionUseCase.Query>()
                every { search.execute(capture(captured)) } returns result()

                val status = mvc.perform(
                    get("/api/search/attractions").param("keyword", "주차 되는 반려견 동반 해수욕장")
                        .param("keepConditionWords", "true")
                        .param("skipCondition", "parking")
                        .param("skipCondition", "pet,foo"),
                ).andReturn().response.status

                status shouldBe 200
                captured.captured.keepConditionWords shouldBe true
                captured.captured.skipConditions shouldBe setOf(QueryIntent.ConditionKind.PARKING, QueryIntent.ConditionKind.PET)
            }
        }
        `when`("주지 않으면") {
            then("해석하는 기본 검색이다") {
                val captured = slot<SearchAttractionUseCase.Query>()
                every { search.execute(capture(captured)) } returns result()

                mvc.perform(get("/api/search/attractions").param("keyword", "한옥")).andReturn()

                captured.captured.keepConditionWords shouldBe false
                captured.captured.skipConditions shouldBe emptySet()
            }
        }
        `when`("해석한 조건과 0건 사유가 있는 결과면") {
            then("interpretedConditions 는 param·value·phrase 로, zeroReason 은 이름으로 나가고 도메인 조건은 나가지 않는다") {
                every { search.execute(any()) } returns result().copy(
                    interpreted = listOf(
                        QueryIntent.Condition(QueryIntent.ConditionKind.PARKING, "주차 되는"),
                        QueryIntent.Condition(QueryIntent.ConditionKind.PET, "반려견 동반"),
                    ),
                    zeroReason = SearchAttractionUseCase.ZeroReason.NO_EVIDENCE,
                )

                val body = mvc.perform(get("/api/search/attractions").param("keyword", "x")).andReturn()
                    .response.getContentAsString(Charsets.UTF_8)

                val data = json.readTree(body)["data"]
                data["interpretedConditions"].size() shouldBe 2
                data["interpretedConditions"][0]["param"].asText() shouldBe "parking"
                data["interpretedConditions"][0]["value"].asText() shouldBe "YES"
                data["interpretedConditions"][0]["phrase"].asText() shouldBe "주차 되는"
                data["interpretedConditions"][1]["param"].asText() shouldBe "pet"
                data["interpretedConditions"][1]["value"].asText() shouldBe "ALLOWED,PARTIAL"
                data["zeroReason"].asText() shouldBe "NO_EVIDENCE"
                data.has("interpreted") shouldBe false
                data["searchId"].asText() shouldBe "s"
            }
        }
        `when`("해석이 없고 결과가 있으면") {
            then("interpretedConditions 는 빈 배열, zeroReason 은 null") {
                every { search.execute(any()) } returns result()

                val data = json.readTree(
                    mvc.perform(get("/api/search/attractions")).andReturn().response.getContentAsString(Charsets.UTF_8),
                )["data"]

                data["interpretedConditions"].size() shouldBe 0
                (data["zeroReason"] == null || data["zeroReason"].isNull) shouldBe true
            }
        }
    }
})
