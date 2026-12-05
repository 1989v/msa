package com.kgd.ranking.presentation.controller

import com.kgd.common.response.ApiResponse
import com.kgd.common.web.CrawlerUserAgents
import com.kgd.ranking.application.cafe.service.*
import jakarta.servlet.http.HttpServletRequest
import org.springframework.http.HttpStatus
import org.springframework.web.bind.annotation.*
import org.springframework.web.server.ResponseStatusException

data class CafeShortcutUse(@field:jakarta.validation.constraints.Size(max = 32) val term: String, val action: CafeShortcutAction)

@RestController
@RequestMapping("/api/v1/ranking/cafe")
class CafeShortcutController(private val shortcuts: CafeShortcutService) {
    // Defense even for direct/internal calls or a failed-open gateway limiter: constant memory, no IDs.
    private val admission = java.util.concurrent.atomic.AtomicLong(0)
    internal fun admit(nowMillis: Long = System.currentTimeMillis()): Boolean {
        val second = nowMillis / 1000
        while (true) {
            val current = admission.get()
            val count = if (current / 100 == second) current % 100 else 0
            if (count >= 20) return false
            if (admission.compareAndSet(current, second * 100 + count + 1)) return true
        }
    }
    @GetMapping("/shortcuts")
    fun ranking() = ApiResponse.success(shortcuts.ranking())
    @PostMapping("/shortcut-use")
    fun record(@jakarta.validation.Valid @RequestBody request: CafeShortcutUse, servlet: HttpServletRequest): ApiResponse<Boolean> {
        if (CrawlerUserAgents.isCrawler(servlet.getHeader("User-Agent")) || servlet.getHeader("Sec-Fetch-Site") == "cross-site") return ApiResponse.success(false)
        if (!admit()) throw ResponseStatusException(HttpStatus.TOO_MANY_REQUESTS, "Shortcut counter busy")
        return try { ApiResponse.success(shortcuts.record(request.term, request.action)) }
        catch (_: IllegalArgumentException) { throw ResponseStatusException(HttpStatus.BAD_REQUEST, "Unsupported shortcut") }
    }
}
