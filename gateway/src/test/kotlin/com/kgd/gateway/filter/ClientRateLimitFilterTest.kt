package com.kgd.gateway.filter

import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.comparables.shouldBeLessThan
import io.kotest.matchers.shouldBe
import io.mockk.every
import io.mockk.mockk
import io.mockk.verify
import org.springframework.cloud.gateway.filter.GatewayFilterChain
import org.springframework.cloud.gateway.filter.ratelimit.RateLimiter
import org.springframework.cloud.gateway.filter.ratelimit.RedisRateLimiter
import org.springframework.http.HttpStatus
import org.springframework.mock.http.server.reactive.MockServerHttpRequest
import org.springframework.mock.web.server.MockServerWebExchange
import reactor.core.publisher.Mono
import kotlin.time.Duration.Companion.seconds
import kotlin.time.measureTime

/** 판정 근거: 리미터의 답에 따라 요청이 뒤로 넘어갔는지와 응답 상태. */
class ClientRateLimitFilterTest : BehaviorSpec({

    fun run(limiter: RedisRateLimiter, client: String?, host: String = "place.1989v.com"): Pair<Boolean, MockServerWebExchange> {
        var forwarded = false
        val request = MockServerHttpRequest.get("https://$host/api/search/attractions").header("Host", host)
        client?.let { request.header("CF-Connecting-IP", it) }
        val exchange = MockServerWebExchange.from(request.build())
        ClientRateLimitFilter(limiter).filter(exchange, GatewayFilterChain { Mono.fromRunnable { forwarded = true } }).block()
        return forwarded to exchange
    }
    fun limiter(allowed: Boolean) = mockk<RedisRateLimiter>().also {
        every { it.isAllowed(any(), any()) } returns Mono.just(RateLimiter.Response(allowed, emptyMap()))
    }

    given("한 주소가 API 를 부를 때") {
        then("한도 안이면 넘기고, 방문자 주소로 센다") {
            val limiter = limiter(allowed = true)
            run(limiter, "203.0.113.7").first shouldBe true
            verify(exactly = 1) { limiter.isAllowed("client", "203.0.113.7") }
        }
        then("한도를 넘으면 넘기지 않고 429 로 답한다") {
            val (forwarded, exchange) = run(limiter(allowed = false), "203.0.113.7")
            forwarded shouldBe false
            exchange.response.statusCode shouldBe HttpStatus.TOO_MANY_REQUESTS
        }
    }

    given("방문자 주소를 믿을 수 없는 요청") {
        then("주소가 없으면 세지 않고 넘긴다 — 모두가 한 통을 나눠 쓰지 않는다") {
            val limiter = limiter(allowed = false)
            run(limiter, null).first shouldBe true
            verify(exactly = 0) { limiter.isAllowed(any(), any()) }
        }
        then("Cloudflare 를 거치지 않는 호스트면 세지 않고 넘긴다 — 꾸민 주소로 남의 한도를 깎지 못한다") {
            val limiter = limiter(allowed = false)
            run(limiter, "203.0.113.7", host = "rt.1989v.com").first shouldBe true
            verify(exactly = 0) { limiter.isAllowed(any(), any()) }
        }
    }

    given("Redis 가 답하지 않을 때") {
        then("오래 기다리지 않고 넘긴다") {
            val limiter = mockk<RedisRateLimiter> { every { isAllowed(any(), any()) } returns Mono.never() }
            measureTime { run(limiter, "203.0.113.7").first shouldBe true } shouldBeLessThan 2.seconds
        }
    }
})
