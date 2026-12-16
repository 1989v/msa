package com.kgd.member.presentation.support

import com.kgd.member.application.support.port.SupportOwnerKeyPort
import com.kgd.member.application.support.port.SupportRepositoryPort
import com.kgd.member.application.support.service.SupportService
import com.kgd.member.application.support.usecase.SupportUseCase
import com.kgd.member.domain.support.SupportCategory
import com.kgd.member.domain.support.SupportClaim
import com.kgd.member.domain.support.SupportLimitException
import com.kgd.member.domain.support.SupportProblem
import com.kgd.member.domain.support.SupportStatus
import com.kgd.member.domain.support.SupportSubmission
import com.kgd.member.domain.support.SupportText
import com.kgd.member.domain.support.SupportTicket
import com.kgd.member.presentation.support.controller.SupportController
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.every
import io.mockk.mockk
import io.mockk.verify
import org.springframework.http.MediaType
import org.springframework.http.converter.json.JacksonJsonHttpMessageConverter
import org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get
import org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post
import org.springframework.test.web.servlet.setup.MockMvcBuilders
import tools.jackson.databind.json.JsonMapper
import tools.jackson.module.kotlin.KotlinModule
import java.time.Instant
import java.util.UUID

class SupportControllerTest :
    BehaviorSpec({
        val support = mockk<SupportUseCase>()
        val keys = mockk<SupportOwnerKeyPort>()
        val owner = "a".repeat(64)
        val workerToken = "s".repeat(32)
        val ticketId = UUID.randomUUID().toString()
        val ticket =
            SupportTicket(
                ticketId,
                owner,
                SupportSubmission("portal", "home", SupportCategory.BUG, SupportProblem.NOT_LOADING),
                SupportStatus.OPEN,
                Instant.now(),
                analysis = "REVIEW_REQUIRED",
                title = "저장한 문의 제목",
                body = "저장한 문의 내용은 작업자에게 전달하지 않습니다",
                hasScreenshot = true,
            )
        val mapper = JsonMapper.builder().addModule(KotlinModule.Builder().build()).build()
        val mvc =
            MockMvcBuilders
                .standaloneSetup(SupportController(support, workerToken))
                .defaultRequest<org.springframework.test.web.servlet.setup.StandaloneMockMvcBuilder>(get("/").header("X-Support-Gateway-Token", "g".repeat(32)))
                .setMessageConverters(JacksonJsonHttpMessageConverter(mapper))
                .addFilters<org.springframework.test.web.servlet.setup.StandaloneMockMvcBuilder>(SupportPrivacyFilter("g".repeat(32)))
                .build()
        beforeEach {
            every { keys.keyFor(1) } returns owner
            every { support.ownerKey(1) } answers { keys.keyFor(1) }
        }
        val textRepository = mockk<SupportRepositoryPort>(relaxed = true)

        fun textMvc(enabled: Boolean = true) =
            MockMvcBuilders
                .standaloneSetup(SupportController(SupportService(textRepository, enabled, keys, mockk(), com.kgd.member.infrastructure.support.SupportScreenshotAdapter()), workerToken))
                .defaultRequest<org.springframework.test.web.servlet.setup.StandaloneMockMvcBuilder>(get("/").header("X-Support-Gateway-Token", "g".repeat(32)))
                .setMessageConverters(JacksonJsonHttpMessageConverter(mapper))
                .addFilters<org.springframework.test.web.servlet.setup.StandaloneMockMvcBuilder>(SupportPrivacyFilter("g".repeat(32)))
                .build()

        fun textRequest(
            title: String?,
            body: String?,
        ) = post("/api/v1/support/requests")
            .header("X-User-Id", "1")
            .header("X-Support-IP-Key", "b".repeat(64))
            .contentType(MediaType.APPLICATION_JSON)
            .content(
                mapper.writeValueAsString(
                    mapOf(
                        "service" to "portal",
                        "page" to "home",
                        "category" to "BUG",
                        "problem" to "NOT_LOADING",
                        "title" to title,
                        "body" to body,
                    ),
                ),
            )
        Given("checked text HTTP capability") {
            Then("authenticated capability reflects the enabled and disabled configuration without personal data") {
                val enabled = textMvc().perform(get("/api/v1/support/capabilities").header("X-User-Id", "1")).andReturn().response
                enabled.status shouldBe 200
                enabled.contentAsString.contains("\"textEnabled\":true") shouldBe true
                enabled.contentAsString.contains(owner) shouldBe false
                val disabled = textMvc(false).perform(get("/api/v1/support/capabilities").header("X-User-Id", "1")).andReturn().response
                disabled.contentAsString.contains("\"textEnabled\":false") shouldBe true
            }
            Then("personal data is rejected before storage with a safe specific 400") {
                val response = textMvc().perform(textRequest("문의 제목입니다", "문의 내용입니다 test@example.test")).andReturn().response
                response.status shouldBe 400
                response.contentAsString.contains("SUPPORT_PERSONAL_DATA") shouldBe true
                response.contentAsString.contains("test@example.test") shouldBe false
                verify(exactly = 0) { textRepository.submit(any(), any(), any(), any(), any()) }
            }
            Then("disabled text returns a specific error and missing enabled text returns 400") {
                val disabled = textMvc(false).perform(textRequest("문의 제목입니다", "첫 화면에서 버튼이 작동하지 않습니다")).andReturn().response
                disabled.status shouldBe 400
                disabled.contentAsString.contains("SUPPORT_TEXT_DISABLED") shouldBe true
                textMvc()
                    .perform(textRequest(null, null))
                    .andReturn()
                    .response.status shouldBe 400
            }
            Then("the JSON payload limit accepts maximum Unicode text and the public response includes it") {
                every { textRepository.submit(any(), any(), any(), any(), any()) } answers {
                    val text = arg<SupportText>(3)
                    ticket.copy(title = text.title, body = text.body)
                }
                val response = textMvc().perform(textRequest("😀".repeat(80), "😀".repeat(2000))).andReturn().response
                response.status shouldBe 200
                val data = mapper.readTree(response.contentAsString).get("data")
                data.get("title").asString().codePointCount(0, 160) shouldBe 80
                data.get("body").asString().codePointCount(0, 4000) shouldBe 2000
            }
            Then("the admin API can independently enable attachments") {
                val response =
                    textMvc()
                        .perform(
                            org.springframework.test.web.servlet.request.MockMvcRequestBuilders
                                .put("/api/v1/admin/support/accounts/$owner/grants")
                                .header("X-User-Id", "1").header("X-User-Roles", "ROLE_ADMIN")
                                .contentType(MediaType.APPLICATION_JSON)
                                .content("""{"attachments":true,"autoFix":false}"""),
                        ).andReturn()
                        .response
                response.status shouldBe 200
                verify { textRepository.setGrants(owner, com.kgd.member.domain.support.SupportGrants(true, false)) }
            }
        }
        Given("effective capability tiers") {
            Then("capabilities use persisted auto-fix grants or authenticated admin roles") {
                every { textRepository.grants(owner) } returns com.kgd.member.domain.support.SupportGrants()
                val normal = mapper.readTree(textMvc().perform(get("/api/v1/support/capabilities").header("X-User-Id", "1")).andReturn().response.contentAsString).get("data")
                normal.get("limits").get("BUG").get("bodyMax").asInt() shouldBe 2000
                normal.get("writeLimits").get("minute").asInt() shouldBe 1
                every { textRepository.grants(owner) } returns com.kgd.member.domain.support.SupportGrants(autoFix = true)
                val trusted = mapper.readTree(textMvc().perform(get("/api/v1/support/capabilities").header("X-User-Id", "1")).andReturn().response.contentAsString).get("data")
                trusted.get("limits").get("IMPROVEMENT").get("bodyMax").asInt() shouldBe 5000
                trusted.get("writeLimits").get("day").asInt() shouldBe 30
                val admin = mapper.readTree(textMvc().perform(get("/api/v1/support/capabilities").header("X-User-Id", "1").header("X-User-Roles", "ROLE_ADMIN")).andReturn().response.contentAsString).get("data")
                admin.get("writeLimits").get("day").asInt() shouldBe 50
            }
        }
        Given("private support HTTP boundary") {
            Then("the public response omits owner and analysis and prevents caching") {
                every { support.detail(ticketId, owner, owner) } returns ticket
                val result = mvc.perform(get("/api/v1/support/requests/$ticketId").header("X-User-Id", "1")).andReturn().response
                result.status shouldBe 200
                result.getHeader("Cache-Control") shouldBe "no-store, private"
                result.contentAsString.contains("ownerKey") shouldBe false
                result.contentAsString.contains("analysis") shouldBe false
            }
            Then("admin operations reject non-admin and malformed role headers") {
                listOf("ROLE_USER", "ROLE_ADMIN,garbage", "ROLE_ADMIN ").forEach { roles ->
                    mvc
                        .perform(
                            get("/api/v1/admin/support/requests").header("X-User-Id", "1").header("X-User-Roles", roles),
                        ).andReturn()
                        .response.status shouldBe
                        403
                }
            }
            Then("unknown JSON fields are rejected without returning their values") {
                val result =
                    mvc
                        .perform(
                            post(
                                "/api/v1/support/requests",
                            ).header(
                                "X-User-Id",
                                "1",
                            ).header(
                                "X-Support-IP-Key",
                                "b".repeat(64),
                            ).contentType(
                                MediaType.APPLICATION_JSON,
                            ).content(
                                """
                                {"service":"portal","page":"home","category":"BUG",
                                "problem":"NOT_LOADING","email":"secret@example.test"}
                                """.trimIndent(),
                            ),
                        ).andReturn()
                        .response
                result.status shouldBe 400
                result.contentAsString.contains("secret") shouldBe false
            }
            Then("worker authentication is separate and worker payload contains no owner key") {
                mvc
                    .perform(post("/internal/support/jobs/claim").header("X-Support-Worker-Token", "bad"))
                    .andReturn()
                    .response.status shouldBe
                    403
                every { support.claim() } returns SupportClaim(ticket, UUID.randomUUID().toString(), false)
                val response =
                    mvc
                        .perform(
                            post("/internal/support/jobs/claim").header("X-Support-Worker-Token", workerToken),
                        ).andReturn()
                        .response
                response.status shouldBe 200
                response.contentAsString.contains(owner) shouldBe false
                response.contentAsString.contains("ownerKey") shouldBe false
                response.contentAsString.contains("저장한 문의 제목") shouldBe false
                response.contentAsString.contains("저장한 문의 내용") shouldBe false
                response.contentAsString.contains("Screenshot") shouldBe false
            }
            Then("screenshot reads are owner scoped and admin reads require administrator roles") {
                every { support.screenshot(ticketId, owner, owner) } returns byteArrayOf(1, 2, 3)
                val own = mvc.perform(get("/api/v1/support/requests/$ticketId/screenshot").header("X-User-Id", "1")).andReturn().response
                own.status shouldBe 200
                own.contentAsString.contains("AQID") shouldBe true
                own.getHeader("Cache-Control") shouldBe "no-store, private"
                every { support.screenshot(ticketId, owner, owner) } returns null
                mvc.perform(get("/api/v1/support/requests/$ticketId/screenshot").header("X-User-Id", "1")).andReturn().response.status shouldBe 404
                mvc.perform(get("/api/v1/admin/support/requests/$ticketId/screenshot").header("X-User-Id", "1").header("X-User-Roles", "ROLE_USER")).andReturn().response.status shouldBe 403
                every { support.screenshot(ticketId, null, owner) } returns byteArrayOf(1)
                mvc.perform(get("/api/v1/admin/support/requests/$ticketId/screenshot").header("X-User-Id", "1").header("X-User-Roles", "ROLE_ADMIN")).andReturn().response.status shouldBe 200
            }
            Then("active grants and member resolution are admin only, read checked and never return member ids") {
                every { support.checkRead(owner) } returns Unit
                every { support.activeGrants() } returns listOf(com.kgd.member.domain.support.SupportAccountGrants(owner, true, false))
                mvc.perform(get("/api/v1/admin/support/accounts/grants").header("X-User-Id", "1").header("X-User-Roles", "ROLE_USER")).andReturn().response.status shouldBe 403
                mvc.perform(get("/api/v1/admin/support/accounts/grants").header("X-User-Id", "1").header("X-User-Roles", "ROLE_ADMIN")).andReturn().response.status shouldBe 200
                every { support.resolveOwner(42) } returns owner
                fun resolve(body: String, roles: String = "ROLE_ADMIN") = mvc.perform(post("/api/v1/admin/support/accounts/resolve").header("X-User-Id", "1").header("X-User-Roles", roles).contentType(MediaType.APPLICATION_JSON).content(body)).andReturn().response
                resolve("""{"memberId":"42"}""", "ROLE_USER").status shouldBe 403
                val response = resolve("""{"memberId":"42"}""")
                response.status shouldBe 200
                response.contentAsString.contains("memberId") shouldBe false
                response.contentAsString.contains(owner) shouldBe true
                for (body in listOf("""{"memberId":42}""", """{"memberId":"0"}""", """{"memberId":"-1"}""", """{"memberId":"42","email":"secret"}""")) resolve(body).status shouldBe 400
                every { support.resolveOwner(42) } returns null
                resolve("""{"memberId":"42"}""").status shouldBe 404
                verify { support.checkRead(owner) }
            }
            Then("rate exceptions and absent private details keep their HTTP status") {
                every { support.list(owner, owner) } throws SupportLimitException(79000)
                mvc.perform(get("/api/v1/support/requests").header("X-User-Id", "1")).andReturn().response.getHeader("Retry-After") shouldBe "79000"
                mvc
                    .perform(get("/api/v1/support/requests").header("X-User-Id", "1"))
                    .andReturn()
                    .response.status shouldBe 429
                every { support.detail(ticketId, owner, owner) } returns null
                mvc
                    .perform(get("/api/v1/support/requests/$ticketId").header("X-User-Id", "1"))
                    .andReturn()
                    .response.status shouldBe 404
            }
            Then("oversized bodies and query strings fail before handlers") {
                mvc
                    .perform(post("/api/v1/support/requests").content("x".repeat(65537)))
                    .andReturn()
                    .response.status shouldBe 400
                mvc
                    .perform(get("/api/v1/support/requests?email=secret"))
                    .andReturn()
                    .response.status shouldBe 400
            }
            Then("disabled support fails closed") {
                every { keys.keyFor(1) } returns null
                mvc
                    .perform(get("/api/v1/support/requests").header("X-User-Id", "1"))
                    .andReturn()
                    .response.status shouldBe 503
            }
        }
    })
