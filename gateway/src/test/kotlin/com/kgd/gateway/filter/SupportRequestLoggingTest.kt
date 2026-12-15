package com.kgd.gateway.filter

import ch.qos.logback.classic.Logger
import ch.qos.logback.classic.spi.ILoggingEvent
import ch.qos.logback.core.read.ListAppender
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import org.slf4j.LoggerFactory
import org.springframework.cloud.gateway.filter.GatewayFilterChain
import org.springframework.cloud.gateway.route.Route
import org.springframework.cloud.gateway.support.ServerWebExchangeUtils.GATEWAY_ROUTE_ATTR
import org.springframework.mock.http.server.reactive.MockServerHttpRequest
import org.springframework.mock.web.server.MockServerWebExchange
import reactor.core.publisher.Mono

class SupportRequestLoggingTest : BehaviorSpec({
    Given("support route privacy") {
        Then("encoded support routes do not log query body or internal credentials") {
            val logger = LoggerFactory.getLogger(RequestLoggingFilter::class.java) as Logger
            val appender = ListAppender<ILoggingEvent>().also { it.start(); logger.addAppender(it) }
            try {
                listOf("support-private", "support-admin").forEach { routeId ->
                    val exchange = MockServerWebExchange.from(MockServerHttpRequest.post("/api/v1/%73upport/requests?secret=CANARY")
                        .header("X-Support-Gateway-Token", "TOKEN-CANARY").body("BODY-CANARY"))
                    exchange.attributes[GATEWAY_ROUTE_ATTR] = Route.async().id(routeId).uri("http://account:8093").predicate { true }.build()
                    RequestLoggingFilter().filter(exchange, GatewayFilterChain { Mono.empty() }).block()
                    exchange.response.headers.cacheControl shouldBe "no-store, private"
                }
                appender.list.size shouldBe 0
            } finally {
                logger.detachAppender(appender)
                appender.stop()
            }
        }
    }
})
