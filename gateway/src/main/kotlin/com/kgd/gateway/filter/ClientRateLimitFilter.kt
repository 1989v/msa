package com.kgd.gateway.filter

import org.springframework.beans.factory.annotation.Qualifier
import org.springframework.cloud.gateway.filter.GatewayFilterChain
import org.springframework.cloud.gateway.filter.GlobalFilter
import org.springframework.cloud.gateway.filter.ratelimit.RedisRateLimiter
import org.springframework.core.Ordered
import org.springframework.http.HttpStatus
import org.springframework.stereotype.Component
import org.springframework.web.server.ServerWebExchange
import reactor.core.publisher.Mono
import java.time.Duration

/**
 * 한 주소가 API 를 쉬지 않고 부르는 것을 막는다. 넘으면 429 다 (ADR-0121).
 *
 * Cloudflare 의 요청 제한 규칙을 쓰지 않는 이유: 요청 수로 요금을 매기는 상품 목록에 들어 있다.
 * `CF-Connecting-IP` 를 믿을 수 없는 요청은 세지 않는다. 없으면 모두가 한 통을 나눠 쓰게 되고, Cloudflare 를 거치지 않는
 * 호스트에서는 보낸 쪽이 꾸며 남의 한도를 깎을 수 있다. Redis 가 답하지 않으면 통과시킨다. 전송량 합계는 노드가 따로 묶는다.
 */
@Component
class ClientRateLimitFilter(
    @Qualifier("clientRateLimiter") private val limiter: RedisRateLimiter,
) : GlobalFilter, Ordered {

    /** 방문자 쿠키 · 실험 배정보다 먼저 돌아, 거절할 요청에 일을 더 하지 않는다. */
    override fun getOrder(): Int = -30

    override fun filter(exchange: ServerWebExchange, chain: GatewayFilterChain): Mono<Void> {
        val client = clientAddress(exchange) ?: return chain.filter(exchange)
        return limiter.isAllowed(BUCKET, client)
            .map { it.isAllowed }
            .timeout(REDIS_WAIT, Mono.just(true))
            .flatMap { allowed ->
                if (allowed) {
                    chain.filter(exchange)
                } else {
                    exchange.response.statusCode = HttpStatus.TOO_MANY_REQUESTS
                    exchange.response.setComplete()
                }
            }
    }

    private fun clientAddress(exchange: ServerWebExchange): String? {
        val headers = exchange.request.headers
        if (headers.host?.hostString.equals(DIRECT_HOST, ignoreCase = true)) return null
        return headers.getFirst("CF-Connecting-IP")?.takeIf { it.isNotBlank() }
    }

    private companion object {
        const val BUCKET = "client"
        /** Cloudflare 를 거치지 않고 서버로 바로 들어오는 호스트(시세 스트림) */
        const val DIRECT_HOST = "rt.1989v.com"
        val REDIS_WAIT: Duration = Duration.ofMillis(300)
    }
}
