package com.kgd.member.application.support.service

import com.kgd.member.application.member.port.MemberRepositoryPort
import com.kgd.member.application.support.port.SupportScreenshotPort
import com.kgd.member.application.support.port.SupportOwnerKeyPort
import com.kgd.member.application.support.port.SupportRepositoryPort
import com.kgd.member.application.support.usecase.SupportUseCase
import com.kgd.member.domain.support.SupportCapabilities
import com.kgd.member.domain.support.SupportClaim
import com.kgd.member.domain.support.SupportGrants
import com.kgd.member.domain.support.SupportPolicy
import com.kgd.member.domain.support.SupportStatus
import com.kgd.member.domain.support.SupportSubmission
import com.kgd.member.domain.support.SupportText
import com.kgd.member.domain.support.SupportTextDisabledException
import com.kgd.member.domain.support.SupportTicket
import org.springframework.beans.factory.annotation.Value
import org.springframework.stereotype.Service

@Service
class SupportService(
    private val repository: SupportRepositoryPort,
    @Value("\${support.text-enabled:true}") private val textEnabled: Boolean = true,
    private val ownerKeys: SupportOwnerKeyPort,
    private val members: MemberRepositoryPort,
    private val screenshots: SupportScreenshotPort,
) : SupportUseCase {
    private fun owner(key: String) {
        require(key.matches(Regex("[0-9a-f]{64}")))
    }

    private fun ticket(id: String) {
        require(id.matches(Regex("[0-9a-f-]{36}")))
    }

    override fun ownerKey(memberId: Long): String? = ownerKeys.keyFor(memberId)

    override fun resolveOwner(memberId: Long): String? {
        require(memberId > 0)
        if (members.findById(memberId) == null) return null
        return ownerKeys.keyFor(memberId)
    }

    override fun screenshot(id: String, owner: String?, reader: String): ByteArray? {
        ticket(id)
        owner?.let(::owner)
        owner(reader)
        return repository.screenshot(id, owner, reader)
    }

    override fun activeGrants() = repository.activeGrants()

    override fun capabilities(owner: String?, administrator: Boolean): SupportCapabilities {
        owner?.let(::owner)
        val grants = owner?.let { repository.grants(it) } ?: SupportGrants()
        val trusted = grants.autoFix
        return SupportCapabilities(
            textEnabled,
            com.kgd.member.domain.support.SupportCategory.entries.associateWith { SupportPolicy.textLimits(it, trusted || administrator) },
            SupportPolicy.writeLimits(trusted, administrator),
            textEnabled && grants.attachments,
        )
    }

    override fun submit(
        owner: String,
        ipKey: String,
        submission: SupportSubmission,
        title: String?,
        body: String?,
        administrator: Boolean,
        screenshotBase64: String?,
        screenshotExtension: String?,
    ): SupportTicket {
        owner(owner)
        owner(ipKey)
        submission.validate()
        if (!textEnabled && (title != null || body != null || screenshotBase64 != null || screenshotExtension != null)) throw SupportTextDisabledException()
        if (screenshotBase64 != null) require(repository.grants(owner).attachments) { "Support attachments are not allowed" }
        val text = if (textEnabled) SupportText.create(title, body) else null
        require((screenshotBase64 == null) == (screenshotExtension == null))
        val screenshot = screenshotBase64?.let { screenshots.sanitize(it, requireNotNull(screenshotExtension)) }
        return repository.submit(owner, ipKey, submission, text, administrator, screenshot)
    }

    override fun list(
        owner: String?,
        reader: String,
    ): List<SupportTicket> {
        owner?.let(::owner)
        owner(reader)
        return repository.list(owner, reader)
    }

    override fun detail(
        id: String,
        owner: String?,
        reader: String,
    ): SupportTicket? {
        ticket(id)
        owner?.let(::owner)
        owner(reader)
        return repository.detail(id, owner, reader)
    }

    override fun checkRead(reader: String) {
        owner(reader)
        repository.checkRead(reader)
    }

    override fun grants(owner: String): SupportGrants {
        owner(owner)
        return repository.grants(owner)
    }

    override fun setGrants(
        owner: String,
        grants: SupportGrants,
    ): SupportGrants {
        owner(owner)
        return repository.setGrants(owner, grants)
    }

    override fun reply(
        id: String,
        reply: String,
        status: SupportStatus,
    ): SupportTicket? {
        ticket(id)
        require(reply in SupportPolicy.REPLIES)
        return repository.reply(id, reply, status)
    }

    override fun claim(): SupportClaim? = repository.claim()

    override fun complete(
        id: String,
        token: String,
        result: String,
        retry: Boolean,
    ): Boolean {
        ticket(id)
        ticket(token)
        require(result in SupportPolicy.RESULTS)
        return repository.complete(id, token, result, retry)
    }
}
