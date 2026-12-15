package com.kgd.gateway.filter

import io.github.oshai.kotlinlogging.KotlinLogging
import org.springframework.cloud.gateway.filter.GatewayFilterChain
import org.springframework.cloud.gateway.filter.GlobalFilter
import org.springframework.cloud.gateway.route.Route
import org.springframework.cloud.gateway.support.ServerWebExchangeUtils.GATEWAY_ROUTE_ATTR
import org.springframework.core.Ordered
import org.springframework.stereotype.Component
import org.springframework.web.server.ServerWebExchange
import reactor.core.publisher.Mono
import java.time.Duration
import java.time.Instant

@Component
class RequestLoggingFilter : GlobalFilter, Ordered {

    private val log = KotlinLogging.logger {}

    override fun getOrder(): Int = Ordered.HIGHEST_PRECEDENCE

    override fun filter(exchange: ServerWebExchange, chain: GatewayFilterChain): Mono<Void> {
        // Private support identifiers and any accidental query text stay out of access logs.
        val routeId = exchange.getAttribute<Route>(GATEWAY_ROUTE_ATTR)?.id
        if (routeId in setOf("support-private", "support-admin") || exchange.request.path.value().startsWith("/api/v1/support") || exchange.request.path.value().startsWith("/api/v1/admin/support")) {
            exchange.response.headers.set("Cache-Control", "no-store, private")
            exchange.response.headers.set("Pragma", "no-cache")
            return chain.filter(exchange)
        }
        val start = Instant.now()
        val request = exchange.request
        val method = request.method
        if (request.path.value() == "/api/v1/ranking/cafe/nearby-search") {
            exchange.response.headers.cacheControl = "no-store"
        }
        val uri = if (request.path.value() == "/api/v1/ranking/cafe/nearby-search") request.path.value() else request.uri.toString()

        return chain.filter(exchange).doFinally {
            val duration = Duration.between(start, Instant.now()).toMillis()
            val statusCode = exchange.response.statusCode?.value() ?: 0
            log.info { "[$method] $uri → $statusCode (${duration}ms)" }
        }
    }
}
