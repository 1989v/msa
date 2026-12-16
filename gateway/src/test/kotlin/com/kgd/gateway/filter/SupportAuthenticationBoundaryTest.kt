package com.kgd.gateway.filter

import com.kgd.common.security.JwtProperties
import com.kgd.common.security.JwtUtil
import com.kgd.gateway.security.JwtTokenValidator
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.clearMocks
import io.mockk.every
import io.mockk.mockk
import io.mockk.verify
import org.springframework.cloud.gateway.filter.GatewayFilterChain
import org.springframework.data.redis.core.ReactiveRedisTemplate
import org.springframework.http.HttpCookie
import org.springframework.http.HttpHeaders
import org.springframework.http.HttpMethod
import org.springframework.http.HttpStatus
import org.springframework.mock.http.server.reactive.MockServerHttpRequest
import org.springframework.mock.web.server.MockServerWebExchange
import org.springframework.web.server.ServerWebExchange
import reactor.core.publisher.Mono
import java.net.URI

class SupportAuthenticationBoundaryTest : BehaviorSpec({
    val jwt = JwtUtil(JwtProperties(secret = "test-secret-key-must-be-at-least-32-chars-long!!", accessExpiry = 1800))
    val redis = mockk<ReactiveRedisTemplate<String, Any>>()
    val gatewayToken = "g".repeat(32)
    val filter = AuthenticationGatewayFilter(JwtTokenValidator(jwt), redis, "1989v.com,localhost,127.0.0.1", gatewayToken)
    val config = AuthenticationGatewayFilter.Config(requiredRoles = listOf("ROLE_USER"), supportBoundary = true)
    val userToken = jwt.generateAccessToken("7", listOf("ROLE_USER"))
    val adminToken = jwt.generateAccessToken("1", listOf("ROLE_ADMIN"))
    var forwarded: ServerWebExchange? = null
    val chain = GatewayFilterChain { forwarded = it; Mono.empty() }
    beforeEach {
        clearMocks(redis)
        every { redis.hasKey(any<String>()) } returns Mono.just(false)
        forwarded = null
    }
    fun cookieRequest(origin: String?, uri: String = "http://1989v.com/api/v1/support/requests") =
        MockServerWebExchange.from(MockServerHttpRequest.post(uri)
            .header(HttpHeaders.HOST, URI(uri).rawAuthority)
            .cookie(HttpCookie("portal_access_token", userToken))
            .also { if (origin != null) it.header(HttpHeaders.ORIGIN, origin) }.body("{}"))

    Given("strict authentication for private support routes") {
        Then("the HTTPS apex cookie origin works after ingress terminates TLS") {
            filter.apply(config).filter(cookieRequest("https://1989v.com"), chain).block()
            requireNotNull(forwarded).request.headers.getFirst("X-User-Id") shouldBe "7"
            requireNotNull(forwarded).request.headers.getFirst("X-Support-Gateway-Token") shouldBe gatewayToken
        }
        Then("untrusted subdomains, insecure or malformed origins and absent Origin are rejected") {
            listOf(null, "https://blog.1989v.com", "http://1989v.com", "https://1989v.com:444", "https://1989v.com/", "https://1989v.com.evil.test", "null").forEach { origin ->
                val exchange = cookieRequest(origin)
                filter.apply(config).filter(exchange, chain).block()
                exchange.response.statusCode shouldBe HttpStatus.FORBIDDEN
            }
            forwarded shouldBe null
        }
        Then("local cookies require the exact host scheme and port") {
            val exact = cookieRequest("http://localhost:5173", "http://localhost:5173/api/v1/support/requests")
            filter.apply(config).filter(exact, chain).block()
            requireNotNull(forwarded).request.headers.getFirst("X-User-Id") shouldBe "7"
            listOf("http://localhost:5174", "https://localhost:5173", "http://127.0.0.1:5173").forEach { origin ->
                val exchange = cookieRequest(origin, "http://localhost:5173/api/v1/support/requests")
                filter.apply(config).filter(exchange, chain).block()
                exchange.response.statusCode shouldBe HttpStatus.FORBIDDEN
            }
        }
        Then("valid bearer authentication replaces forged identity role IP gateway and worker headers") {
            val exchange = MockServerWebExchange.from(MockServerHttpRequest.post("http://1989v.com/api/v1/support/requests")
                .header(HttpHeaders.AUTHORIZATION, "Bearer $userToken")
                .header("X-User-Id", "999", "888").header("X-User-Roles", "ROLE_ADMIN")
                .header("X-Support-IP-Key", "forged").header("X-Support-Gateway-Token", "forged")
                .header("X-Support-Worker-Token", "forged").body("{}"))
            filter.apply(config).filter(exchange, chain).block()
            val headers = requireNotNull(forwarded).request.headers
            headers["X-User-Id"] shouldBe listOf("7")
            headers["X-User-Roles"] shouldBe listOf("ROLE_USER")
            headers.getFirst("X-Support-IP-Key") shouldBe null
            headers.getFirst("X-Support-Gateway-Token") shouldBe gatewayToken
            headers.getFirst("X-Support-Worker-Token") shouldBe null
        }
        Then("a forwarded URI host cannot turn a cross-port cookie request into same-origin") {
            val exchange = MockServerWebExchange.from(MockServerHttpRequest.post("http://localhost:5173/api/v1/support/requests")
                .header(HttpHeaders.HOST, "localhost:8080").header(HttpHeaders.ORIGIN, "http://localhost:5173")
                .header("Forwarded", "host=localhost:5173;proto=http")
                .cookie(HttpCookie("portal_access_token", userToken)).body("{}"))
            filter.apply(config).filter(exchange, chain).block()
            exchange.response.statusCode shouldBe HttpStatus.FORBIDDEN
            forwarded shouldBe null
        }
        Then("malformed or invalid explicit bearer values never fall back to a valid cookie") {
            listOf("Basic credential", "Bearer malformed", "Bearer ", "Bearer token, token").forEach { header ->
                val exchange = MockServerWebExchange.from(MockServerHttpRequest.post("http://1989v.com/api/v1/support/requests")
                    .header(HttpHeaders.AUTHORIZATION, header).header(HttpHeaders.ORIGIN, "https://1989v.com")
                    .cookie(HttpCookie("portal_access_token", userToken)).body("{}"))
                filter.apply(config).filter(exchange, chain).block()
                exchange.response.statusCode shouldBe HttpStatus.UNAUTHORIZED
            }
            forwarded shouldBe null
            verify(exactly = 0) { redis.hasKey(any<String>()) }
        }
        Then("duplicate authorization and cookie credentials are rejected") {
            val duplicateHeader = MockServerWebExchange.from(MockServerHttpRequest.post("/api/v1/support/requests")
                .header(HttpHeaders.AUTHORIZATION, "Bearer $userToken", "Bearer $adminToken").body("{}"))
            filter.apply(config).filter(duplicateHeader, chain).block()
            duplicateHeader.response.statusCode shouldBe HttpStatus.UNAUTHORIZED
            val duplicateCookie = MockServerWebExchange.from(MockServerHttpRequest.post("/api/v1/support/requests")
                .cookie(HttpCookie("portal_access_token", userToken), HttpCookie("portal_access_token", adminToken)).body("{}"))
            filter.apply(config).filter(duplicateCookie, chain).block()
            duplicateCookie.response.statusCode shouldBe HttpStatus.UNAUTHORIZED
        }
        Then("revocation Redis failures close private reads and writes and admin writes") {
            every { redis.hasKey(any<String>()) } returns Mono.error(IllegalStateException("unavailable"))
            listOf(HttpMethod.GET, HttpMethod.POST).forEach { method ->
                val exchange = MockServerWebExchange.from(MockServerHttpRequest.method(method, "/api/v1/support/requests")
                    .header(HttpHeaders.AUTHORIZATION, "Bearer $userToken").build())
                filter.apply(config).filter(exchange, chain).block()
                exchange.response.statusCode shouldBe HttpStatus.SERVICE_UNAVAILABLE
            }
            val admin = MockServerWebExchange.from(MockServerHttpRequest.put("/api/v1/admin/support/grants/7")
                .header(HttpHeaders.AUTHORIZATION, "Bearer $adminToken").body("{}"))
            filter.apply(config.copy(requiredRoles = listOf("ROLE_ADMIN"))).filter(admin, chain).block()
            admin.response.statusCode shouldBe HttpStatus.SERVICE_UNAVAILABLE
            forwarded shouldBe null
        }
        Then("selected admin routes enforce Host and Origin before auth independent of path spelling") {
            val adminConfig = config.copy(requiredRoles = listOf("ROLE_ADMIN"), supportAdminBoundary = true)
            listOf("/api/v1/%61dmin/support/requests", "/any-selected-route").forEach { path ->
                val wrongHost = MockServerWebExchange.from(MockServerHttpRequest.get(path)
                    .header("Host", "1989v.com").header("Authorization", "Bearer invalid")
                    .header("X-Forwarded-Host", "admin.1989v.com").build())
                filter.apply(adminConfig).filter(wrongHost, chain).block()
                wrongHost.response.statusCode shouldBe HttpStatus.NOT_FOUND
                val wrongOrigin = MockServerWebExchange.from(MockServerHttpRequest.get(path)
                    .header("Host", "admin.1989v.com").header("Origin", "https://1989v.com")
                    .header("Authorization", "Bearer $adminToken").build())
                filter.apply(adminConfig).filter(wrongOrigin, chain).block()
                wrongOrigin.response.statusCode shouldBe HttpStatus.FORBIDDEN
            }
            verify(exactly = 0) { redis.hasKey(any<String>()) }
            forwarded shouldBe null
        }
        Then("missing shared gateway token fails closed even for authenticated reads") {
            val unavailable = AuthenticationGatewayFilter(JwtTokenValidator(jwt), redis, "1989v.com", "")
            val exchange = MockServerWebExchange.from(MockServerHttpRequest.get("/api/v1/support/capabilities")
                .header(HttpHeaders.AUTHORIZATION, "Bearer $userToken").build())
            unavailable.apply(config).filter(exchange, chain).block()
            exchange.response.statusCode shouldBe HttpStatus.SERVICE_UNAVAILABLE
            forwarded shouldBe null
        }
        Then("the global boundary strips supplied gateway tokens from unrelated public routes") {
            val exchange = MockServerWebExchange.from(MockServerHttpRequest.get("/api/v1/concepts")
                .header("X-Support-Gateway-Token", "forged").build())
            SupportGatewayHeaderFilter().filter(exchange, chain).block()
            requireNotNull(forwarded).request.headers.getFirst("X-Support-Gateway-Token") shouldBe null
        }
    }
})
