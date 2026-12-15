package com.kgd.gateway.filter

import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.every
import io.mockk.mockk
import io.mockk.slot
import io.mockk.verify
import org.springframework.cloud.gateway.filter.GatewayFilterChain
import org.springframework.http.HttpStatus
import org.springframework.mock.http.server.reactive.MockServerHttpRequest
import org.springframework.mock.web.server.MockServerWebExchange
import org.springframework.web.server.ServerWebExchange
import reactor.core.publisher.Mono
import java.net.InetSocketAddress

class SupportClientKeyFilterTest :
    BehaviorSpec({
        val secret = "s".repeat(32)

        fun request(
            peer: String,
            real: String? = null,
        ) = MockServerWebExchange.from(
            MockServerHttpRequest
                .get("http://localhost/api/v1/support/requests")
                .remoteAddress(InetSocketAddress(peer, 443))
                .header("X-Support-IP-Key", "forged")
                .also { if (real != null) it.header("X-Real-IP", real) }
                .build(),
        )
        Given("support IP key gateway boundary") {
            Then("a blank secret denies before proxying") {
                val chain = mockk<GatewayFilterChain>()
                val exchange = request("127.0.0.1")
                SupportClientKeyFilter("", "").filter().filter(exchange, chain).block()
                exchange.response.statusCode shouldBe HttpStatus.SERVICE_UNAVAILABLE
                verify(exactly = 0) { chain.filter(any()) }
            }
            Then("the trusted ingress supplies the client IP and untrusted supplied key is overwritten") {
                val capture = slot<ServerWebExchange>()
                val chain = mockk<GatewayFilterChain>()
                every { chain.filter(capture(capture)) } returns Mono.empty()
                val filter = SupportClientKeyFilter(secret, "10.0.0.1")
                filter.filter().filter(request("10.0.0.1", "203.0.113.5"), chain).block()
                val first =
                    capture.captured.request.headers
                        .getFirst("X-Support-IP-Key")!!
                first.matches(Regex("[0-9a-f]{64}")) shouldBe true
                filter.filter().filter(request("10.0.0.1", "203.0.113.6"), chain).block()
                (
                    first !=
                        capture.captured.request.headers
                            .getFirst("X-Support-IP-Key")
                ) shouldBe true
            }
            Then("an unexpected proxy and a missing real client IP fail closed") {
                val filter = SupportClientKeyFilter(secret, "10.0.0.1")
                listOf(request("10.0.0.2", "203.0.113.5"), request("10.0.0.1")).forEach { exchange ->
                    filter.filter().filter(exchange, mockk()).block()
                    exchange.response.statusCode shouldBe HttpStatus.SERVICE_UNAVAILABLE
                }
            }
            Then("direct local access ignores spoofed forwarded headers") {
                val capture = slot<ServerWebExchange>()
                val chain = mockk<GatewayFilterChain>()
                every { chain.filter(capture(capture)) } returns Mono.empty()
                val filter = SupportClientKeyFilter(secret, "")
                filter.filter().filter(request("127.0.0.1", "203.0.113.5"), chain).block()
                val first =
                    capture.captured.request.headers
                        .getFirst("X-Support-IP-Key")
                filter.filter().filter(request("127.0.0.1", "203.0.113.6"), chain).block()
                capture.captured.request.headers
                    .getFirst("X-Support-IP-Key") shouldBe first
            }
        }
    })
