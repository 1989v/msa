package com.kgd.search.presentation.search.dto

import com.kgd.search.application.attraction.usecase.SearchAttractionUseCase
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe

class AttractionLeanCourseTest : BehaviorSpec({
    given("a course and a landmark with source introduction data") {
        val course = SearchAttractionUseCase.AttractionSearchResult(
            id = "1", contentId = "1", lang = "ko", title = "Course", category = "course",
            latitude = 37.0, longitude = 127.0, introRaw = "{\"schedule\":\"1박2일\"}", infoRaw = "[]",
        )
        val landmark = course.copy(id = "2", category = "history")
        val result = SearchAttractionUseCase.Result(
            searchId = "sample", attractions = listOf(course, landmark), totalElements = 2,
            totalPages = 1, currentPage = 0,
        )
        `when`("the map projection is selected") {
            val projected = AttractionSearchResponse.of(result, lean = true).result.attractions
            then("only the course retains its published schedule and the source remains intact") {
                projected[0].introRaw shouldBe course.introRaw
                projected[1].introRaw shouldBe null
                projected[0].infoRaw shouldBe null
                result.attractions[1].introRaw shouldBe course.introRaw
            }
        }
    }
})
