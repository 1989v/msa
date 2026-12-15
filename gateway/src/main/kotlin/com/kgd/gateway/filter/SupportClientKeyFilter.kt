package com.kgd.gateway.filter

import org.springframework.beans.factory.annotation.Value
import org.springframework.cloud.gateway.filter.GatewayFilter
import org.springframework.http.HttpStatus
import org.springframework.stereotype.Component
import java.net.InetAddress
import javax.crypto.Mac
import javax.crypto.spec.SecretKeySpec

/** The peer must be the configured ingress; ingress must overwrite X-Real-IP. */
@Component
class SupportClientKeyFilter(
    @Value("\${support.ip-secret:\${SUPPORT_IP_SECRET:}}") private val secret: String,
    @Value("\${support.trusted-proxy-addresses:\${SUPPORT_TRUSTED_PROXY_ADDRESSES:}}") private val trustedProxies: String,
) {
    fun filter() =
        GatewayFilter { exchange, chain ->
            val request = exchange.request
            val peer = request.remoteAddress?.address?.hostAddress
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
                exchange.response.statusCode = HttpStatus.SERVICE_UNAVAILABLE
                exchange.response.setComplete()
            } else {
                val canonicalIp = runCatching { InetAddress.getByName(ip).hostAddress }.getOrNull()
                if (canonicalIp == null) {
                    exchange.response.statusCode = HttpStatus.SERVICE_UNAVAILABLE
                    return@GatewayFilter exchange.response.setComplete()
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
}
