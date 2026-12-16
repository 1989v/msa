package com.kgd.member.application.support.usecase

import com.kgd.member.domain.support.SupportCapabilities
import com.kgd.member.domain.support.SupportAccountGrants
import com.kgd.member.domain.support.SupportClaim
import com.kgd.member.domain.support.SupportGrants
import com.kgd.member.domain.support.SupportStatus
import com.kgd.member.domain.support.SupportSubmission
import com.kgd.member.domain.support.SupportTicket

interface SupportUseCase {
    fun ownerKey(memberId: Long): String?

    fun resolveOwner(memberId: Long): String?

    fun capabilities(owner: String? = null, administrator: Boolean = false): SupportCapabilities

    fun submit(
        owner: String,
        ipKey: String,
        submission: SupportSubmission,
        title: String? = null,
        body: String? = null,
        administrator: Boolean = false,
        screenshotBase64: String? = null,
        screenshotExtension: String? = null,
    ): SupportTicket

    fun list(
        owner: String?,
        reader: String,
    ): List<SupportTicket>

    fun detail(
        id: String,
        owner: String?,
        reader: String,
    ): SupportTicket?

    fun checkRead(reader: String)

    fun screenshot(id: String, owner: String?, reader: String): ByteArray?

    fun activeGrants(): List<SupportAccountGrants>

    fun grants(owner: String): SupportGrants

    fun setGrants(
        owner: String,
        grants: SupportGrants,
    ): SupportGrants

    fun reply(
        id: String,
        reply: String,
        status: SupportStatus,
    ): SupportTicket?

    fun claim(): SupportClaim?

    fun complete(
        id: String,
        token: String,
        result: String,
        retry: Boolean,
    ): Boolean
}
