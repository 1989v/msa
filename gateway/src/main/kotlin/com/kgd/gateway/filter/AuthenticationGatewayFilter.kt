package com.kgd.gateway.filter

import com.kgd.common.security.TokenKeys
import com.kgd.gateway.security.JwtTokenValidator
import io.github.oshai.kotlinlogging.KotlinLogging
import org.springframework.beans.factory.annotation.Value
import org.springframework.cloud.gateway.filter.GatewayFilter
import org.springframework.cloud.gateway.filter.GatewayFilterChain
import org.springframework.cloud.gateway.filter.factory.AbstractGatewayFilterFactory
import org.springframework.data.redis.core.ReactiveRedisTemplate
import org.springframework.http.HttpHeaders
import org.springframework.http.HttpMethod
import org.springframework.http.HttpStatus
import org.springframework.http.server.reactive.ServerHttpRequest
import org.springframework.stereotype.Component
import org.springframework.web.server.ServerWebExchange
import reactor.core.publisher.Mono
import java.net.URI

@Component
class AuthenticationGatewayFilter(
    private val jwtTokenValidator: JwtTokenValidator,
    private val redisTemplate: ReactiveRedisTemplate<String, Any>,
    /**
     * 쿠키로 인증된 쓰기 요청을 받아 줄 출처 — 이 도메인이거나 그 서브도메인(ADR-0101).
     * 쿠키는 자동으로 실리므로 다른 사이트가 만든 요청을 여기서 걸러 CSRF 를 막는다.
     */
    @Value("\${kgd.gateway.auth.trusted-origins:1989v.com,localhost,127.0.0.1}") trustedOrigins: String,
    @Value("\${support.gateway-token:\${SUPPORT_GATEWAY_TOKEN:}}") private val supportGatewayToken: String = "",
) : AbstractGatewayFilterFactory<AuthenticationGatewayFilter.Config>(Config::class.java) {

    data class Config(
        val requiredRoles: List<String> = emptyList(),
        /**
         * false 면 토큰이 없거나 유효하지 않아도 401 대신 **익명으로 통과**시킨다
         * (게스트 허용 엔드포인트에서 로그인 사용자만 식별하려는 용도).
         * 이때 클라이언트가 보낸 신원 헤더는 제거되므로 위조가 불가능하다.
         */
        val required: Boolean = true,
        /** 게임 계정은 인증 실패를 게스트 계정으로 바꾸면 다른 소유자의 기록이 된다. */
        val rejectInvalidCredentials: Boolean = false,
        val sameOriginWrites: Boolean = false,
        val supportBoundary: Boolean = false,
        val supportAdminBoundary: Boolean = false,
    )

    private val log = KotlinLogging.logger {}
    private val trusted = trustedOrigins.split(',').map { it.trim().lowercase() }.filter { it.isNotEmpty() }

    override fun apply(config: Config): GatewayFilter = GatewayFilter { exchange, chain ->
        if (config.supportBoundary) return@GatewayFilter authenticateSupport(exchange, chain, config)
        val request = exchange.request
        val authHeader = request.headers.getFirst(HttpHeaders.AUTHORIZATION)
        // Game writes must not replace explicit malformed credentials with another owner’s cookie.
        val headerToken = jwtTokenValidator.extractFromHeader(authHeader)
        val cookieToken = request.cookies.getFirst(ACCESS_COOKIE)?.value
        val token = if (config.rejectInvalidCredentials && authHeader != null) headerToken
        else headerToken ?: cookieToken?.takeIf { it.isNotBlank() }
        val credentialsProvided = authHeader != null || cookieToken != null

        if (config.sameOriginWrites && request.method !in SAFE_METHODS) {
            val origin = request.headers.origin
            if (origin != null && !sameOrigin(origin, request)) {
                exchange.response.statusCode = HttpStatus.FORBIDDEN
                return@GatewayFilter exchange.response.setComplete()
            }
        }

        fun reject(reason: String, status: HttpStatus = HttpStatus.UNAUTHORIZED): Mono<Void> {
            if (!config.required && !(config.rejectInvalidCredentials && credentialsProvided)) {
                return chain.filter(exchange.mutate().request(asAnonymous(request)).build())
            }
            if (!request.path.value().startsWith("/api/v1/support") && !request.path.value().startsWith("/api/v1/admin/support")) log.warn { "$reason: ${request.uri}" }
            exchange.response.statusCode = status
            return exchange.response.setComplete()
        }

        if (token == null) {
            return@GatewayFilter reject("Missing or invalid Authorization header")
        }
        // 쿠키는 다른 사이트의 요청에도 실린다 — 쿠키로 인증된 쓰기는 우리 도메인에서 온 것만 받는다
        if (headerToken == null && request.method !in SAFE_METHODS && !fromTrustedOrigin(request)) {
            return@GatewayFilter reject("Cookie-authenticated write from untrusted origin", HttpStatus.FORBIDDEN)
        }

        // JWT 블랙리스트 체크 (Fail-Open 정책: Redis 장애 시 허용).
        // 키는 auth 와 같은 것을 봐야 한다 — 여기서 접두사를 직접 적었던 동안
        // auth 는 다른 키에 썼고 로그아웃이 아무것도 무효화하지 못했다.
        redisTemplate.hasKey(TokenKeys.blacklist(token))
            .onErrorReturn(false)
            .flatMap { isBlacklisted ->
                if (isBlacklisted) {
                    reject("Blacklisted token used")
                } else {
                    val claims = jwtTokenValidator.validateAndExtract(token)
                    if (claims == null) {
                        reject("Invalid JWT token")
                    } else {
                        val userId = claims.get("userId", String::class.java) ?: ""
                        if (config.rejectInvalidCredentials && userId.isBlank()) {
                            return@flatMap reject("Missing JWT member identity")
                        }
                        @Suppress("UNCHECKED_CAST")
                        val roles = (claims.get("roles", List::class.java) as? List<*>)
                            ?.map { it.toString() } ?: emptyList()

                        // 역할 기반 접근 제어
                        if (config.requiredRoles.isNotEmpty() &&
                            !hasRequiredRole(roles, config.requiredRoles)
                        ) {
                            if (!request.path.value().startsWith("/api/v1/support") && !request.path.value().startsWith("/api/v1/admin/support")) log.warn { "Insufficient role for ${request.uri}: has=$roles, required=${config.requiredRoles}" }
                            exchange.response.statusCode = HttpStatus.FORBIDDEN
                            return@flatMap exchange.response.setComplete()
                        }

                        val mutatedRequest = request.mutate()
                            .header("X-User-Id", userId)
                            .header("X-User-Roles", roles.joinToString(","))
                            .build()
                        chain.filter(exchange.mutate().request(mutatedRequest).build())
                    }
                }
            }
    }

    private fun authenticateSupport(exchange: ServerWebExchange, chain: GatewayFilterChain, config: Config): Mono<Void> {
        if (config.supportAdminBoundary) {
            SupportAdminBoundaryFilter.rejectInvalidRequest(exchange)?.let { return it }
        }
        val request = exchange.request
        val authorization = request.headers[HttpHeaders.AUTHORIZATION].orEmpty()
        val cookies = request.cookies[ACCESS_COOKIE].orEmpty()
        if (authorization.size > 1 || cookies.size > 1) {
            return SupportWriteErrors.respond(exchange, HttpStatus.UNAUTHORIZED, "SUPPORT_UNAUTHORIZED")
        }
        val bearer = authorization.singleOrNull()?.let {
            Regex("Bearer ([^\\s,]+)", RegexOption.IGNORE_CASE).matchEntire(it)?.groupValues?.get(1)
        }
        // An explicit Authorization value is authoritative, even when malformed.
        val token = if (authorization.isNotEmpty()) bearer else cookies.singleOrNull()?.value?.takeIf(String::isNotBlank)
        val claims = token?.let(jwtTokenValidator::validateAndExtract)
        val userId = runCatching { claims?.get("userId", String::class.java) }.getOrNull()
        if (token == null || claims == null || userId == null ||
            !userId.matches(Regex("[1-9][0-9]*")) || userId.toLongOrNull() == null ||
            claims["type"] != "access" || claims["sub"] != userId ||
            runCatching { claims.expiration }.getOrNull() == null
        ) {
            return SupportWriteErrors.respond(exchange, HttpStatus.UNAUTHORIZED, "SUPPORT_UNAUTHORIZED")
        }
        val rawRoles = claims["roles"]
        if (rawRoles !is List<*> || rawRoles.any { it !is String || it !in SUPPORT_ROLES }) {
            return SupportWriteErrors.respond(exchange, HttpStatus.UNAUTHORIZED, "SUPPORT_UNAUTHORIZED")
        }
        val roles = rawRoles.filterIsInstance<String>()
        if (config.requiredRoles.isNotEmpty() && !hasRequiredRole(roles, config.requiredRoles)) {
            return SupportWriteErrors.respond(exchange, HttpStatus.FORBIDDEN, "SUPPORT_FORBIDDEN")
        }
        val write = request.method !in SAFE_METHODS
        val cookieOriginAllowed = if (config.supportAdminBoundary || SupportAdminBoundaryFilter.isAdminSupport(request.path.value())) {
            SupportAdminBoundaryFilter.allowsOrigin(request.headers[HttpHeaders.ORIGIN].orEmpty())
        } else supportCookieOrigin(request)
        if (write && bearer == null && !cookieOriginAllowed) {
            return SupportWriteErrors.respond(exchange, HttpStatus.FORBIDDEN, "SUPPORT_FORBIDDEN")
        }
        if (supportGatewayToken.length < 32) {
            return SupportWriteErrors.respond(exchange, HttpStatus.SERVICE_UNAVAILABLE, "SUPPORT_UNAVAILABLE")
        }
        return redisTemplate.hasKey(TokenKeys.blacklist(token))
            .map { it to true }
            .defaultIfEmpty(false to false)
            .onErrorReturn(false to false)
            .flatMap { (revoked, available) ->
                when {
                    !available -> SupportWriteErrors.respond(exchange, HttpStatus.SERVICE_UNAVAILABLE, "SUPPORT_UNAVAILABLE")
                    revoked -> SupportWriteErrors.respond(exchange, HttpStatus.UNAUTHORIZED, "SUPPORT_UNAUTHORIZED")
                    else -> {
                        val authenticated = request.mutate().headers {
                            it.set("X-User-Id", userId)
                            it.remove("X-User-Roles")
                            if (roles.isNotEmpty()) it.set("X-User-Roles", roles.joinToString(","))
                            it.remove("X-Support-IP-Key")
                            it.remove("X-Support-Worker-Token")
                            it.set("X-Support-Gateway-Token", supportGatewayToken)
                        }.build()
                        chain.filter(exchange.mutate().request(authenticated).build())
                    }
                }
            }
    }

    private fun supportCookieOrigin(request: ServerHttpRequest): Boolean = runCatching {
        val origins = request.headers[HttpHeaders.ORIGIN].orEmpty()
        if (origins.size != 1) return@runCatching false
        val source = URI(origins.single())
        // Native forwarding may rewrite the URI host. Browsers cannot forge the original Host header.
        val hosts = request.headers[HttpHeaders.HOST].orEmpty()
        if (hosts.size != 1) return@runCatching false
        val target = URI("${request.uri.scheme}://${hosts.single()}")
        if (target.userInfo != null || target.rawQuery != null || target.rawFragment != null || !target.rawPath.isNullOrEmpty()) {
            return@runCatching false
        }
        if (source.userInfo != null || source.rawQuery != null || source.rawFragment != null || !source.rawPath.isNullOrEmpty()) {
            return@runCatching false
        }
        fun port(uri: URI): Int = if (uri.port >= 0) uri.port else if (uri.scheme == "https") 443 else 80
        if (target.host == "1989v.com") {
            source.scheme == "https" && source.host == "1989v.com" && port(source) == 443 && target.port in setOf(-1, 443)
        } else {
            target.host in setOf("localhost", "127.0.0.1", "[::1]") &&
                source.host == target.host && source.scheme == target.scheme && port(source) == port(target)
        }
    }.getOrDefault(false)

    /** Origin 이 없으면 Referer 를 본다. 둘 다 없으면 브라우저가 보낸 쓰기가 아니라고 보고 거절한다 */
    private fun fromTrustedOrigin(request: ServerHttpRequest): Boolean {
        val source = request.headers.origin ?: request.headers.getFirst(HttpHeaders.REFERER) ?: return false
        val host = runCatching { URI(source).host }.getOrNull()?.lowercase() ?: return false
        return trusted.any { host == it || host.endsWith(".$it") }
    }

    /** 클라이언트가 직접 넣은 신원 헤더를 제거 — 익명 통과 시 X-User-Id 위조 방지 */
    private fun asAnonymous(request: ServerHttpRequest): ServerHttpRequest =
        request.mutate()
            .headers { it.remove("X-User-Id"); it.remove("X-User-Roles") }
            .build()

    private fun hasRequiredRole(userRoles: List<String>, requiredRoles: List<String>): Boolean {
        // ROLE_ADMIN은 모든 역할을 포함
        if (userRoles.contains("ROLE_ADMIN")) return true
        return userRoles.any { it in requiredRoles }
    }

    companion object {
        const val ACCESS_COOKIE = "portal_access_token"
        private val SUPPORT_ROLES = setOf("ROLE_USER", "ROLE_SELLER", "ROLE_ADMIN")
        private val SAFE_METHODS = setOf(HttpMethod.GET, HttpMethod.HEAD, HttpMethod.OPTIONS)
    }

    private fun sameOrigin(origin: String, request: ServerHttpRequest): Boolean = runCatching {
        val target = request.uri
        val source = URI(origin)
        fun port(uri: URI): Int = if (uri.port != -1) uri.port else if (uri.scheme == "https") 443 else 80
        // ingress terminates TLS; forwarded scheme changes neither the host nor the allowed origin.
        val scheme = request.headers.getFirst("X-Forwarded-Proto")
            ?.takeIf { it == "https" || it == "http" } ?: target.scheme
        val targetPort = if (target.port != -1) target.port else if (scheme == "https") 443 else 80
        source.userInfo == null && source.rawQuery == null && source.rawFragment == null &&
            source.rawPath.isNullOrEmpty() && source.host != null &&
            source.scheme.equals(scheme, ignoreCase = true) &&
            source.host.equals(target.host, ignoreCase = true) && port(source) == targetPort
    }.getOrDefault(false)
}
