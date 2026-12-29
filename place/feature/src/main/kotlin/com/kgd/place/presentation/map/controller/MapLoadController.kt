package com.kgd.place.presentation.map.controller

import io.micrometer.core.instrument.MeterRegistry
import com.kgd.common.response.ApiResponse
import com.kgd.common.web.CrawlerUserAgents
import com.kgd.place.application.map.usecase.AcquireMapLoadUseCase
import org.springframework.http.CacheControl
import org.springframework.http.HttpHeaders
import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.PostMapping
import org.springframework.web.bind.annotation.RequestBody
import org.springframework.web.bind.annotation.RequestHeader
import org.springframework.web.bind.annotation.RestController

/**
 * 화면이 지도를 띄우기 직전에 묻는다 — `POST /api/v1/place/maps/loads`.
 *
 * 응답은 띄울 지도다.
 * - 유료 제공자 이름 — 이번 달 사용량에 더했다
 * - OPEN — 사람으로 확인되지 않았거나 모두 상한에 닿아 무료 지도를 띄운다
 * - NONE — 크롤러라 띄우지 않는다
 *
 * 응답을 못 받은 화면은 무료 지도를 띄운다. 비로그인 공개 쓰기라 게이트웨이가 방문자 IP 로 횟수를 제한한다.
 */
@RestController
class MapLoadController(
    private val acquireMapLoad: AcquireMapLoadUseCase,
    private val meters: MeterRegistry? = null,
) {

    @PostMapping("/api/v1/place/maps/loads")
    fun acquire(
        @RequestHeader(value = HttpHeaders.USER_AGENT, required = false) userAgent: String?,
        @RequestBody(required = false) request: MapLoadRequest?,
    ): ResponseEntity<ApiResponse<MapLoadResponse>> {
        val map = when {
            CrawlerUserAgents.isCrawler(userAgent) -> {
                meters?.counter("place.map.gate", "reason", "crawler")?.increment()
                NO_MAP
            }
            else -> acquireMapLoad.execute(request?.visitorToken)?.name ?: FREE_MAP
        }
        return ResponseEntity.ok().cacheControl(CacheControl.noStore()).body(ApiResponse.success(MapLoadResponse(map)))
    }

    private companion object {
        const val FREE_MAP = "OPEN"
        const val NO_MAP = "NONE"
    }
}

/** @property visitorToken 화면이 Cloudflare Turnstile 에서 받은 1회용 값 */
data class MapLoadRequest(val visitorToken: String? = null)

data class MapLoadResponse(val map: String)
