package com.kgd.gateway.config

import org.springframework.cloud.gateway.filter.ratelimit.KeyResolver
import org.springframework.cloud.gateway.filter.ratelimit.RedisRateLimiter
import org.springframework.context.annotation.Bean
import org.springframework.context.annotation.Configuration
import org.springframework.context.annotation.Primary
import reactor.core.publisher.Mono

@Configuration
class RateLimiterConfig {

    @Bean
    fun ipKeyResolver(): KeyResolver = KeyResolver { exchange ->
        Mono.just(exchange.request.remoteAddress?.address?.hostAddress ?: "unknown")
    }

    // @Primary so Spring Cloud Gateway's requestRateLimiterGatewayFilterFactory
    // picks this one by default when it asks for a single KeyResolver bean.
    // GatewayRouteConfig also references it explicitly by field name via
    // constructor injection, so the behaviour is unchanged.
    @Bean
    @Primary
    fun userKeyResolver(): KeyResolver = KeyResolver { exchange ->
        Mono.just(
            exchange.request.headers.getFirst("X-User-Id")
                ?: exchange.request.remoteAddress?.address?.hostAddress
                ?: "unknown"
        )
    }

    /**
     * 광고 공개 라우트 전용 — 방문자 IP 로 센다. 클러스터 안에서 remoteAddress 는 ingress 파드 IP
     * 하나라 그대로 쓰면 모든 방문자가 한 통을 나눠 쓴다. `CF-Connecting-IP` 는 Cloudflare 가 넣는
     * 값이고, 우회 호스트(rt)에서는 위조할 수 있으므로 광고 라우트는 Host 허용 목록과 함께 쓴다.
     */
    @Bean
    fun adsClientIpKeyResolver(): KeyResolver = KeyResolver { exchange ->
        Mono.just(
            exchange.request.headers.getFirst("CF-Connecting-IP")?.takeIf { it.isNotBlank() }
                ?: exchange.request.remoteAddress?.address?.hostAddress
                ?: "unknown"
        )
    }

    /** Cafe anonymous counts: existing transport-IP token bucket only, short Redis TTL, no identity ledger. */
    @Bean
    fun cafeShortcutRateLimiter(): RedisRateLimiter = RedisRateLimiter(1, 5, 1)

    /** 지도 띄우기(비로그인 쓰기) — 한 주소가 월 상한을 혼자 다 쓰지 못하는 속도. 넘으면 화면이 무료 지도를 띄운다. */
    @Bean
    fun mapLoadRateLimiter(): RedisRateLimiter = RedisRateLimiter(1, 20, 1)

    /**
     * 한 주소가 모든 API 를 합쳐 부를 수 있는 속도 — 초당 20회, 몰아서 200회(ClientRateLimitFilter).
     * 사람은 화면 하나에 열 번 안팎이고, 가장 많이 부르는 것은 이미지 빌드의 프리렌더(초당 17회 안팎)다. 프리렌더는
     * 429 를 받으면 기다렸다가 다시 부른다.
     */
    @Bean
    fun clientRateLimiter(): RedisRateLimiter = RedisRateLimiter(20, 200, 1)

    /**
     * Redis Token Bucket Rate Limiter.
     * replenishRate: 100 tokens/sec
     * burstCapacity: 200 tokens (allows short bursts)
     * requestedTokens: 1 token per request
     *
     * Flash Sale 시 환경변수로 조절 가능 (재시작 필요).
     */
    @Bean
    @Primary
    fun redisRateLimiter(): RedisRateLimiter =
        RedisRateLimiter(100, 200, 1)
}
