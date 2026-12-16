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
                val service = SupportService(repository, ownerKeys = mockk(), members = mockk(), screenshots = mockk())
                service.capabilities().textEnabled shouldBe true
                service.submit(owner, ip, submission, " $title ", " $body ")
                captured.captured.title shouldBe title
                captured.captured.body shouldBe body
            }
            Then("enabled text requires both fields and rejects personal data before any persistence") {
                val repository = mockk<SupportRepositoryPort>()
                val service = SupportService(repository, ownerKeys = mockk(), members = mockk(), screenshots = mockk())
                shouldThrow<IllegalArgumentException> { service.submit(owner, ip, submission) }
                shouldThrow<SupportPersonalDataException> { service.submit(owner, ip, submission, title, "문의: test@example.test") }
                verify(exactly = 0) { repository.submit(any(), any(), any(), any(), any()) }
            }
            Then("disabled text accepts structured-only input and rejects attempted text storage") {
                val repository = mockk<SupportRepositoryPort>()
                val ticket = SupportTicket(UUID.randomUUID().toString(), owner, submission, SupportStatus.OPEN, Instant.now())
                every { repository.submit(owner, ip, submission, null, false) } returns ticket
                val service = SupportService(repository, false, mockk(), mockk(), mockk())
                service.capabilities().textEnabled shouldBe false
                service.submit(owner, ip, submission).id shouldBe ticket.id
                shouldThrow<SupportTextDisabledException> { service.submit(owner, ip, submission, title, body) }
                verify(exactly = 1) { repository.submit(any(), any(), any(), any(), any()) }
            }
            Then("screenshots require grants and enabled text before any expensive decoding") {
                val repository = mockk<SupportRepositoryPort>()
                val images = mockk<com.kgd.member.application.support.port.SupportScreenshotPort>()
                val service = SupportService(repository, ownerKeys = mockk(), members = mockk(), screenshots = images)
                every { repository.grants(owner) } returns SupportGrants(autoFix = true)
                shouldThrow<IllegalArgumentException> { service.submit(owner, ip, submission, title, body, true, "aGVsbG8=", "png") }
                verify(exactly = 0) { images.sanitize(any(), any()) }
                val disabled = SupportService(repository, false, mockk(), mockk(), images)
                shouldThrow<SupportTextDisabledException> { disabled.submit(owner, ip, submission, screenshotBase64 = "aGVsbG8=", screenshotExtension = "png") }
                verify(exactly = 0) { images.sanitize(any(), any()) }
            }
            Then("member resolution verifies an existing local member before deriving an owner key") {
                val members = mockk<com.kgd.member.application.member.port.MemberRepositoryPort>()
                val keys = mockk<com.kgd.member.application.support.port.SupportOwnerKeyPort>()
                val service = SupportService(mockk(), ownerKeys = keys, members = members, screenshots = mockk())
                every { members.findById(42) } returns null
                service.resolveOwner(42) shouldBe null
                verify(exactly = 0) { keys.keyFor(any()) }
                every { members.findById(42) } returns mockk()
                every { keys.keyFor(42) } returns owner
                service.resolveOwner(42) shouldBe owner
            }
            Then("attachment grants remain independent from auto fix") {
                val repository = mockk<SupportRepositoryPort>()
                val service = SupportService(repository, ownerKeys = mockk(), members = mockk(), screenshots = mockk())
                every { repository.grants(owner) } returns SupportGrants(true, true)
                service.grants(owner) shouldBe SupportGrants(true, true)
                every { repository.setGrants(owner, SupportGrants(true, false)) } returns SupportGrants(true, false)
                service.setGrants(owner, SupportGrants(true, false)) shouldBe SupportGrants(true, false)
            }
        }
    })
