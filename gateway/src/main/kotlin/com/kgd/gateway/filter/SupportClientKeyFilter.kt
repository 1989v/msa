package com.kgd.gateway.filter

import org.springframework.beans.factory.annotation.Value
import org.springframework.cloud.gateway.filter.GatewayFilter
import org.springframework.http.HttpMethod
import org.springframework.http.HttpStatus
import org.springframework.http.server.reactive.ServerHttpRequest
import org.springframework.http.server.reactive.ServerHttpRequestDecorator
import org.springframework.stereotype.Component
import org.springframework.web.util.pattern.PathPatternParser
import reactor.netty.http.server.HttpServerRequest
import java.net.InetAddress
import java.net.InetSocketAddress
import javax.crypto.Mac
import javax.crypto.spec.SecretKeySpec

/** The peer must be the configured ingress; ingress must overwrite X-Real-IP. */
@Component
class SupportClientKeyFilter(
    @Value("\${support.ip-secret:\${SUPPORT_IP_SECRET:}}") private val secret: String,
    @Value("\${support.trusted-proxy-addresses:\${SUPPORT_TRUSTED_PROXY_ADDRESSES:}}") private val trustedProxies: String,
) {
    private val submissionPaths =
        listOf("/api/v1/support/requests", "/api/v1/support/requests/").map(PathPatternParser()::parse)

    fun filter() =
        GatewayFilter { exchange, chain ->
            val request = exchange.request.mutate().headers { it.remove("X-Support-IP-Key") }.build()
            val sanitized = exchange.mutate().request(request).build()
            if (!isSubmission(request)) {
                return@GatewayFilter chain.filter(sanitized)
            }
            val peer = physicalPeer(request)
            val trusted = trustedProxies.split(',').map(String::trim).filter(String::isNotEmpty)
            val ip =
                if (peer in
                    trusted
                ) {
                    request.headers.getFirst("X-Real-IP")
                } else if (trusted.isEmpty() &&
                    peer in setOf("127.0.0.1", "0:0:0:0:0:0:0:1", "::1")
                ) {
                    peer
                } else {
                    null
                }
            if (secret.length < 32 || ip.isNullOrBlank() || !ip.matches(Regex("[0-9a-fA-F:.]{3,45}"))) {
                SupportWriteErrors.respond(exchange, HttpStatus.SERVICE_UNAVAILABLE, "SUPPORT_UNAVAILABLE")
            } else {
                val canonicalIp = runCatching { InetAddress.getByName(ip).hostAddress }.getOrNull()
                if (canonicalIp == null) {
                    return@GatewayFilter SupportWriteErrors.respond(exchange, HttpStatus.SERVICE_UNAVAILABLE, "SUPPORT_UNAVAILABLE")
                }
                val key =
                    Mac.getInstance("HmacSHA256").run {
                        init(SecretKeySpec(secret.toByteArray(), "HmacSHA256"))
                        doFinal("support-ip:$canonicalIp".toByteArray()).joinToString("") { "%02x".format(it) }
                    }
                chain.filter(
                    exchange
                        .mutate()
                        .request(
                            request
                                .mutate()
                                .headers {
                                    it.remove("X-Support-IP-Key")
                                    it.set("X-Support-IP-Key", key)
                                }.build(),
                        ).build(),
                )
            }
        }

    internal fun isSubmission(request: ServerHttpRequest): Boolean =
        request.method == HttpMethod.POST && submissionPaths.any { it.matches(request.path.pathWithinApplication()) }

    private fun physicalPeer(request: ServerHttpRequest): String? {
        val native =
            runCatching { ServerHttpRequestDecorator.getNativeRequest<Any>(request) }
                .getOrNull() as? HttpServerRequest ?: return null
        // Native forwarding may rewrite request.remoteAddress; only the TCP channel identifies ingress.
        var peer: InetSocketAddress? = null
        native.withConnection { connection -> peer = connection.channel().remoteAddress() as? InetSocketAddress }
        return peer?.address?.hostAddress
    }
}
