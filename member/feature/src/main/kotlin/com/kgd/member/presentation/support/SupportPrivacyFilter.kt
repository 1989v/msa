package com.kgd.member.presentation.support

import jakarta.servlet.FilterChain
import jakarta.servlet.ReadListener
import jakarta.servlet.ServletInputStream
import jakarta.servlet.http.HttpServletRequest
import jakarta.servlet.http.HttpServletRequestWrapper
import jakarta.servlet.http.HttpServletResponse
import org.springframework.stereotype.Component
import org.springframework.beans.factory.annotation.Value
import java.security.MessageDigest
import java.net.URLDecoder
import java.nio.charset.StandardCharsets
import org.springframework.web.filter.OncePerRequestFilter
import tools.jackson.core.StreamReadFeature
import tools.jackson.databind.DeserializationFeature
import tools.jackson.databind.json.JsonMapper
import java.io.ByteArrayInputStream

/** Reject ambiguous input before MVC can coerce values or log a parsing exception. */
@Component
class SupportPrivacyFilter(
    @Value("\${support.gateway-token:\${SUPPORT_GATEWAY_TOKEN:}}") private val gatewayToken: String = "",
) : OncePerRequestFilter() {
    private val json = JsonMapper.builder()
        .enable(StreamReadFeature.STRICT_DUPLICATE_DETECTION)
        .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
        .build()

    private fun path(request: HttpServletRequest): String = try {
        URLDecoder.decode(request.requestURI, StandardCharsets.UTF_8).replace(Regex(";[^/]*"), "")
    } catch (_: IllegalArgumentException) { request.requestURI }

    override fun shouldNotFilter(request: HttpServletRequest): Boolean {
        val path = path(request)
        return !path.startsWith("/api/v1/support") && !path.startsWith("/api/v1/admin/support") && !path.startsWith("/internal/support")
    }

    override fun doFilterInternal(request: HttpServletRequest, response: HttpServletResponse, chain: FilterChain) {
        response.setHeader("Cache-Control", "no-store, private")
        response.setHeader("Pragma", "no-cache")
        if (path(request).startsWith("/api/v1/")) {
            val tokens = request.getHeaders("X-Support-Gateway-Token").toList()
            if (gatewayToken.length < 32 || tokens.size != 1 || tokens.single().length > 256 ||
                !MessageDigest.isEqual(gatewayToken.toByteArray(StandardCharsets.UTF_8), tokens.single().toByteArray(StandardCharsets.UTF_8))) {
                response.status = 403
                return
            }
        }
        if (request.requestURI != path(request) || request.requestURI.contains('\\')) {
            response.status = 400
            return
        }
        val maximumBytes = if (request.requestURI == "/api/v1/support/requests" && request.method == "POST") 960 * 1024 else 65536
        if (request.contentLengthLong > maximumBytes || request.getHeader("Transfer-Encoding") != null || request.queryString != null) {
            response.status = 400
            return
        }
        if (request.method !in setOf("POST", "PUT", "PATCH")) {
            chain.doFilter(request, response)
            return
        }
        val bytes = request.inputStream.readNBytes(maximumBytes + 1)
        if (bytes.size > maximumBytes) {
            response.status = 400
            return
        }
        // Claim has no input; all other support writes use a closed JSON object schema.
        if (request.requestURI == "/internal/support/jobs/claim" && bytes.isEmpty()) {
            chain.doFilter(request, response)
            return
        }
        if (request.contentType?.substringBefore(';')?.trim()?.lowercase() != "application/json" || !valid(request.requestURI, bytes)) {
            response.status = 400
            return
        }
        val wrapped = object : HttpServletRequestWrapper(request) {
            override fun getInputStream(): ServletInputStream {
                val stream = ByteArrayInputStream(bytes)
                return object : ServletInputStream() {
                    override fun read() = stream.read()
                    override fun isFinished() = stream.available() == 0
                    override fun isReady() = true
                    override fun setReadListener(listener: ReadListener?) = Unit
                }
            }
        }
        chain.doFilter(wrapped, response)
    }

    private fun valid(path: String, bytes: ByteArray): Boolean = try {
        val fields: Map<String, Boolean> = when {
            path == "/api/v1/support/requests" -> mapOf("service" to false, "page" to false, "category" to false, "problem" to false, "title" to false, "body" to false, "screenshotBase64" to false, "screenshotExtension" to false)
            path == "/api/v1/admin/support/accounts/resolve" -> mapOf("memberId" to false)
            path.startsWith("/api/v1/admin/support/requests/") && path.endsWith("/reply") -> mapOf("code" to false, "status" to false)
            path.startsWith("/api/v1/admin/support/accounts/") && path.endsWith("/grants") -> mapOf("attachments" to true, "autoFix" to true)
            path.startsWith("/internal/support/jobs/") && path.endsWith("/result") -> mapOf("leaseToken" to false, "code" to false, "retry" to true)
            else -> emptyMap()
        }
        val node = json.readTree(bytes)
        if (path == "/internal/support/jobs/claim") {
            node != null && node.isObject && node.isEmpty
        } else node != null && node.isObject && fields.isNotEmpty() &&
            node.properties().all { (key, value) ->
                fields.containsKey(key) && if (fields.getValue(key)) value.isBoolean else value.isString || (key in setOf("title", "body", "screenshotBase64", "screenshotExtension") && value.isNull)
            } && fields.keys.filter { it !in setOf("title", "body", "screenshotBase64", "screenshotExtension", "retry") }.all { node.has(it) }
    } catch (_: Exception) {
        false
    }
}
