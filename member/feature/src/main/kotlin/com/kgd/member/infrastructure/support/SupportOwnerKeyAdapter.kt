package com.kgd.member.infrastructure.support

import com.kgd.member.application.support.port.SupportOwnerKeyPort
import org.springframework.beans.factory.annotation.Value
import org.springframework.stereotype.Component
import javax.crypto.Mac
import javax.crypto.spec.SecretKeySpec

@Component
class SupportOwnerKeyAdapter(
    @Value("\${support.owner-secret:\${SUPPORT_OWNER_SECRET:}}") private val secret: String,
) : SupportOwnerKeyPort {
    override fun keyFor(memberId: Long): String? {
        if (secret.length < 32) return null
        return Mac.getInstance("HmacSHA256").run {
            init(SecretKeySpec(secret.toByteArray(), "HmacSHA256"))
            doFinal("support-owner:$memberId".toByteArray()).joinToString("") { "%02x".format(it) }
        }
    }
}
