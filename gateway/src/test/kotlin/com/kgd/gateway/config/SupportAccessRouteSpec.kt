package com.kgd.gateway.config

import com.kgd.common.security.JwtUtil
import com.kgd.gateway.filter.SupportWriteAttemptStore
import io.jsonwebtoken.Jwts
import io.jsonwebtoken.security.Keys
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.extensions.spring.SpringExtension
import io.kotest.matchers.shouldBe
import io.mockk.every
import io.mockk.mockk
import org.springframework.beans.factory.annotation.Autowired
import org.springframework.boot.test.context.SpringBootTest
import org.springframework.boot.test.context.TestConfiguration
import org.springframework.cloud.gateway.filter.GatewayFilterChain
import org.springframework.cloud.gateway.filter.GlobalFilter
import org.springframework.cloud.gateway.route.Route
import org.springframework.cloud.gateway.support.ServerWebExchangeUtils.GATEWAY_ROUTE_ATTR
import org.springframework.context.annotation.Bean
import org.springframework.context.annotation.Primary
import org.springframework.core.Ordered
import org.springframework.core.env.Environment
import org.springframework.data.redis.core.ReactiveRedisTemplate
import org.springframework.http.HttpMethod
import org.springframework.http.HttpStatus
import org.springframework.test.web.reactive.server.WebTestClient
import org.springframework.web.server.ServerWebExchange
import reactor.core.publisher.Mono
import java.util.Date
import java.util.concurrent.CopyOnWriteArrayList

@SpringBootTest(
    webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
    properties = [
        "jwt.secret=support-access-test-secret-at-least-32-characters",
        "support.gateway-token=support-gateway-test-secret-at-least-32-characters",
        "support.ip-secret=support-ip-test-secret-at-least-32-characters",
    ],
)
class SupportAccessRouteSpec(
    @Autowired private val env: Environment,
    @Autowired private val jwtUtil: JwtUtil,
    @Autowired private val redis: ReactiveRedisTemplate<String, Any>,
) : BehaviorSpec({
    val client = WebTestClient.bindToServer()
        .baseUrl("http://localhost:${env.getRequiredProperty("local.server.port")}").build()
    val roleless = jwtUtil.generateAccessToken("7", emptyList())
    jwtUtil.parseToken(roleless)["roles"] shouldBe emptyList<String>()
    val admin = jwtUtil.generateAccessToken("1", listOf("ROLE_ADMIN"))

    fun signed(overrides: Map<String, Any?> = emptyMap(), omit: Set<String> = emptySet()): String {
        val claims = mutableMapOf<String, Any?>(
            "sub" to "7", "userId" to "7", "type" to "access", "roles" to emptyList<String>(),
            "exp" to Date(System.currentTimeMillis() + 60_000),
        )
        claims.putAll(overrides)
        omit.forEach(claims::remove)
        return Jwts.builder().claims(claims).signWith(Keys.hmacShaKeyFor(
            "support-access-test-secret-at-least-32-characters".toByteArray(),
        )).compact()
    }

    fun status(path: String, token: String? = roleless, method: HttpMethod = HttpMethod.GET): Int =
        client.method(method).uri(path).apply { token?.let { header("Authorization", "Bearer $it") } }
            .header("Host", if (path.startsWith("/api/v1/admin/support")) "admin.1989v.com" else "1989v.com")
            .header("X-User-Id", "999").header("X-User-Roles", "ROLE_ADMIN")
            .header("Content-Type", "application/json").bodyValue("{}")
            .exchange().returnResult(String::class.java).status.value()

    beforeEach {
        every { redis.hasKey(any<String>()) } returns Mono.just(false)
        Boundary.received.clear()
    }

    Given("support access with real signed JWTs") {
        Then("explicit empty roles reach capabilities, owner requests and submission without elevated headers") {
            listOf(
                HttpMethod.GET to "/api/v1/support/capabilities",
                HttpMethod.GET to "/api/v1/support/requests",
                HttpMethod.POST to "/api/v1/support/requests",
            ).forEach { (method, path) ->
                status(path, method = method) shouldBe 204
                Boundary.received.last().let { received ->
                    received.id shouldBe "7"
                    received.roles shouldBe null
                }
            }
        }
        Then("the prior user-role boundary reproduces the 403 and stays restricted outside support") {
            status("/api/members/me") shouldBe 403
            status("/api/v1/admin/support/requests") shouldBe 403
            status("/api/members/stats/count") shouldBe 403
            Boundary.received.size shouldBe 0
        }
        Then("only explicit normal roles are accepted and admin needs its signed role") {
            listOf("ROLE_USER", "ROLE_SELLER", "ROLE_ADMIN").forEach {
                status("/api/v1/support/capabilities", jwtUtil.generateAccessToken("7", listOf(it))) shouldBe 204
            }
            status("/api/v1/admin/support/requests", admin) shouldBe 204
            Boundary.received.last().roles shouldBe "ROLE_ADMIN"
        }
        Then("refresh, malformed identity, missing expiration and malformed roles fail closed") {
            val invalid = listOf(
                jwtUtil.generateRefreshToken("7"), "invalid", signed(mapOf("type" to "refresh")),
                signed(mapOf("sub" to "8")), signed(omit = setOf("sub")), signed(mapOf("userId" to "0", "sub" to "0")),
                signed(mapOf("userId" to "-1", "sub" to "-1")),
                signed(mapOf("userId" to "9223372036854775808", "sub" to "9223372036854775808")),
                signed(mapOf("userId" to 7)), signed(mapOf("roles" to "ROLE_ADMIN")),
                signed(mapOf("roles" to listOf("UNKNOWN"))), signed(mapOf("roles" to listOf(1))),
                signed(mapOf("roles" to listOf(null))), signed(omit = setOf("roles")),
                signed(omit = setOf("exp")), signed(omit = setOf("type")),
                signed(mapOf("exp" to Date(1000))),
                roleless.dropLast(12) + "aaaaaaaaaaaa",
            )
            invalid.forEach { token ->
                status("/api/v1/support/capabilities", token) shouldBe 401
                status("/api/v1/admin/support/requests", token) shouldBe 401
            }
            status("/api/v1/support/capabilities", null) shouldBe 401
            Boundary.received.size shouldBe 0
        }
        Then("revoked tokens and an unavailable revocation store are denied") {
            every { redis.hasKey(any<String>()) } returns Mono.just(true)
            client.get().uri("/api/v1/admin/support/requests").header("Host", "admin.1989v.com")
                .cookie("portal_access_token", admin).exchange().expectStatus().isUnauthorized
            status("/api/v1/support/capabilities") shouldBe 401
            every { redis.hasKey(any<String>()) } returns Mono.error(IllegalStateException("offline"))
            client.get().uri("/api/v1/admin/support/requests").header("Host", "admin.1989v.com")
                .cookie("portal_access_token", admin).exchange().expectStatus().isEqualTo(503)
            status("/api/v1/support/capabilities") shouldBe 503
            status("/api/v1/admin/support/requests", admin) shouldBe 503
            every { redis.hasKey(any<String>()) } returns Mono.empty()
            status("/api/v1/support/capabilities") shouldBe 503
            Boundary.received.size shouldBe 0
        }
        Then("admin cookies support reads replies and grants only on the protected host") {
            listOf(
                HttpMethod.GET to "/api/v1/admin/support/requests",
                HttpMethod.POST to "/api/v1/admin/support/requests/ticket/reply",
                HttpMethod.PUT to "/api/v1/admin/support/grants/7",
            ).forEach { (method, path) ->
                client.method(method).uri(path).header("Host", "admin.1989v.com")
                    .cookie("portal_access_token", admin).header("Origin", "https://admin.1989v.com")
                    .header("Content-Type", "application/json").bodyValue("{}")
                    .exchange().expectStatus().isNoContent
                Boundary.received.last().roles shouldBe "ROLE_ADMIN"
                client.method(method).uri(path).header("Host", "admin.1989v.com")
                    .cookie("portal_access_token", roleless).header("Origin", "https://admin.1989v.com")
                    .exchange().expectStatus().isForbidden
            }
            client.get().uri("/api/v1/admin/support/requests").header("Host", "admin.1989v.com:443")
                .cookie("portal_access_token", admin).exchange().expectStatus().isNoContent
        }
        Then("admin routes reject apex and forwarded host spoofs before authentication") {
            listOf(HttpMethod.GET, HttpMethod.POST, HttpMethod.PUT).forEach { method ->
                listOf("1989v.com", "rt.1989v.com", "localhost", "admin.1989v.com:444").forEach { host ->
                    listOf(false, true).forEach { cookie ->
                        client.method(method).uri("/api/v1/admin/support/requests")
                            .header("Host", host).header("X-Forwarded-Host", "admin.1989v.com")
                            .header("Forwarded", "host=admin.1989v.com;proto=https")
                            .apply { if (cookie) cookie("portal_access_token", admin) else header("Authorization", "Bearer $admin") }
                            .exchange().expectStatus().isNotFound
                    }
                }
            }
            Boundary.received.size shouldBe 0
        }
        Then("admin Origin is exact for cookies and cross-origin reads and preflights stay closed") {
            listOf(null, "https://1989v.com", "https://blog.1989v.com", "http://admin.1989v.com",
                "https://admin.1989v.com:443", "https://admin.1989v.com/", "null").forEach { origin ->
                listOf(HttpMethod.POST, HttpMethod.PUT).forEach { method ->
                    client.method(method).uri("/api/v1/admin/support/grants/7").header("Host", "admin.1989v.com")
                        .cookie("portal_access_token", admin).apply { origin?.let { header("Origin", it) } }
                        .exchange().expectStatus().isForbidden
                }
                if (origin != null) listOf(HttpMethod.GET, HttpMethod.OPTIONS).forEach { method ->
                    client.method(method).uri("/api/v1/admin/support/requests").header("Host", "admin.1989v.com")
                        .header("Authorization", "Bearer $admin").header("Origin", origin)
                        .header("Access-Control-Request-Method", "GET").exchange()
                        .expectStatus().isForbidden.expectHeader().doesNotExist("Access-Control-Allow-Origin")
                }
            }
            Boundary.received.size shouldBe 0
        }
        Then("cookie writes retain CSRF protection and malformed bearer never falls back to a cookie") {
            client.get().uri("/api/v1/support/capabilities").cookie("portal_access_token", roleless)
                .exchange().expectStatus().isNoContent
            client.get().uri("/api/v1/support/requests").cookie("portal_access_token", roleless)
                .exchange().expectStatus().isNoContent
            client.post().uri("/api/v1/support/requests").cookie("portal_access_token", roleless)
                .exchange().expectStatus().isForbidden
            client.post().uri("/api/v1/support/requests").cookie("portal_access_token", roleless)
                .header("Origin", "http://localhost:${env.getRequiredProperty("local.server.port")}")
                .header("Content-Type", "application/json").bodyValue("{}").exchange().expectStatus().isNoContent
            client.get().uri("/api/v1/support/capabilities").cookie("portal_access_token", roleless)
                .header("Authorization", "Basic bad").exchange().expectStatus().isUnauthorized
        }
    }
}) {
    override fun extensions() = listOf(SpringExtension)

    @TestConfiguration
    class Boundary {
        data class Received(val id: String?, val roles: String?)
        companion object { val received = CopyOnWriteArrayList<Received>() }

        @Bean
        @Primary
        fun supportTestRedis(): ReactiveRedisTemplate<String, Any> = mockk()

        @Bean
        @Primary
        fun supportTestAttempts(): SupportWriteAttemptStore = mockk<SupportWriteAttemptStore>().also {
            every { it.account(any(), any()) } returns Mono.just(SupportWriteAttemptStore.Decision())
            every { it.ip(any()) } returns Mono.just(SupportWriteAttemptStore.Decision())
        }

        @Bean
        fun supportUpstream(): GlobalFilter = object : GlobalFilter, Ordered {
            override fun getOrder() = Ordered.LOWEST_PRECEDENCE - 1
            override fun filter(exchange: ServerWebExchange, chain: GatewayFilterChain): Mono<Void> {
                if (exchange.getAttribute<Route>(GATEWAY_ROUTE_ATTR)?.id !in setOf("support-private", "support-admin")) {
                    return chain.filter(exchange)
                }
                received += Received(exchange.request.headers.getFirst("X-User-Id"), exchange.request.headers.getFirst("X-User-Roles"))
                exchange.response.statusCode = HttpStatus.NO_CONTENT
                return exchange.response.setComplete()
            }
        }
    }
}
