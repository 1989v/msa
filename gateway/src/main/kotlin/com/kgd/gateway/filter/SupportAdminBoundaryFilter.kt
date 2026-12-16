package com.kgd.gateway.filter

import org.springframework.core.Ordered
import org.springframework.http.HttpHeaders
import org.springframework.http.HttpStatus
import org.springframework.http.server.PathContainer
import org.springframework.stereotype.Component
import org.springframework.web.server.ServerWebExchange
import org.springframework.web.server.WebFilter
import org.springframework.web.server.WebFilterChain
import reactor.core.publisher.Mono

/** ADR-0063: this API belongs to the Cloudflare Access protected admin host only. */
@Component
class SupportAdminBoundaryFilter : WebFilter, Ordered {
    // Run before Spring Security and Gateway's handler mapping (including global CORS).
    override fun getOrder(): Int = Ordered.HIGHEST_PRECEDENCE

    override fun filter(exchange: ServerWebExchange, chain: WebFilterChain): Mono<Void> {
        val normalized = exchange.request.path.elements().filterIsInstance<PathContainer.PathSegment>()
            .joinToString("/", prefix = "/") { it.valueToMatch() }
        if (!isAdminSupport(normalized)) return chain.filter(exchange)
        return rejectInvalidRequest(exchange) ?: chain.filter(exchange)
    }

    companion object {
        fun isAdminSupport(path: String): Boolean =
            path == "/api/v1/admin/support" || path.startsWith("/api/v1/admin/support/")

        fun allowsOrigin(origins: List<String>): Boolean = origins == listOf("https://admin.1989v.com")

        /** Called again by the selected route, independent of URL spelling or path predicates. */
        fun rejectInvalidRequest(exchange: ServerWebExchange): Mono<Void>? {
            val hosts = exchange.request.headers[HttpHeaders.HOST].orEmpty()
            val status = when {
                hosts.size != 1 || hosts.single() !in setOf("admin.1989v.com", "admin.1989v.com:443") -> HttpStatus.NOT_FOUND
                exchange.request.headers[HttpHeaders.ORIGIN].orEmpty().let { it.isNotEmpty() && !allowsOrigin(it) } -> HttpStatus.FORBIDDEN
                else -> return null
            }
            exchange.response.headers.cacheControl = "no-store, private"
            exchange.response.headers.set(HttpHeaders.PRAGMA, "no-cache")
            exchange.response.statusCode = status
            return exchange.response.setComplete()
        }
    }
}
