package com.kgd.gateway.filter

import org.springframework.cloud.gateway.filter.GatewayFilter
import org.springframework.cloud.gateway.filter.GatewayFilterChain
import org.springframework.core.io.buffer.DataBufferLimitException
import org.springframework.core.io.buffer.DataBufferUtils
import org.springframework.http.HttpHeaders
import org.springframework.http.HttpMethod
import org.springframework.http.HttpStatus
import org.springframework.http.server.reactive.ServerHttpRequestDecorator
import org.springframework.stereotype.Component
import org.springframework.web.server.ServerWebExchange
import reactor.core.publisher.Flux
import reactor.core.publisher.Mono
import tools.jackson.core.JsonToken
import tools.jackson.core.StreamReadConstraints
import tools.jackson.core.StreamReadFeature
import tools.jackson.core.json.JsonFactory

@Component
class SupportWriteGuardFilter(
    private val attempts: SupportWriteAttemptStore,
    private val clientKey: SupportClientKeyFilter,
) {
    private val screenshotJson = JsonFactory.builder()
        .streamReadConstraints(StreamReadConstraints.builder().maxNestingDepth(2).maxStringLength(MAX_SCREENSHOT_BODY_BYTES).build())
        .enable(StreamReadFeature.STRICT_DUPLICATE_DETECTION)
        .build()

    fun filter(admin: Boolean) = GatewayFilter { exchange, chain ->
        val request = exchange.request
        if (request.method in setOf(HttpMethod.GET, HttpMethod.HEAD, HttpMethod.OPTIONS)) {
            if (hasMethodOverride(exchange)) {
                return@GatewayFilter SupportWriteErrors.respond(exchange, HttpStatus.BAD_REQUEST, "SUPPORT_INVALID_REQUEST")
            }
            return@GatewayFilter clientKey.filter().filter(exchange, chain)
        }
        val userId = request.headers.getFirst("X-User-Id")
        if (userId?.toLongOrNull()?.takeIf { it > 0 } == null) {
            return@GatewayFilter SupportWriteErrors.respond(exchange, HttpStatus.UNAUTHORIZED, "SUPPORT_UNAUTHORIZED")
        }
        if (!admin && !clientKey.isSubmission(request)) {
            return@GatewayFilter SupportWriteErrors.respond(exchange, HttpStatus.METHOD_NOT_ALLOWED, "SUPPORT_INVALID_REQUEST")
        }
        check(exchange, attempts.account(userId, admin)) {
            clientKey.filter().filter(exchange, GatewayFilterChain { keyed ->
                if (admin) {
                    validateAndForward(keyed, chain, admin)
                } else {
                    val ipKey = keyed.request.headers.getFirst("X-Support-IP-Key")
                    if (ipKey == null) {
                        SupportWriteErrors.respond(keyed, HttpStatus.SERVICE_UNAVAILABLE, "SUPPORT_UNAVAILABLE")
                    } else {
                        check(keyed, attempts.ip(ipKey)) { validateAndForward(keyed, chain, admin) }
                    }
                }
            })
        }
    }

    private fun check(exchange: ServerWebExchange, decision: Mono<SupportWriteAttemptStore.Decision>, next: () -> Mono<Void>): Mono<Void> =
        decision.map { it to true }
            .onErrorReturn(SupportWriteAttemptStore.Decision() to false)
            .flatMap { (result, available) ->
                when {
                    !available -> SupportWriteErrors.respond(exchange, HttpStatus.SERVICE_UNAVAILABLE, "SUPPORT_UNAVAILABLE")
                    result.code != null -> SupportWriteErrors.respond(exchange, HttpStatus.TOO_MANY_REQUESTS, result.code, result.retryAfter)
                    else -> next()
                }
            }

    private fun validateAndForward(exchange: ServerWebExchange, chain: GatewayFilterChain, admin: Boolean): Mono<Void> {
        val request = exchange.request
        val headers = request.headers
        if (request.method !in setOf(HttpMethod.POST, HttpMethod.PUT, HttpMethod.PATCH, HttpMethod.DELETE) ||
            hasMethodOverride(exchange) ||
            headers[HttpHeaders.CONTENT_ENCODING].orEmpty().any { !it.equals("identity", true) } ||
            headers[HttpHeaders.TRANSFER_ENCODING].orEmpty().any { !it.equals("chunked", true) }
        ) return SupportWriteErrors.respond(exchange, HttpStatus.BAD_REQUEST, "SUPPORT_INVALID_REQUEST")
        val contentType = runCatching { headers.contentType }.getOrNull()
        if (headers[HttpHeaders.CONTENT_TYPE]?.size != 1 || contentType?.type != "application" || contentType.subtype != "json") {
            return SupportWriteErrors.respond(exchange, HttpStatus.UNSUPPORTED_MEDIA_TYPE, "SUPPORT_INVALID_REQUEST")
        }
        val lengths = headers[HttpHeaders.CONTENT_LENGTH].orEmpty()
        if (lengths.size > 1 || (lengths.isNotEmpty() && lengths.single().toLongOrNull()?.takeIf { it >= 0 } == null) ||
            (lengths.isNotEmpty() && headers.containsHeader(HttpHeaders.TRANSFER_ENCODING))
        ) return SupportWriteErrors.respond(exchange, HttpStatus.BAD_REQUEST, "SUPPORT_INVALID_REQUEST")
        val screenshotSubmission = !admin && request.method == HttpMethod.POST && request.uri.rawPath == "/api/v1/support/requests"
        val maxBytes = if (screenshotSubmission) MAX_SCREENSHOT_BODY_BYTES else MAX_BODY_BYTES
        if ((lengths.singleOrNull()?.toLongOrNull() ?: 0) > maxBytes) {
            return SupportWriteErrors.respond(exchange, HttpStatus.PAYLOAD_TOO_LARGE, "SUPPORT_BODY_TOO_LARGE")
        }
        // Buffer only this bounded payload, before upstream routing; chunked bodies have the same ceiling.
        return DataBufferUtils.join(request.body, maxBytes)
            .map { buffer ->
                try {
                    ByteArray(buffer.readableByteCount()).also(buffer::read)
                } finally {
                    DataBufferUtils.release(buffer)
                }
            }
            .defaultIfEmpty(ByteArray(0))
            .map<Pair<ByteArray, HttpStatus?>> { it to null }
            .onErrorResume { error ->
                Mono.just(ByteArray(0) to if (error is DataBufferLimitException) HttpStatus.PAYLOAD_TOO_LARGE else HttpStatus.BAD_REQUEST)
            }
            .flatMap { (bytes, failure) ->
                if (failure != null) {
                    SupportWriteErrors.respond(exchange, failure, if (failure == HttpStatus.PAYLOAD_TOO_LARGE) "SUPPORT_BODY_TOO_LARGE" else "SUPPORT_INVALID_REQUEST")
                } else if (bytes.size > MAX_BODY_BYTES && !hasBoundedScreenshot(bytes)) {
                    SupportWriteErrors.respond(exchange, HttpStatus.PAYLOAD_TOO_LARGE, "SUPPORT_BODY_TOO_LARGE")
                } else {
                    val cached = object : ServerHttpRequestDecorator(request) {
                        override fun getHeaders() = HttpHeaders().also {
                            it.putAll(super.getHeaders())
                            it.remove(HttpHeaders.TRANSFER_ENCODING)
                            it.contentLength = bytes.size.toLong()
                        }
                        override fun getBody() = Flux.defer { Flux.just(exchange.response.bufferFactory().wrap(bytes)) }
                    }
                    chain.filter(exchange.mutate().request(cached).build())
                }
            }
    }

    // Identify only the larger transport envelope. Member remains authoritative for grants and image validation.
    // Never log parsing failures: exception messages can contain private payload fragments.
    private fun hasBoundedScreenshot(bytes: ByteArray): Boolean = try {
        screenshotJson.createParser(bytes).use { parser ->
            if (parser.nextToken() != JsonToken.START_OBJECT) return false
            var screenshotBytes = 0L
            var hasScreenshot = false
            var hasExtension = false
            while (parser.nextToken() != JsonToken.END_OBJECT) {
                if (parser.currentToken() != JsonToken.PROPERTY_NAME) return false
                val name = parser.currentName()
                val token = parser.nextToken()
                if (token != JsonToken.VALUE_STRING && token != JsonToken.VALUE_NULL) return false
                val start = parser.currentTokenLocation().byteOffset
                val value = if (token == JsonToken.VALUE_STRING) parser.string else null
                when (name) {
                    "screenshotBase64" -> {
                        hasScreenshot = !value.isNullOrEmpty()
                        // Exclude only the raw string contents; all other bytes keep the ordinary ceiling.
                        screenshotBytes = parser.currentLocation().byteOffset - start - 2
                    }
                    "screenshotExtension" -> hasExtension = value in setOf("png", "jpg", "jpeg")
                }
            }
            parser.nextToken() == null && hasScreenshot && hasExtension && bytes.size - screenshotBytes <= MAX_BODY_BYTES
        }
    } catch (_: Exception) {
        false
    }

    private fun hasMethodOverride(exchange: ServerWebExchange): Boolean =
        listOf("X-HTTP-Method-Override", "X-Method-Override", "X-HTTP-Method").any { exchange.request.headers.containsHeader(it) } ||
            exchange.request.queryParams.containsKey("_method")

    companion object {
        private const val MAX_BODY_BYTES = 64 * 1024
        private const val MAX_SCREENSHOT_BODY_BYTES = 960 * 1024
    }
}
