package com.kgd.member.presentation.support.controller

import com.fasterxml.jackson.annotation.JsonAnySetter
import com.kgd.common.response.ApiResponse
import com.kgd.member.application.support.usecase.SupportUseCase
import com.kgd.member.domain.support.SupportCapabilities
import com.kgd.member.domain.support.SupportCategory
import com.kgd.member.domain.support.SupportGrants
import com.kgd.member.domain.support.SupportLimitException
import com.kgd.member.domain.support.SupportPersonalDataException
import com.kgd.member.domain.support.SupportProblem
import com.kgd.member.domain.support.SupportStatus
import com.kgd.member.domain.support.SupportSubmission
import com.kgd.member.domain.support.SupportTextDisabledException
import com.kgd.member.domain.support.SupportTicket
import org.springframework.beans.factory.annotation.Value
import org.springframework.http.HttpStatus
import org.springframework.http.ResponseEntity
import org.springframework.web.ErrorResponse
import org.springframework.web.bind.annotation.ExceptionHandler
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.PathVariable
import org.springframework.web.bind.annotation.PostMapping
import org.springframework.web.bind.annotation.PutMapping
import org.springframework.web.bind.annotation.RequestBody
import org.springframework.web.bind.annotation.RequestHeader
import org.springframework.web.bind.annotation.ResponseStatus
import org.springframework.web.bind.annotation.RestController
import org.springframework.web.server.ResponseStatusException
import java.security.MessageDigest
import java.time.Instant

@RestController
class SupportController(
    private val support: SupportUseCase,
    @Value("\${support.worker-token:\${SUPPORT_WORKER_TOKEN:}}") private val workerToken: String,
) {
    private fun owner(id: String): String {
        val memberId = id.toLongOrNull()?.takeIf { it > 0 } ?: throw ResponseStatusException(HttpStatus.UNAUTHORIZED)
        return support.ownerKey(memberId) ?: throw ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE)
    }

    private fun administrator(roles: String): Boolean {
        if (roles.length > 256 || !roles.matches(Regex("ROLE_[A-Z_]+(,ROLE_[A-Z_]+)*"))) {
            throw ResponseStatusException(HttpStatus.FORBIDDEN)
        }
        return "ROLE_ADMIN" in roles.split(',')
    }

    private fun admin(roles: String) {
        if (!administrator(roles)) {
            throw ResponseStatusException(HttpStatus.FORBIDDEN)
        }
    }

    private fun worker(token: String) {
        if (workerToken.length < 32 ||
            !MessageDigest.isEqual(workerToken.toByteArray(), token.toByteArray())
        ) {
            throw ResponseStatusException(HttpStatus.FORBIDDEN)
        }
    }

    @PostMapping("/api/v1/support/requests")
    fun submit(
        @RequestHeader("X-User-Id") id: String,
        @RequestHeader("X-Support-IP-Key") ipKey: String,
        @RequestBody request: SubmitSupportRequest,
        @RequestHeader("X-User-Roles", defaultValue = "ROLE_USER") roles: String,
    ): ApiResponse<PublicSupportTicket> {
        require(ipKey.matches(Regex("[0-9a-f]{64}")))
        return ApiResponse.success(support.submit(owner(id), ipKey, request.toDomain(), request.title, request.body, administrator(roles), request.screenshotBase64, request.screenshotExtension).publicView())
    }

    @GetMapping("/api/v1/support/requests")
    fun list(
        @RequestHeader("X-User-Id") id: String,
    ) = owner(id).let { key -> ApiResponse.success(support.list(key, key).map { it.publicView() }) }

    @GetMapping("/api/v1/support/requests/{ticketId}")
    fun detail(
        @RequestHeader("X-User-Id") id: String,
        @PathVariable ticketId: String,
    ): ApiResponse<PublicSupportTicket> {
        val key = owner(id)
        return ApiResponse.success((support.detail(ticketId, key, key) ?: throw ResponseStatusException(HttpStatus.NOT_FOUND)).publicView())
    }

    @GetMapping("/api/v1/support/requests/{ticketId}/screenshot")
    fun screenshot(@RequestHeader("X-User-Id") id: String, @PathVariable ticketId: String): ApiResponse<SupportScreenshotResponse> {
        val key = owner(id)
        return screenshotResponse(ticketId, key, key)
    }

    @GetMapping("/api/v1/admin/support/requests/{ticketId}/screenshot")
    fun adminScreenshot(@RequestHeader("X-User-Id") id: String, @RequestHeader("X-User-Roles") roles: String, @PathVariable ticketId: String): ApiResponse<SupportScreenshotResponse> {
        admin(roles)
        return screenshotResponse(ticketId, null, owner(id))
    }

    private fun screenshotResponse(id: String, owner: String?, reader: String): ApiResponse<SupportScreenshotResponse> {
        val bytes = support.screenshot(id, owner, reader) ?: throw ResponseStatusException(HttpStatus.NOT_FOUND)
        return ApiResponse.success(SupportScreenshotResponse(java.util.Base64.getEncoder().encodeToString(bytes)))
    }

    @GetMapping("/api/v1/support/capabilities")
    fun capabilities(
        @RequestHeader("X-User-Id") id: String,
        @RequestHeader("X-User-Roles", defaultValue = "ROLE_USER") roles: String,
    ): ApiResponse<SupportCapabilities> {
        val key = owner(id)
        support.checkRead(key)
        return ApiResponse.success(support.capabilities(key, administrator(roles)))
    }

    @GetMapping("/api/v1/support/grants")
    fun grants(
        @RequestHeader("X-User-Id") id: String,
    ) = owner(id).let { key ->
        support.checkRead(key)
        ApiResponse.success(support.grants(key))
    }

    @GetMapping("/api/v1/admin/support/requests")
    fun adminList(
        @RequestHeader("X-User-Id") id: String,
        @RequestHeader("X-User-Roles") roles: String,
    ): ApiResponse<List<SupportTicket>> {
        admin(roles)
        return ApiResponse.success(support.list(null, owner(id)))
    }

    @PostMapping("/api/v1/admin/support/requests/{ticketId}/reply")
    fun reply(
        @RequestHeader("X-User-Id") id: String,
        @RequestHeader("X-User-Roles") roles: String,
        @PathVariable ticketId: String,
        @RequestBody request: ReplyRequest,
    ): ApiResponse<SupportTicket> {
        admin(roles)
        owner(id)
        return ApiResponse.success(
            support.reply(ticketId, request.code, request.status) ?: throw ResponseStatusException(HttpStatus.NOT_FOUND),
        )
    }

    @GetMapping("/api/v1/admin/support/accounts/{ownerKey}/grants")
    fun adminGrants(
        @RequestHeader("X-User-Id") id: String,
        @RequestHeader("X-User-Roles") roles: String,
        @PathVariable ownerKey: String,
    ): ApiResponse<SupportGrants> {
        admin(roles)
        support.checkRead(owner(id))
        return ApiResponse.success(support.grants(ownerKey))
    }

    @GetMapping("/api/v1/admin/support/accounts/grants")
    fun activeGrants(
        @RequestHeader("X-User-Id") id: String,
        @RequestHeader("X-User-Roles") roles: String,
    ): ApiResponse<List<com.kgd.member.domain.support.SupportAccountGrants>> {
        admin(roles)
        support.checkRead(owner(id))
        return ApiResponse.success(support.activeGrants())
    }

    @PostMapping("/api/v1/admin/support/accounts/resolve")
    fun resolveOwner(
        @RequestHeader("X-User-Id") id: String,
        @RequestHeader("X-User-Roles") roles: String,
        @RequestBody request: ResolveSupportAccountRequest,
    ): ApiResponse<ResolvedSupportAccount> {
        admin(roles)
        support.checkRead(owner(id))
        require(request.memberId.matches(Regex("[1-9][0-9]{0,18}")))
        val memberId = request.memberId.toLongOrNull() ?: throw IllegalArgumentException("Invalid member id")
        val key = support.resolveOwner(memberId) ?: throw ResponseStatusException(HttpStatus.NOT_FOUND)
        return ApiResponse.success(ResolvedSupportAccount(key))
    }

    @PutMapping("/api/v1/admin/support/accounts/{ownerKey}/grants")
    fun setGrants(
        @RequestHeader("X-User-Id") id: String,
        @RequestHeader("X-User-Roles") roles: String,
        @PathVariable ownerKey: String,
        @RequestBody request: GrantSupportRequest,
    ): ApiResponse<SupportGrants> {
        admin(roles)
        owner(id)
        return ApiResponse.success(support.setGrants(ownerKey, SupportGrants(request.attachments, request.autoFix)))
    }

    // No public gateway route. Access through loopback/private network only.
    @PostMapping("/internal/support/jobs/claim")
    fun claim(
        @RequestHeader("X-Support-Worker-Token") token: String,
    ): ApiResponse<WorkerClaim?> {
        worker(token)
        return ApiResponse.success(
            support.claim()?.let { WorkerClaim(it.ticket.id, it.ticket.submission, it.leaseToken, it.autoFixAllowed) },
        )
    }

    @PostMapping("/internal/support/jobs/{ticketId}/result")
    fun result(
        @RequestHeader("X-Support-Worker-Token") token: String,
        @PathVariable ticketId: String,
        @RequestBody request: WorkerResult,
    ): ApiResponse<Boolean> {
        worker(token)
        if (!support.complete(ticketId, request.leaseToken, request.code, request.retry)) throw ResponseStatusException(HttpStatus.CONFLICT)
        return ApiResponse.success(true)
    }

    @ExceptionHandler(SupportPersonalDataException::class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    fun personalData() = ApiResponse.error<Unit>("SUPPORT_PERSONAL_DATA", "개인정보와 연락처, 인터넷 주소를 빼고 작성해 주세요")

    @ExceptionHandler(SupportTextDisabledException::class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    fun textDisabled() = ApiResponse.error<Unit>("SUPPORT_TEXT_DISABLED", "현재는 항목을 선택해 문의를 접수할 수 있습니다")

    @ExceptionHandler(SupportLimitException::class)
    @ResponseStatus(HttpStatus.TOO_MANY_REQUESTS)
    fun limited(error: SupportLimitException): ResponseEntity<ApiResponse<Unit>> = ResponseEntity.status(HttpStatus.TOO_MANY_REQUESTS)
        .header("Retry-After", error.retryAfterSeconds.coerceAtLeast(1).toString())
        .body(ApiResponse.error("SUPPORT_RATE_LIMIT", "잠시 후 다시 시도해 주세요"))

    @ExceptionHandler(IllegalArgumentException::class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    fun invalid() = ApiResponse.error<Unit>("SUPPORT_INVALID", "입력 내용을 확인해 주세요")

    @ExceptionHandler(Exception::class)
    fun failure(error: Exception): ResponseEntity<ApiResponse<Unit>> {
        val status =
            if (error is org.springframework.http.converter.HttpMessageNotReadableException) {
                HttpStatus.BAD_REQUEST
            } else {
                (error as? ErrorResponse)?.statusCode
                    ?: HttpStatus.INTERNAL_SERVER_ERROR
            }
        return ResponseEntity.status(status).body(ApiResponse.error("SUPPORT_UNAVAILABLE", "요청을 처리하지 못했습니다"))
    }

    private fun SupportTicket.publicView() = PublicSupportTicket(id, submission, status, createdAt, reply, title, body, hasScreenshot)
}

data class ReplyRequest(
    val code: String,
    val status: SupportStatus,
) : StrictSupportRequest()

data class WorkerResult(
    val leaseToken: String,
    val code: String,
    val retry: Boolean = false,
) : StrictSupportRequest()

data class WorkerClaim(
    val id: String,
    val submission: SupportSubmission,
    val leaseToken: String,
    val autoFixAllowed: Boolean,
)

data class PublicSupportTicket(
    val id: String,
    val submission: SupportSubmission,
    val status: SupportStatus,
    val createdAt: Instant,
    val reply: String?,
    val title: String? = null,
    val body: String? = null,
    val hasScreenshot: Boolean = false,
)

data class SubmitSupportRequest(
    val service: String,
    val page: String,
    val category: SupportCategory,
    val problem: SupportProblem,
    val title: String? = null,
    val body: String? = null,
    val screenshotBase64: String? = null,
    val screenshotExtension: String? = null,
) : StrictSupportRequest() {
    fun toDomain() = SupportSubmission(service, page, category, problem)
}

open class StrictSupportRequest {
    @JsonAnySetter
    fun reject(
        @Suppress("UNUSED_PARAMETER") key: String,
        @Suppress("UNUSED_PARAMETER") value: Any?,
    ): Unit = throw IllegalArgumentException("Unsupported support field")
}

data class GrantSupportRequest(
    val attachments: Boolean,
    val autoFix: Boolean,
) : StrictSupportRequest()

data class ResolveSupportAccountRequest(val memberId: String) : StrictSupportRequest()

data class ResolvedSupportAccount(val ownerKey: String)

data class SupportScreenshotResponse(val screenshotBase64: String)
