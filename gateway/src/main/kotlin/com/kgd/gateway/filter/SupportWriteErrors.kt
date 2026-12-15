package com.kgd.gateway.filter

import org.springframework.http.HttpHeaders
import org.springframework.http.HttpStatus
import org.springframework.http.MediaType
import org.springframework.web.server.ServerWebExchange
import reactor.core.publisher.Mono

internal object SupportWriteErrors {
    fun respond(exchange: ServerWebExchange, status: HttpStatus, code: String, retryAfter: Long? = null): Mono<Void> {
        exchange.response.statusCode = status
        exchange.response.headers.contentType = MediaType.APPLICATION_JSON
        exchange.response.headers.cacheControl = "no-store, private"
        if (retryAfter != null) exchange.response.headers.set(HttpHeaders.RETRY_AFTER, retryAfter.coerceAtLeast(1).toString())
        val json = """{"success":false,"error":{"code":"$code","message":"Support request could not be accepted."}}"""
        return exchange.response.writeWith(Mono.just(exchange.response.bufferFactory().wrap(json.toByteArray(Charsets.UTF_8))))
    }
}
