package com.kgd.member.application.support.port

interface SupportOwnerKeyPort {
    fun keyFor(memberId: Long): String?
}

interface SupportPurgePort {
    fun purge(memberId: Long)
}
