package com.kgd.member.application.support.port

import com.kgd.member.domain.support.SupportAccountGrants
import com.kgd.member.domain.support.SupportClaim
import com.kgd.member.domain.support.SupportGrants
import com.kgd.member.domain.support.SupportStatus
import com.kgd.member.domain.support.SupportSubmission
import com.kgd.member.domain.support.SupportText
import com.kgd.member.domain.support.SupportTicket

interface SupportRepositoryPort {
    fun submit(
        owner: String,
        ipKey: String,
        submission: SupportSubmission,
        text: SupportText? = null,
        administrator: Boolean = false,
        screenshot: ByteArray? = null,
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
