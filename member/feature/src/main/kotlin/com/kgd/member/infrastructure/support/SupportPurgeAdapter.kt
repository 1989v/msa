package com.kgd.member.infrastructure.support

import com.kgd.member.application.support.port.SupportOwnerKeyPort
import com.kgd.member.application.support.port.SupportPurgePort
import org.springframework.beans.factory.annotation.Qualifier
import org.springframework.jdbc.core.JdbcTemplate
import org.springframework.stereotype.Component
import org.springframework.transaction.annotation.Transactional
import javax.sql.DataSource

@Component
class SupportPurgeAdapter(
    @Qualifier("memberDataSource") source: DataSource,
    private val keys: SupportOwnerKeyPort,
) : SupportPurgePort {
    private val db = JdbcTemplate(source)

    @Transactional(transactionManager = "memberTransactionManager")
    override fun purge(memberId: Long) {
        val owner = keys.keyFor(memberId) ?: return
        db.update("DELETE FROM support_requests WHERE owner_key=?", owner)
        db.update("DELETE FROM support_grants WHERE owner_key=?", owner)
        db.update("DELETE FROM support_rate_events WHERE key_hash=?", owner)
    }
}
