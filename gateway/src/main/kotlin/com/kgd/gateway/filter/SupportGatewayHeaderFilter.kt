package com.kgd.gateway.filter

import org.springframework.cloud.gateway.filter.GatewayFilterChain
import org.springframework.cloud.gateway.filter.GlobalFilter
import org.springframework.core.Ordered
import org.springframework.stereotype.Component
import org.springframework.web.server.ServerWebExchange
import reactor.core.publisher.Mono

/** Only authenticated support routes may introduce the internal gateway credential. */
@Component
class SupportGatewayHeaderFilter : GlobalFilter, Ordered {
    override fun getOrder(): Int = Ordered.HIGHEST_PRECEDENCE + 1

    override fun filter(exchange: ServerWebExchange, chain: GatewayFilterChain): Mono<Void> {
        val request = exchange.request.mutate().headers { it.remove("X-Support-Gateway-Token") }.build()
        return chain.filter(exchange.mutate().request(request).build())
    }
}
