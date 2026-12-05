package com.kgd.ranking.presentation.controller

import com.kgd.common.exception.ForbiddenException
import com.kgd.common.exception.UnauthorizedException
import com.kgd.common.response.ApiResponse
import com.kgd.ranking.application.admin.dto.AdminConflict
import com.kgd.ranking.application.cafe.dto.CafeDrinkQuery
import com.kgd.ranking.application.cafe.service.CafeSearchConceptService
import com.kgd.ranking.domain.cafe.model.CafeSearchDictionary
import org.springframework.http.HttpStatus
import org.springframework.web.bind.annotation.*
import org.springframework.web.server.ResponseStatusException

/** Same trusted gateway-admin route and header contract as RankingAdminController. */
@RestController
@RequestMapping("/api/v1/admin/ranking/cafe/search-concepts")
class CafeSearchConceptController(private val concepts: CafeSearchConceptService) {
    private fun identity(user: String?, roles: String?): Long {
        val id = user?.trim()?.toLongOrNull()?.takeIf { it > 0 } ?: throw UnauthorizedException()
        if (roles?.split(',')?.none { it.trim() == "ROLE_ADMIN" } != false) throw ForbiddenException()
        return id
    }
    private fun <T> result(block: () -> T): ApiResponse<T> = try { ApiResponse.success(block()) }
    catch (e: AdminConflict) { throw ResponseStatusException(HttpStatus.CONFLICT, e.message) }
    catch (e: IllegalArgumentException) { throw ResponseStatusException(HttpStatus.BAD_REQUEST, e.message ?: "Invalid concept request") }

    @GetMapping
    fun read(@RequestHeader("X-User-Id", required = false) user: String?, @RequestHeader("X-User-Roles", required = false) roles: String?) = result {
        identity(user, roles); concepts.dictionary()
    }
    @PutMapping
    fun replace(@RequestBody request: CafeSearchDictionary, @RequestHeader("X-User-Id", required = false) user: String?, @RequestHeader("X-User-Roles", required = false) roles: String?) = result {
        concepts.replace(request, identity(user, roles))
    }
    @GetMapping("/menus")
    fun menus(@RequestParam(defaultValue = "") q: String, @RequestParam(defaultValue = "false") unassigned: Boolean,
        @RequestParam(defaultValue = "0") page: Int, @RequestParam(defaultValue = "50") size: Int,
        @RequestHeader("X-User-Id", required = false) user: String?, @RequestHeader("X-User-Roles", required = false) roles: String?) = result {
        identity(user, roles); concepts.menus(q, unassigned, page, size)
    }
    @PostMapping("/preview")
    fun preview(@RequestBody request: CafeDrinkQuery, @RequestHeader("X-User-Id", required = false) user: String?, @RequestHeader("X-User-Roles", required = false) roles: String?) = result {
        identity(user, roles); concepts.preview(request)
    }
}
