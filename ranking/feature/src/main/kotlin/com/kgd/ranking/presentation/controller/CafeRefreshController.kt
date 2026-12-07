package com.kgd.ranking.presentation.controller

import com.kgd.common.response.ApiResponse
import com.kgd.ranking.application.cafe.dto.CafeRefreshRequest
import com.kgd.ranking.application.cafe.usecase.RefreshOfficialCafeUseCase
import org.springframework.web.bind.annotation.*
import org.springframework.http.HttpStatus
import org.springframework.web.server.ResponseStatusException

/** Internal collector route only; public ingress never exposes /internal. */
@RestController
@RequestMapping("/internal/ranking/cafe/refresh")
class CafeRefreshController(private val refresh: RefreshOfficialCafeUseCase) {
    @PostMapping fun refresh(@RequestBody request: CafeRefreshRequest) = try { ApiResponse.success(refresh.refresh(request)) }
        catch (_: IllegalArgumentException) { throw ResponseStatusException(HttpStatus.BAD_REQUEST, "Invalid official cafe observation") }
    @GetMapping("/{runId}/{brand}") fun run(@PathVariable runId: String, @PathVariable brand: String) = ApiResponse.success(refresh.run(runId, brand) ?: throw ResponseStatusException(HttpStatus.NOT_FOUND))
    @GetMapping fun latest() = ApiResponse.success(refresh.latest())
}
