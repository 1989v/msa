package com.kgd.gateway.filter

import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import org.springframework.http.HttpMethod
import org.springframework.http.HttpStatus
import org.springframework.mock.http.server.reactive.MockServerHttpRequest
import org.springframework.mock.web.server.MockServerWebExchange
import org.springframework.web.server.WebFilterChain
import reactor.core.publisher.Mono

class SupportAdminBoundaryFilterTest : BehaviorSpec({
    val filter = SupportAdminBoundaryFilter()
    var reached = false
    val chain = WebFilterChain { reached = true; Mono.empty() }
    beforeEach { reached = false }

    Given("the raw Host boundary before auth and CORS") {
        Then("absent malformed duplicate and noncanonical Hosts fail closed for all admin methods") {
            val hosts = listOf(emptyList(), listOf(""), listOf("1989v.com"), listOf("admin.1989v.com:80"),
                listOf("admin.1989v.com."), listOf("ADMIN.1989v.com"), listOf("admin.1989v.com/path"),
                listOf("user@admin.1989v.com"), listOf("admin.1989v.com,1989v.com"),
                listOf("admin.1989v.com", "admin.1989v.com"))
            listOf(HttpMethod.GET, HttpMethod.POST, HttpMethod.PUT, HttpMethod.DELETE, HttpMethod.OPTIONS).forEach { method ->
                hosts.forEach { values ->
                    val exchange = MockServerWebExchange.from(MockServerHttpRequest.method(method,
                        "https://admin.1989v.com/api/v1/admin/support/requests")
                        .headers(org.springframework.http.HttpHeaders().apply { if (values.isNotEmpty()) addAll("Host", values) })
                        .header("Forwarded", "host=admin.1989v.com;proto=https")
                        .header("X-Forwarded-Host", "admin.1989v.com").build())
                    filter.filter(exchange, chain).block()
                    exchange.response.statusCode shouldBe HttpStatus.NOT_FOUND
                    reached shouldBe false
                }
            }
        }
        Then("encoded and matrix path spellings retain the early host boundary") {
            listOf("/api/v1/%61dmin/support/requests", "/api/v1/admin;v=1/support/requests",
                "/api/v1/admin/support;v=1/requests", "/api/v1/admin%2Fsupport/requests").forEach { path ->
                val exchange = MockServerWebExchange.from(MockServerHttpRequest.method(HttpMethod.GET, java.net.URI.create(path)).header("Host", "1989v.com").build())
                filter.filter(exchange, chain).block()
                exchange.response.statusCode shouldBe HttpStatus.NOT_FOUND
                exchange.response.headers.cacheControl shouldBe "no-store, private"
                exchange.response.headers.getFirst("Pragma") shouldBe "no-cache"
                reached shouldBe false
            }
        }
        Then("only exact Host values reach subsequent auth regardless of a forwarded URI") {
            listOf("admin.1989v.com", "admin.1989v.com:443").forEach { host ->
                val exchange = MockServerWebExchange.from(MockServerHttpRequest.get("http://1989v.com/api/v1/admin/support")
                    .header("Host", host).build())
                filter.filter(exchange, chain).block()
                reached shouldBe true
            }
        }
        Then("duplicate Origins do not reach CORS even when each value names admin") {
            val exchange = MockServerWebExchange.from(MockServerHttpRequest.get("/api/v1/admin/support/requests")
                .header("Host", "admin.1989v.com")
                .header("Origin", "https://admin.1989v.com", "https://admin.1989v.com").build())
            filter.filter(exchange, chain).block()
            exchange.response.statusCode shouldBe HttpStatus.FORBIDDEN
            reached shouldBe false
        }
        Then("owner-private and unrelated paths retain their existing behavior") {
            listOf("/api/v1/support/requests", "/api/v1/admin/support-other", "/api/v1/admin/products").forEach { path ->
                filter.filter(MockServerWebExchange.from(MockServerHttpRequest.get(path).build()), chain).block()
                reached shouldBe true
            }
        }
    }
})
