package com.kgd.member.application.support

import com.kgd.member.application.support.port.SupportRepositoryPort
import com.kgd.member.application.support.service.SupportService
import com.kgd.member.domain.support.SupportCategory
import com.kgd.member.domain.support.SupportGrants
import com.kgd.member.domain.support.SupportPersonalDataException
import com.kgd.member.domain.support.SupportProblem
import com.kgd.member.domain.support.SupportStatus
import com.kgd.member.domain.support.SupportSubmission
import com.kgd.member.domain.support.SupportText
import com.kgd.member.domain.support.SupportTextDisabledException
import com.kgd.member.domain.support.SupportTicket
import io.kotest.assertions.throwables.shouldThrow
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.mockk.every
import io.mockk.mockk
import io.mockk.slot
import io.mockk.verify
import java.time.Instant
import java.util.UUID

class SupportTextServiceTest :
    BehaviorSpec({
        val owner = "a".repeat(64)
        val ip = "b".repeat(64)
        val submission = SupportSubmission("portal", "home", SupportCategory.BUG, SupportProblem.NOT_LOADING)
        val title = "문의 제목입니다"
        val body = "첫 화면에서 버튼이 작동하지 않습니다"
        Given("text capability application policy") {
            Then("text is enabled by default and trimmed before persistence") {
                val repository = mockk<SupportRepositoryPort>()
                val captured = slot<SupportText>()
                val ticket = SupportTicket(UUID.randomUUID().toString(), owner, submission, SupportStatus.OPEN, Instant.now())
                every { repository.submit(owner, ip, submission, capture(captured), false) } returns ticket
                val service = SupportService(repository, ownerKeys = mockk())
                service.capabilities().textEnabled shouldBe true
                service.submit(owner, ip, submission, " $title ", " $body ")
                captured.captured.title shouldBe title
                captured.captured.body shouldBe body
            }
            Then("enabled text requires both fields and rejects personal data before any persistence") {
                val repository = mockk<SupportRepositoryPort>()
                val service = SupportService(repository, ownerKeys = mockk())
                shouldThrow<IllegalArgumentException> { service.submit(owner, ip, submission) }
                shouldThrow<SupportPersonalDataException> { service.submit(owner, ip, submission, title, "문의: test@example.test") }
                verify(exactly = 0) { repository.submit(any(), any(), any(), any(), any()) }
            }
            Then("disabled text accepts structured-only input and rejects attempted text storage") {
                val repository = mockk<SupportRepositoryPort>()
                val ticket = SupportTicket(UUID.randomUUID().toString(), owner, submission, SupportStatus.OPEN, Instant.now())
                every { repository.submit(owner, ip, submission, null, false) } returns ticket
                val service = SupportService(repository, false, mockk())
                service.capabilities().textEnabled shouldBe false
                service.submit(owner, ip, submission).id shouldBe ticket.id
                shouldThrow<SupportTextDisabledException> { service.submit(owner, ip, submission, title, body) }
                verify(exactly = 1) { repository.submit(any(), any(), any(), any(), any()) }
            }
            Then("attachments cannot be enabled and old attachment grants are never exposed as enabled") {
                val repository = mockk<SupportRepositoryPort>()
                val service = SupportService(repository, ownerKeys = mockk())
                every { repository.grants(owner) } returns SupportGrants(true, true)
                service.grants(owner) shouldBe SupportGrants(false, true)
                shouldThrow<IllegalArgumentException> { service.setGrants(owner, SupportGrants(true, true)) }
                verify(exactly = 0) { repository.setGrants(any(), any()) }
            }
        }
    })
