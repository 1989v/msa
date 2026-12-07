package com.kgd.ranking.presentation.controller

import com.kgd.common.response.ApiResponse
import com.kgd.ranking.application.cafe.dto.CafeCollectionBrand
import com.kgd.ranking.application.cafe.usecase.GetCafeCollectionUseCase
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.RequestMapping
import org.springframework.web.bind.annotation.RestController

@RestController
@RequestMapping("/api/v1/ranking/cafe")
class CafeCollectionController(private val collection: GetCafeCollectionUseCase) {
    @GetMapping("/collection")
    fun latest(): ApiResponse<List<CafeCollectionBrand>> = ApiResponse.success(collection.latest())
}
