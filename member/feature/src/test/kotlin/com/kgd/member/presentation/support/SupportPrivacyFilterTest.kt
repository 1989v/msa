package com.kgd.member.presentation.support

import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import org.springframework.mock.web.MockFilterChain
import org.springframework.mock.web.MockHttpServletRequest
import org.springframework.mock.web.MockHttpServletResponse

class SupportPrivacyFilterTest : BehaviorSpec({
    val token = "g".repeat(32)
    fun request(path: String, method: String = "GET", body: String? = null, secret: String? = token, filterSecret: String = token, duplicate: Boolean = false): Int {
        val request = MockHttpServletRequest(method, path)
        secret?.let { request.addHeader("X-Support-Gateway-Token", it) }
        if (duplicate) request.addHeader("X-Support-Gateway-Token", token)
        body?.let {
            request.contentType = "application/json"
            request.setContent(it.toByteArray(Charsets.UTF_8))
        }
        val response = MockHttpServletResponse()
        SupportPrivacyFilter(filterSecret).doFilter(request, response, MockFilterChain())
        return response.status
    }
    Given("support's private service boundary") {
        Then("all public and admin reads and writes require a configured singular gateway credential") {
            listOf("/api/v1/support/requests", "/api/v1/support/capabilities", "/api/v1/support/grants", "/api/v1/admin/support/requests").forEach { path ->
                request(path, secret = null) shouldBe 403
                request(path, secret = "bad") shouldBe 403
                request(path, filterSecret = "") shouldBe 403
                request(path, duplicate = true) shouldBe 403
                request(path) shouldBe 200
            }
        }
        Then("encoded and matrix path variants cannot bypass authentication") {
            listOf("/api/v1/%73upport/requests", "/api/v1/support;session=x/requests", "/api/v1/admin/%73upport/requests").forEach {
                request(it, secret = null) shouldBe 403
                request(it) shouldBe 400
            }
        }
        Then("claim accepts the real worker's empty object without the gateway credential") {
            request("/internal/support/jobs/claim", "POST", "{}", secret = null) shouldBe 200
            request("/internal/support/jobs/claim", "POST", secret = null) shouldBe 200
            request("/internal/support/jobs/claim", "POST", "{\"extra\":true}", secret = null) shouldBe 400
        }
        Then("strict input rejects duplicates, unknown properties, coercion and trailing JSON") {
            val base = "\"service\":\"portal\",\"page\":\"home\",\"category\":\"BUG\",\"problem\":\"OTHER\""
            listOf("{$base,\"title\":\"first\",\"title\":\"second\"}", "{$base,\"attachments\":[]}", "{$base,\"title\":123}", "{$base,\"body\":true}", "{$base} {}", "[]").forEach {
                request("/api/v1/support/requests", "POST", it) shouldBe 400
            }
            request("/api/v1/support/requests", "POST", "{$base,\"title\":\"valid\",\"body\":\"description\"}") shouldBe 200
        }
        Then("grant changes require both explicit JSON booleans") {
            val path = "/api/v1/admin/support/accounts/${"a".repeat(64)}/grants"
            listOf("{}", "{\"autoFix\":true}", "{\"attachments\":false}", "{\"attachments\":false,\"autoFix\":\"true\"}", "{\"attachments\":false,\"autoFix\":null}").forEach {
                request(path, "PUT", it) shouldBe 400
            }
            request(path, "PUT", "{\"attachments\":false,\"autoFix\":true}") shouldBe 200
        }
        Then("worker results require exact primitive types and no extra payload") {
            val path = "/internal/support/jobs/123/result"
            listOf("{}", "{\"leaseToken\":1,\"code\":\"NOTIFY_OPERATOR\"}", "{\"leaseToken\":\"x\",\"code\":\"NOTIFY_OPERATOR\",\"retry\":1}").forEach {
                request(path, "POST", it, secret = null) shouldBe 400
            }
            request(path, "POST", "{\"leaseToken\":\"x\",\"code\":\"NOTIFY_OPERATOR\",\"retry\":false}", secret = null) shouldBe 200
        }
    }
})
