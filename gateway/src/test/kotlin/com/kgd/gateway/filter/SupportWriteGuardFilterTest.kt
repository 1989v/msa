package com.kgd.gateway.filter

import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.clearMocks
import io.mockk.every
import io.mockk.mockk
import io.mockk.verify
import org.springframework.cloud.gateway.filter.GatewayFilter
import org.springframework.cloud.gateway.filter.GatewayFilterChain
import org.springframework.core.io.buffer.DataBufferUtils
import org.springframework.core.io.buffer.DefaultDataBufferFactory
import org.springframework.http.HttpHeaders
import org.springframework.http.HttpStatus
import org.springframework.mock.http.server.reactive.MockServerHttpRequest
import org.springframework.mock.web.server.MockServerWebExchange
import org.springframework.web.server.ServerWebExchange
import reactor.core.publisher.Flux
import reactor.core.publisher.Mono

class SupportWriteGuardFilterTest : BehaviorSpec({
    val attempts = mockk<SupportWriteAttemptStore>()
    val keys = mockk<SupportClientKeyFilter>()
    val guard = SupportWriteGuardFilter(attempts, keys)
    val events = mutableListOf<String>()
    var forwarded: ServerWebExchange? = null
    var body = ""
    val chain = GatewayFilterChain { exchange ->
        forwarded = exchange
        DataBufferUtils.join(exchange.request.body).doOnNext {
            body = it.toString(Charsets.UTF_8)
            DataBufferUtils.release(it)
        }.then()
    }
    beforeEach {
        clearMocks(attempts, keys)
        events.clear()
        forwarded = null
        body = ""
        every { attempts.account(any(), any()) } answers { events.add("account"); Mono.just(SupportWriteAttemptStore.Decision()) }
        every { attempts.ip(any()) } answers { events.add("ip"); Mono.just(SupportWriteAttemptStore.Decision()) }
        every { keys.isSubmission(any()) } returns true
        every { keys.filter() } returns GatewayFilter { exchange, next ->
            next.filter(exchange.mutate().request(exchange.request.mutate().header("X-Support-IP-Key", "a".repeat(64)).build()).build())
        }
    }
    fun request(content: String = "{invalid", type: String = "application/json") =
        MockServerWebExchange.from(MockServerHttpRequest.post("/api/v1/support/requests")
            .header("X-User-Id", "7").header(HttpHeaders.CONTENT_TYPE, type).body(content))

    Given("support attempts are enforced before body validation and upstream forwarding") {
        Then("malformed JSON and duplicate payloads both consume account and IP attempts before reading") {
            repeat(2) {
                val buffer = DefaultDataBufferFactory.sharedInstance.wrap("{invalid".toByteArray())
                val exchange = MockServerWebExchange.from(MockServerHttpRequest.post("/api/v1/support/requests")
                    .header("X-User-Id", "7").header(HttpHeaders.CONTENT_TYPE, "application/json")
                    .body(Flux.defer { events.add("body"); Flux.just(buffer) }))
                guard.filter(false).filter(exchange, chain).block()
                body shouldBe "{invalid"
            }
            events shouldBe listOf("account", "ip", "body", "account", "ip", "body")
        }
        Then("invalid media type is rejected after counting attempts") {
            val exchange = request(type = "text/plain")
            guard.filter(false).filter(exchange, chain).block()
            exchange.response.statusCode shouldBe HttpStatus.UNSUPPORTED_MEDIA_TYPE
            events shouldBe listOf("account", "ip")
            forwarded shouldBe null
        }
        Then("account cooldown returns a safe 429 with Retry-After and never reads the body") {
            every { attempts.account("7", false) } returns Mono.just(SupportWriteAttemptStore.Decision("SUPPORT_WRITE_SUSPENDED", 123))
            val exchange = request()
            guard.filter(false).filter(exchange, chain).block()
            exchange.response.statusCode shouldBe HttpStatus.TOO_MANY_REQUESTS
            exchange.response.headers.getFirst(HttpHeaders.RETRY_AFTER) shouldBe "123"
            requireNotNull(exchange.response.bodyAsString.block()).contains("SUPPORT_WRITE_SUSPENDED") shouldBe true
            forwarded shouldBe null
            verify(exactly = 0) { attempts.ip(any()) }
        }
        Then("IP rate limiting is separate from the account cooldown code") {
            every { attempts.ip(any()) } returns Mono.just(SupportWriteAttemptStore.Decision("SUPPORT_RATE_LIMIT", 60))
            val exchange = request()
            guard.filter(false).filter(exchange, chain).block()
            exchange.response.statusCode shouldBe HttpStatus.TOO_MANY_REQUESTS
            requireNotNull(exchange.response.bodyAsString.block()).contains("SUPPORT_RATE_LIMIT") shouldBe true
            forwarded shouldBe null
        }
        Then("missing authentication and Redis errors fail closed") {
            val anonymous = MockServerWebExchange.from(MockServerHttpRequest.post("/api/v1/support/requests").body("{}"))
            guard.filter(false).filter(anonymous, chain).block()
            anonymous.response.statusCode shouldBe HttpStatus.UNAUTHORIZED
            verify(exactly = 0) { attempts.account(any(), any()) }
            every { attempts.account(any(), any()) } returns Mono.error(IllegalStateException("unavailable"))
            val exchange = request()
            guard.filter(false).filter(exchange, chain).block()
            exchange.response.statusCode shouldBe HttpStatus.SERVICE_UNAVAILABLE
            forwarded shouldBe null
        }
        Then("admin reply and grant writes count independently without an IP lookup") {
            listOf("/api/v1/admin/support/requests/ticket/reply", "/api/v1/admin/support/grants/7").forEach { path ->
                val exchange = MockServerWebExchange.from(MockServerHttpRequest.put(path)
                    .header("X-User-Id", "7").header(HttpHeaders.CONTENT_TYPE, "application/json").body("{}"))
                guard.filter(true).filter(exchange, chain).block()
                body shouldBe "{}"
            }
            verify(exactly = 2) { attempts.account("7", true) }
            verify(exactly = 0) { attempts.ip(any()) }
        }
        Then("declared and chunked bodies over 64KiB never reach upstream") {
            val oversized = request("a".repeat(65537))
            guard.filter(false).filter(oversized, chain).block()
            oversized.response.statusCode shouldBe HttpStatus.PAYLOAD_TOO_LARGE
            val buffers = Flux.just("a".repeat(32768), "b".repeat(32769)).map { DefaultDataBufferFactory.sharedInstance.wrap(it.toByteArray()) }
            val chunked = MockServerWebExchange.from(MockServerHttpRequest.post("/api/v1/support/requests")
                .header("X-User-Id", "7").header(HttpHeaders.CONTENT_TYPE, "application/json")
                .header(HttpHeaders.TRANSFER_ENCODING, "chunked").body(buffers))
            guard.filter(false).filter(chunked, chain).block()
            chunked.response.statusCode shouldBe HttpStatus.PAYLOAD_TOO_LARGE
            forwarded shouldBe null
        }
        Then("valid chunked JSON is forwarded with exact length and no transfer encoding") {
            val exchange = MockServerWebExchange.from(MockServerHttpRequest.post("/api/v1/support/requests")
                .header("X-User-Id", "7").header(HttpHeaders.CONTENT_TYPE, "application/json")
                .header(HttpHeaders.TRANSFER_ENCODING, "chunked").body("{}"))
            guard.filter(false).filter(exchange, chain).block()
            requireNotNull(forwarded).request.headers.contentLength shouldBe 2
            requireNotNull(forwarded).request.headers.containsHeader(HttpHeaders.TRANSFER_ENCODING) shouldBe false
            body shouldBe "{}"
        }
        Then("an unreadable body fails with a fixed response and no upstream forwarding") {
            val exchange = MockServerWebExchange.from(MockServerHttpRequest.post("/api/v1/support/requests")
                .header("X-User-Id", "7").header(HttpHeaders.CONTENT_TYPE, "application/json")
                .body(Flux.error(IllegalArgumentException("private-canary"))))
            guard.filter(false).filter(exchange, chain).block()
            exchange.response.statusCode shouldBe HttpStatus.BAD_REQUEST
            requireNotNull(exchange.response.bodyAsString.block()).contains("private-canary") shouldBe false
            forwarded shouldBe null
        }
        Then("method override headers and query overrides cannot reach upstream") {
            val exchange = MockServerWebExchange.from(MockServerHttpRequest.post("/api/v1/support/requests")
                .header("X-User-Id", "7").header("X-HTTP-Method-Override", "DELETE")
                .header(HttpHeaders.CONTENT_TYPE, "application/json").body("{}"))
            guard.filter(false).filter(exchange, chain).block()
            exchange.response.statusCode shouldBe HttpStatus.BAD_REQUEST
            forwarded shouldBe null
            events shouldBe listOf("account", "ip")
        }
    }
})
