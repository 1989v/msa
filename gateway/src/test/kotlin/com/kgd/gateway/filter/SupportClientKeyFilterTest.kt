package com.kgd.gateway.filter

import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.mockk
import io.mockk.verify
import io.netty.handler.codec.http.HttpMethod
import org.springframework.cloud.gateway.filter.GatewayFilterChain
import org.springframework.http.HttpStatus
import org.springframework.http.server.reactive.ReactorHttpHandlerAdapter
import org.springframework.mock.http.server.reactive.MockServerHttpRequest
import org.springframework.mock.web.server.MockServerWebExchange
import org.springframework.web.server.adapter.WebHttpHandlerBuilder
import reactor.netty.http.client.HttpClient
import reactor.netty.http.client.HttpClientResponse
import reactor.netty.http.server.HttpServer
import java.time.Duration
import javax.crypto.Mac
import javax.crypto.spec.SecretKeySpec

class SupportClientKeyFilterTest :
    BehaviorSpec({
        val secret = "s".repeat(32)

        fun key(ip: String): String =
            Mac.getInstance("HmacSHA256").run {
                init(SecretKeySpec(secret.toByteArray(), "HmacSHA256"))
                doFinal("support-ip:$ip".toByteArray()).joinToString("") { "%02x".format(it) }
            }

        fun request(
            filter: SupportClientKeyFilter,
            method: HttpMethod = HttpMethod.POST,
            path: String = "/api/v1/support/requests",
            real: String? = null,
            forwarded: String? = null,
        ): HttpClientResponse {
            val chain = GatewayFilterChain { exchange ->
                exchange.response.statusCode = HttpStatus.NO_CONTENT
                exchange.response.headers.set("Observed-Key", exchange.request.headers.getFirst("X-Support-IP-Key") ?: "absent")
                exchange.response.headers.set("Observed-Remote", exchange.request.remoteAddress?.address?.hostAddress ?: "absent")
                exchange.response.headers.set("Observed-User", exchange.request.headers.getFirst("X-User-Id") ?: "absent")
                exchange.response.setComplete()
            }
            val handler = WebHttpHandlerBuilder.webHandler { exchange -> filter.filter().filter(exchange, chain) }.build()
            val server = HttpServer.create().host("127.0.0.1").port(0).forwarded(true).handle(ReactorHttpHandlerAdapter(handler)).bindNow()
            try {
                return requireNotNull(
                    HttpClient.create()
                        .headers {
                            it.set("X-Support-IP-Key", "forged")
                            it.set("X-User-Id", "123")
                            if (real != null) it.set("X-Real-IP", real)
                            if (forwarded != null) it.set("Forwarded", "for=$forwarded;proto=https;host=example.test")
                        }
                        .request(method)
                        .uri("http://127.0.0.1:${server.port()}$path")
                        .response()
                        .block(Duration.ofSeconds(10)),
                )
            } finally {
                server.disposeNow()
            }
        }

        Given("support IP key gateway boundary") {
            Then("reads and admin replies need no IP configuration and discard a supplied IP key") {
                listOf(
                    HttpMethod.GET to "/api/v1/support/capabilities",
                    HttpMethod.GET to "/api/v1/support/grants",
                    HttpMethod.GET to "/api/v1/support/requests",
                    HttpMethod.GET to "/api/v1/support/requests/ticket",
                    HttpMethod.GET to "/api/v1/admin/support/requests",
                    HttpMethod.POST to "/api/v1/admin/support/requests/ticket/reply",
                ).forEach { (method, path) ->
                    val response = request(SupportClientKeyFilter("", "10.0.0.1"), method, path)
                    response.status().code() shouldBe 204
                    response.responseHeaders().get("Observed-Key") shouldBe "absent"
                    response.responseHeaders().get("Observed-User") shouldBe "123"
                }
            }
            Then("a blank secret denies submissions before proxying") {
                request(SupportClientKeyFilter("", "")).status().code() shouldBe 503
            }
            Then("a trusted physical ingress remains trusted when native forwarding rewrites the remote address") {
                val filter = SupportClientKeyFilter(secret, "127.0.0.1")
                val response = request(filter, real = "203.0.113.5", forwarded = "203.0.113.99")
                response.status().code() shouldBe 204
                response.responseHeaders().get("Observed-Remote") shouldBe "203.0.113.99"
                response.responseHeaders().get("Observed-Key") shouldBe key("203.0.113.5")
                val other = request(filter, real = "203.0.113.6", forwarded = "203.0.113.99")
                other.responseHeaders().get("Observed-Key") shouldBe key("203.0.113.6")
            }
            Then("a forwarded trusted address cannot disguise an untrusted physical peer") {
                request(
                    SupportClientKeyFilter(secret, "203.0.113.10"),
                    real = "203.0.113.5",
                    forwarded = "203.0.113.10",
                ).status().code() shouldBe 503
            }
            Then("missing or invalid ingress client addresses deny submissions") {
                listOf(null, "", "not-an-ip", "203.0.113.500", "203.0.113.5, 203.0.113.6").forEach { real ->
                    request(SupportClientKeyFilter(secret, "127.0.0.1"), real = real).status().code() shouldBe 503
                }
            }
            Then("submission path encodings and trailing slash cannot bypass enforcement") {
                listOf(
                    "/api/v1/support/requests",
                    "/api/v1/support/requests/",
                    "/api/v1/support/%72equests",
                    "/api/v1/support/requests;ignored=value",
                    "/api/v1/support/requests?ignored=value",
                ).forEach { path ->
                    request(SupportClientKeyFilter(secret, "127.0.0.1"), path = path).status().code() shouldBe 503
                }
            }
            Then("direct local access derives the physical peer and ignores spoofed forwarding") {
                val response = request(
                    SupportClientKeyFilter(secret, ""),
                    real = "203.0.113.5",
                    forwarded = "203.0.113.99",
                )
                response.status().code() shouldBe 204
                response.responseHeaders().get("Observed-Remote") shouldBe "203.0.113.99"
                response.responseHeaders().get("Observed-Key") shouldBe key("127.0.0.1")
            }
            Then("an unavailable native peer fails closed rather than trusting a rewritten address") {
                val exchange = MockServerWebExchange.from(MockServerHttpRequest.post("/api/v1/support/requests").build())
                val chain = mockk<GatewayFilterChain>()
                SupportClientKeyFilter(secret, "").filter().filter(exchange, chain).block()
                exchange.response.statusCode shouldBe HttpStatus.SERVICE_UNAVAILABLE
                verify(exactly = 0) { chain.filter(any()) }
            }
        }
    })
