package com.kgd.place.presentation.market.controller

import com.kgd.common.exception.BusinessException
import com.kgd.common.exception.ErrorCode
import com.kgd.common.response.ApiResponse
import com.kgd.place.application.market.usecase.QueryMarketUseCase
import com.kgd.place.application.market.usecase.ReadMarketPageUseCase
import com.kgd.place.presentation.market.dto.MarketResponse
import org.springframework.http.CacheControl
import org.springframework.http.MediaType
import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.PathVariable
import org.springframework.web.bind.annotation.RequestParam
import org.springframework.web.bind.annotation.RestController
import tools.jackson.databind.json.JsonMapper
import java.time.Duration

@RestController
class MarketController(
    private val pages: ReadMarketPageUseCase,
    private val query: QueryMarketUseCase,
    private val json: JsonMapper,
) {
    @GetMapping("/api/v1/place/markets/{contentId}")
    fun find(
        @PathVariable contentId: String,
        @RequestParam(defaultValue = "ko") lang: String,
        @RequestParam(defaultValue = "false") includeOutside: Boolean,
    ): ResponseEntity<ByteArray> {
        if (lang != "ko" && lang != "en") throw BusinessException(ErrorCode.INVALID_INPUT, "lang must be ko or en")
        // The content ID is shared across languages; restaurant rows prefer the requested language.
        val body = if (includeOutside) query.find(contentId, true, lang)?.let(::render)
            else pages.page(contentId, lang, ::render)
        return ResponseEntity.ok()
            .cacheControl(CacheControl.maxAge(Duration.ofSeconds(60)).cachePublic()
                .sMaxAge(Duration.ofMinutes(10)).staleWhileRevalidate(Duration.ofMinutes(5)))
            .contentType(MediaType.APPLICATION_JSON)
            .body(body ?: json.writeValueAsBytes(ApiResponse.success<MarketResponse?>(null)))
    }

    private fun render(result: QueryMarketUseCase.MarketResult): ByteArray =
        json.writeValueAsBytes(ApiResponse.success(MarketResponse.from(result)))
}
