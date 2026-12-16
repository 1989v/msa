package com.kgd.member.infrastructure.support

import com.kgd.member.application.support.port.SupportRepositoryPort
import com.kgd.member.domain.support.SupportAccountGrants
import com.kgd.member.domain.support.SupportCategory
import com.kgd.member.domain.support.SupportClaim
import com.kgd.member.domain.support.SupportGrants
import com.kgd.member.domain.support.SupportLimitException
import com.kgd.member.domain.support.SupportPolicy
import com.kgd.member.domain.support.SupportProblem
import com.kgd.member.domain.support.SupportStatus
import com.kgd.member.domain.support.SupportSubmission
import com.kgd.member.domain.support.SupportText
import com.kgd.member.domain.support.SupportTicket
import org.springframework.beans.factory.annotation.Qualifier
import org.springframework.beans.factory.annotation.Value
import org.springframework.jdbc.core.JdbcTemplate
import org.springframework.scheduling.annotation.Scheduled
import org.springframework.stereotype.Repository
import org.springframework.transaction.annotation.Transactional
import java.sql.ResultSet
import java.sql.Timestamp
import java.time.Instant
import java.util.UUID
import javax.sql.DataSource

@Repository
@Transactional(transactionManager = "memberTransactionManager")
class SupportRepositoryAdapter(
    @Qualifier("memberDataSource") source: DataSource,
    @Value("\${support.owner-secret:\${SUPPORT_OWNER_SECRET:}}") private val ownerSecret: String = "",
) : SupportRepositoryPort {
    private val db = JdbcTemplate(source)
    private val ticketSelect = "SELECT *, EXISTS(SELECT 1 FROM support_screenshots WHERE ticket_id=support_requests.id) AS has_screenshot FROM support_requests"

    private fun ticket(
        r: ResultSet,
        @Suppress("UNUSED_PARAMETER") ignored: Int,
    ) = SupportTicket(
        r.getString("id"),
        r.getString("owner_key"),
        SupportSubmission(
            r.getString("service"),
            r.getString("page_key"),
            SupportCategory.valueOf(r.getString("category")),
            SupportProblem.valueOf(r.getString("problem")),
        ),
        SupportStatus.valueOf(r.getString("status")),
        r.getTimestamp("created_at").toInstant(),
        r.getString("reply_code"),
        r.getString("analysis_code"),
        r.getString("title"),
        r.getString("body"),
        r.getBoolean("has_screenshot"),
    )

    private fun rows(
        sql: String,
        vararg args: Any,
    ) = db.query(sql, ::ticket, *args)

    private fun lock(key: String) {
        val bucket = key.take(2).padEnd(64, '0')
        db.update("INSERT IGNORE INTO support_rate_locks(key_hash) VALUES (?)", bucket)
        db.queryForObject("SELECT key_hash FROM support_rate_locks WHERE key_hash=? FOR UPDATE", String::class.java, bucket)
    }

    private fun remaining(
        key: String,
        kind: String,
        windows: List<Pair<Long, Int>>,
    ): Long {
        lock(key)
        val now = Instant.now()
        var retryAfter = 0L
        for ((seconds, maximum) in windows) {
            val recent = db.query(
                "SELECT occurred_at FROM support_rate_events WHERE key_hash=? AND kind=? AND occurred_at>? ORDER BY occurred_at DESC LIMIT ?",
                { row, _ -> row.getTimestamp("occurred_at").toInstant() },
                key, kind, Timestamp.from(now.minusSeconds(seconds)), maximum,
            )
            if (recent.size >= maximum) {
                val remaining = java.time.Duration.between(now, recent.last().plusSeconds(seconds))
                retryAfter = maxOf(retryAfter, remaining.seconds + if (remaining.nano > 0) 1 else 0, 1)
            }
        }
        return retryAfter
    }

    private fun recordRate(key: String, kind: String) {
        db.update("INSERT INTO support_rate_events(key_hash,kind,occurred_at) VALUES (?,?,?)", key, kind, Timestamp.from(Instant.now()))
    }

    private fun rate(key: String, kind: String, windows: List<Pair<Long, Int>>) {
        val retryAfter = remaining(key, kind, windows)
        if (retryAfter > 0) throw SupportLimitException(retryAfter)
        recordRate(key, kind)
    }

    override fun submit(
        owner: String,
        ipKey: String,
        submission: SupportSubmission,
        text: SupportText?,
        administrator: Boolean,
        screenshot: ByteArray?,
    ): SupportTicket {
        submission.validate()
        // A stable lock order avoids deadlocks across concurrent account/IP requests.
        listOf(owner, ipKey).sorted().forEach(::lock)
        val grants = grants(owner)
        require(screenshot == null || grants.attachments) { "Support attachments are not allowed" }
        val trusted = grants.autoFix
        text?.validate(SupportPolicy.textLimits(submission.category, trusted || administrator))
        val contentKey = if (screenshot == null) text?.fingerprint ?: "" else java.security.MessageDigest.getInstance("SHA-256")
            .digest((text?.fingerprint ?: "").toByteArray() + screenshot).joinToString("") { "%02x".format(it) }
        val now = Instant.now()
        val existing =
            rows(
                "$ticketSelect WHERE owner_key=? AND service=? AND page_key=? AND category=? AND problem=? AND content_key=? AND created_at>? ORDER BY created_at DESC LIMIT 1",
                owner,
                submission.service,
                submission.page,
                submission.category.name,
                submission.problem.name,
                contentKey,
                Timestamp.from(now.minusSeconds(SupportPolicy.DUPLICATE_SECONDS)),
            ).firstOrNull()
        if (existing != null) return existing
        val retryAfter = maxOf(
            remaining(owner, "WRITE", SupportPolicy.writeLimits(trusted, administrator).windows()),
            remaining(ipKey, "IP", SupportPolicy.IP_WINDOWS),
        )
        if (retryAfter > 0) throw SupportLimitException(retryAfter)
        recordRate(owner, "WRITE")
        recordRate(ipKey, "IP")
        val id = UUID.randomUUID().toString()
        db.update(
            "INSERT INTO support_requests(id,owner_key,service,page_key,category,problem,created_at,next_attempt,title,body,content_key) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            id,
            owner,
            submission.service,
            submission.page,
            submission.category.name,
            submission.problem.name,
            Timestamp.from(now),
            Timestamp.from(now),
            text?.title,
            text?.body,
            contentKey,
        )
        if (screenshot != null) db.update("INSERT INTO support_screenshots(ticket_id,image_data) VALUES (?,?)", id, screenshot)
        return rows("$ticketSelect WHERE id=?", id).single()
    }

    override fun list(
        owner: String?,
        reader: String,
    ): List<SupportTicket> {
        rate(reader, "READ", SupportPolicy.READ_WINDOWS)
        return if (owner == null) {
            rows("$ticketSelect ORDER BY created_at DESC LIMIT 100")
        } else {
            rows("$ticketSelect WHERE owner_key=? ORDER BY created_at DESC LIMIT 100", owner)
        }
    }

    override fun detail(
        id: String,
        owner: String?,
        reader: String,
    ): SupportTicket? {
        rate(reader, "READ", SupportPolicy.READ_WINDOWS)
        return if (owner == null) {
            rows("$ticketSelect WHERE id=?", id).firstOrNull()
        } else {
            rows("$ticketSelect WHERE id=? AND owner_key=?", id, owner).firstOrNull()
        }
    }

    override fun checkRead(reader: String) {
        rate(reader, "READ", SupportPolicy.READ_WINDOWS)
    }

    override fun screenshot(id: String, owner: String?, reader: String): ByteArray? {
        rate(reader, "READ", SupportPolicy.READ_WINDOWS)
        return db.query(
            "SELECT image_data FROM support_screenshots s JOIN support_requests r ON r.id=s.ticket_id WHERE r.id=?" + if (owner == null) "" else " AND r.owner_key=?",
            { row, _ -> row.getBytes("image_data") },
            *if (owner == null) arrayOf(id) else arrayOf(id, owner),
        ).firstOrNull()
    }

    override fun activeGrants(): List<SupportAccountGrants> = db.query(
        "SELECT owner_key,attachments,auto_fix FROM support_grants WHERE attachments=TRUE OR auto_fix=TRUE ORDER BY owner_key",
        { row, _ -> SupportAccountGrants(row.getString("owner_key"), row.getBoolean("attachments"), row.getBoolean("auto_fix")) },
    )

    override fun grants(owner: String): SupportGrants =
        db
            .query(
                "SELECT * FROM support_grants WHERE owner_key=?",
                { r, _ -> SupportGrants(r.getBoolean("attachments"), r.getBoolean("auto_fix")) },
                owner,
            ).firstOrNull()
            ?: SupportGrants()

    override fun setGrants(
        owner: String,
        grants: SupportGrants,
    ): SupportGrants {
        require(owner.matches(Regex("[0-9a-f]{64}")))
        lock(owner)
        db.update(
            "INSERT INTO support_grants(owner_key,attachments,auto_fix) VALUES (?,?,?) ON DUPLICATE KEY UPDATE attachments=VALUES(attachments), auto_fix=VALUES(auto_fix)",
            owner,
            grants.attachments,
            grants.autoFix,
        )
        return grants
    }

    override fun reply(
        id: String,
        reply: String,
        status: SupportStatus,
    ): SupportTicket? {
        require(reply in SupportPolicy.REPLIES)
        val previous = rows("$ticketSelect WHERE id=? FOR UPDATE", id).firstOrNull() ?: return null
        val closedAt = if (status == SupportStatus.CLOSED) {
            if (previous.status == SupportStatus.CLOSED) {
                db.queryForObject("SELECT closed_at FROM support_requests WHERE id=?", Timestamp::class.java, id) ?: Timestamp.from(Instant.now())
            } else Timestamp.from(Instant.now())
        } else null
        db.update(
            "UPDATE support_requests SET reply_code=?,status=?,closed_at=? WHERE id=?",
            reply, status.name, closedAt, id,
        )
        if (status == SupportStatus.CLOSED) {
            db.update("UPDATE support_requests SET job_state='DONE',lease_token=NULL,lease_until=NULL WHERE id=?", id)
        } else if (previous.status == SupportStatus.CLOSED) {
            db.update("UPDATE support_requests SET job_state='READY',attempts=0,next_attempt=?,completed_token=NULL WHERE id=?", Timestamp.from(Instant.now()), id)
        }
        return rows("$ticketSelect WHERE id=?", id).firstOrNull()
    }

    override fun claim(): SupportClaim? {
        val now = Timestamp.from(Instant.now())
        db.update(
            "UPDATE support_requests SET job_state='DONE',analysis_code='REVIEW_REQUIRED',lease_token=NULL,lease_until=NULL WHERE status<>'CLOSED' AND attempts>=5 AND job_state='CLAIMED' AND lease_until<?",
            now,
        )
        val ticket =
            rows(
                "$ticketSelect WHERE status<>'CLOSED' AND attempts<5 AND next_attempt<=? AND (job_state='READY' OR (job_state='CLAIMED' AND lease_until<?)) ORDER BY created_at LIMIT 1 FOR UPDATE SKIP LOCKED",
                now,
                now,
            ).firstOrNull()
                ?: return null
        val token = UUID.randomUUID().toString()
        db.update(
            "UPDATE support_requests SET job_state='CLAIMED',lease_token=?,lease_until=?,attempts=attempts+1 WHERE id=?",
            token,
            Timestamp.from(Instant.now().plusSeconds(600)),
            ticket.id,
        )
        // ADVERTISING is always notification-only. Consumer never receives account identity.
        return SupportClaim(ticket, token, SupportPolicy.autoFixAllowed(grants(ticket.ownerKey), ticket.submission))
    }

    override fun complete(
        id: String,
        token: String,
        result: String,
        retry: Boolean,
    ): Boolean {
        require(result in SupportPolicy.RESULTS)
        require(result != "REVIEW_PENDING" || retry)
        val row = db.queryForList("$ticketSelect WHERE id=? FOR UPDATE", id).firstOrNull() ?: return false
        if (row["status"] == SupportStatus.CLOSED.name) return false
        if (row["completed_token"] == token) return true
        if (row["lease_token"] != token || row["job_state"] != "CLAIMED" ||
            (row["lease_until"] as Timestamp).toInstant().isBefore(Instant.now())
        ) {
            return false
        }
        val submission =
            SupportSubmission(
                row["service"] as String,
                row["page_key"] as String,
                SupportCategory.valueOf(row["category"] as String),
                SupportProblem.valueOf(row["problem"] as String),
            )
        val effectiveResult =
            if (result !in setOf("NOTIFY_OPERATOR", "REVIEW_PENDING", "REVIEW_REQUIRED") &&
                !SupportPolicy.autoFixAllowed(grants(row["owner_key"] as String), submission)
            ) {
                "NOTIFY_OPERATOR"
            } else {
                result
            }
        db.update(
            "UPDATE support_requests SET job_state=?,analysis_code=?,completed_token=?,lease_token=NULL,lease_until=NULL,next_attempt=? WHERE id=?",
            if (retry &&
                (row["attempts"] as Number).toInt() < 5
            ) {
                "READY"
            } else {
                "DONE"
            },
            if (retry &&
                (row["attempts"] as Number).toInt() >= 5
            ) {
                "REVIEW_REQUIRED"
            } else {
                effectiveResult
            },
            token,
            Timestamp.from(Instant.now().plusSeconds(1800)),
            id,
        )
        return true
    }

    @Scheduled(fixedDelayString = "\${support.cleanup-interval-ms:300000}")
    fun cleanup() {
        if (ownerSecret.length < 32) return
        val now = Instant.now()
        db.update("UPDATE support_requests SET closed_at=? WHERE status='CLOSED' AND closed_at IS NULL LIMIT 1000", Timestamp.from(now))
        db.update("UPDATE support_requests SET closed_at=NULL WHERE status<>'CLOSED' AND closed_at IS NOT NULL LIMIT 1000")
        db.update("DELETE FROM support_requests WHERE status='CLOSED' AND closed_at<=? LIMIT 1000", Timestamp.from(now.minusSeconds(90L * 86400)))
        db.update("DELETE FROM support_rate_events WHERE kind='IP' AND occurred_at<? LIMIT 1000", Timestamp.from(now.minusSeconds(3600)))
        db.update("DELETE FROM support_rate_events WHERE occurred_at<? LIMIT 1000", Timestamp.from(now.minusSeconds(86400)))
    }
}
