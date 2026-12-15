package com.kgd.member.application.support.service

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
) : SupportUseCase {
    private fun owner(key: String) {
        require(key.matches(Regex("[0-9a-f]{64}")))
    }

    private fun ticket(id: String) {
        require(id.matches(Regex("[0-9a-f-]{36}")))
    }

    override fun ownerKey(memberId: Long): String? = ownerKeys.keyFor(memberId)

    override fun capabilities(owner: String?, administrator: Boolean): SupportCapabilities {
        owner?.let(::owner)
        val trusted = owner?.let { repository.grants(it).autoFix } ?: false
        return SupportCapabilities(
            textEnabled,
            com.kgd.member.domain.support.SupportCategory.entries.associateWith { SupportPolicy.textLimits(it, trusted || administrator) },
            SupportPolicy.writeLimits(trusted, administrator),
        )
    }

    override fun submit(
        owner: String,
        ipKey: String,
        submission: SupportSubmission,
        title: String?,
        body: String?,
        administrator: Boolean,
    ): SupportTicket {
        owner(owner)
        owner(ipKey)
        submission.validate()
        if (!textEnabled && (title != null || body != null)) throw SupportTextDisabledException()
        val text = if (textEnabled) SupportText.create(title, body) else null
        return repository.submit(owner, ipKey, submission, text, administrator)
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
        return repository.grants(owner).copy(attachments = false)
    }

    override fun setGrants(
        owner: String,
        grants: SupportGrants,
    ): SupportGrants {
        owner(owner)
        require(!grants.attachments) { "Attachments are not available" }
        return repository.setGrants(owner, grants.copy(attachments = false))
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
