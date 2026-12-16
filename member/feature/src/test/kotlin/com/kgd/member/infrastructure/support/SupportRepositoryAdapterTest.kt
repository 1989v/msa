package com.kgd.member.infrastructure.support

import com.kgd.member.domain.support.SupportCategory
import com.kgd.member.domain.support.SupportGrants
import com.kgd.member.domain.support.SupportLimitException
import com.kgd.member.domain.support.SupportProblem
import com.kgd.member.domain.support.SupportSubmission
import com.kgd.member.domain.support.SupportText
import io.kotest.assertions.throwables.shouldThrow
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import org.h2.jdbcx.JdbcDataSource
import org.springframework.core.io.ClassPathResource
import org.springframework.jdbc.core.JdbcTemplate
import org.springframework.jdbc.datasource.DataSourceTransactionManager
import org.springframework.jdbc.datasource.init.ResourceDatabasePopulator
import org.springframework.transaction.support.TransactionTemplate
import java.sql.Timestamp
import java.time.Instant
import java.util.UUID
import java.util.concurrent.Callable
import java.util.concurrent.Executors

class SupportRepositoryAdapterTest :
    BehaviorSpec({
        val source = JdbcDataSource().apply { setURL("jdbc:h2:mem:support;MODE=MySQL;DB_CLOSE_DELAY=-1;LOCK_TIMEOUT=10000") }
        val sql = JdbcTemplate(source)
        val repository = SupportRepositoryAdapter(source, "s".repeat(32))
        val tx = TransactionTemplate(DataSourceTransactionManager(source))

        @Suppress("UNCHECKED_CAST")
        fun <T> atomic(block: () -> T): T = tx.execute { block() } as T
        val owner = "a".repeat(64)
        val ip = "f".repeat(64)

        fun submission(
            problem: SupportProblem = SupportProblem.NOT_LOADING,
            category: SupportCategory = SupportCategory.BUG,
        ) = SupportSubmission("game", "game:deadline", category, problem)

        fun submit(
            key: String = owner,
            problem: SupportProblem = SupportProblem.NOT_LOADING,
        ) = atomic {
            repository.submit(key, ip, submission(problem))
        }
        beforeSpec {
            ResourceDatabasePopulator(
                ClassPathResource("memberdb/migration/V4__private_support.sql"),
                ClassPathResource("memberdb/migration/V5__support_closed_retention.sql"),
                ClassPathResource("memberdb/migration/V6__support_screenshots.sql"),
            ).execute(source)
        }
        beforeEach {
            listOf(
                "support_requests",
                "support_grants",
                "support_rate_events",
                "support_rate_locks",
            ).forEach { sql.update("DELETE FROM $it") }
        }

        Given("private durable support storage") {
            Then("private text persists, roundtrips, and changes the duplicate identity") {
                val firstText = SupportText.create("문의 제목입니다", "첫 화면에서 버튼이 작동하지 않습니다")
                val first = atomic { repository.submit(owner, ip, submission(), firstText) }
                val duplicate =
                    atomic { repository.submit(owner, ip, submission(), SupportText.create(" 문의 제목입니다 ", " 첫 화면에서 버튼이 작동하지 않습니다 ")) }
                first.id shouldBe duplicate.id
                first.title shouldBe firstText.title
                first.body shouldBe firstText.body
                atomic { repository.detail(first.id, owner, owner) }?.body shouldBe firstText.body
                sql.update("UPDATE support_rate_events SET occurred_at=? WHERE kind='WRITE'", Timestamp.from(Instant.now().minusSeconds(61)))
                val different =
                    atomic { repository.submit(owner, ip, submission(), SupportText.create("문의 제목입니다", "첫 화면에서 다른 버튼을 눌렀는데 반응하지 않습니다")) }
                (different.id != first.id) shouldBe true
            }
            Then("screenshot permission is default deny, independent, and rechecked before dedup even for admins") {
                val image = byteArrayOf(1, 2, 3)
                val text = SupportText.create("문의 제목입니다", "첫 화면에서 버튼이 작동하지 않습니다")
                shouldThrow<IllegalArgumentException> { atomic { repository.submit(owner, ip, submission(), text, true, image) } }
                atomic { repository.setGrants(owner, SupportGrants(attachments = true)) }
                val first = atomic { repository.submit(owner, ip, submission(), text, screenshot = image) }
                first.hasScreenshot shouldBe true
                atomic { repository.submit(owner, ip, submission(), text, screenshot = image) }.id shouldBe first.id
                atomic { repository.screenshot(first.id, owner, owner) }?.toList() shouldBe image.toList()
                atomic { repository.screenshot(first.id, "b".repeat(64), "b".repeat(64)) } shouldBe null
                atomic { repository.screenshot(first.id, null, owner) }?.toList() shouldBe image.toList()
                repository.activeGrants().single().attachments shouldBe true
                atomic { repository.setGrants(owner, SupportGrants(autoFix = true)) }
                shouldThrow<IllegalArgumentException> { atomic { repository.submit(owner, ip, submission(), text, true, image) } }
                sql.update("UPDATE support_requests SET status='CLOSED',closed_at=?", Timestamp.from(Instant.now().minusSeconds(91L * 86400)))
                atomic { repository.cleanup() }
                sql.queryForObject("SELECT COUNT(*) FROM support_screenshots", Int::class.java) shouldBe 0
                repository.activeGrants().single().autoFix shouldBe true
            }
            Then("older structured tickets have nullable text and remain readable") {
                val older = submit()
                older.title shouldBe null
                older.body shouldBe null
                atomic { repository.list(owner, owner) }.single().title shouldBe null
            }
            Then("duplicate submissions create one ticket and charge one write") {
                val first = submit()
                submit().id shouldBe first.id
                sql.queryForObject("SELECT COUNT(*) FROM support_rate_events WHERE kind='WRITE'", Int::class.java) shouldBe 1
            }
            Then("account reads and detail remain scoped to the owner") {
                val ticket = submit()
                atomic { repository.detail(ticket.id, "b".repeat(64), "b".repeat(64)) } shouldBe null
                atomic { repository.list("b".repeat(64), "b".repeat(64)) }.size shouldBe 0
                atomic { repository.detail(ticket.id, owner, owner) }?.id shouldBe ticket.id
            }
            Then("second distinct normal account submission within a minute is blocked") {
                submit(problem = SupportProblem.NOT_LOADING)
                shouldThrow<SupportLimitException> { submit(problem = SupportProblem.WRONG_CONTENT) }
            }
            Then("hour and day account ceilings are enforced independently") {
                repeat(3) {
                    sql.update(
                        "INSERT INTO support_rate_events(key_hash,kind,occurred_at) VALUES (?,'WRITE',?)",
                        owner,
                        Timestamp.from(Instant.now().minusSeconds(120)),
                    )
                }
                shouldThrow<SupportLimitException> { submit() }
                sql.update("DELETE FROM support_rate_events")
                repeat(5) {
                    sql.update(
                        "INSERT INTO support_rate_events(key_hash,kind,occurred_at) VALUES (?,'WRITE',?)",
                        owner,
                        Timestamp.from(Instant.now().minusSeconds(7200)),
                    )
                }
                shouldThrow<SupportLimitException> { submit() }
            }
            Then("one IP cannot submit more than thirty per rolling hour across accounts") {
                repeat(30) { submit(key = "%064x".format(it + 1)) }
                shouldThrow<SupportLimitException> { submit(key = "%064x".format(99)) }
            }
            Then("sixty reads per minute are allowed and the next one is blocked") {
                repeat(60) { atomic { repository.list(owner, owner) } }
                shouldThrow<SupportLimitException> { atomic { repository.list(owner, owner) } }
            }
            Then("parallel duplicate submissions stay idempotent") {
                val executor = Executors.newFixedThreadPool(4)
                try {
                    val futures = executor.invokeAll(List(4) { Callable { submit().id } })
                    futures.map { it.get() }.toSet().size shouldBe 1
                } finally {
                    executor.shutdownNow()
                }
            }
            Then("claims have leases, reject stale tokens and accept an idempotent result") {
                val ticket = submit()
                val claim = atomic { repository.claim() }!!
                claim.autoFixAllowed shouldBe false
                atomic { repository.claim() } shouldBe null
                atomic { repository.complete(ticket.id, UUID.randomUUID().toString(), "NOTIFY_OPERATOR", false) } shouldBe false
                atomic { repository.complete(ticket.id, claim.leaseToken, "NOTIFY_OPERATOR", false) } shouldBe true
                atomic { repository.complete(ticket.id, claim.leaseToken, "NOTIFY_OPERATOR", false) } shouldBe true
            }
            Then("a revoked permission downgrades a trusted suggestion at completion") {
                val ticket = submit()
                atomic { repository.setGrants(owner, SupportGrants(autoFix = true)) }
                val claim = atomic { repository.claim() }!!
                claim.autoFixAllowed shouldBe true
                atomic { repository.setGrants(owner, SupportGrants()) }
                atomic { repository.complete(ticket.id, claim.leaseToken, "CHECK_LOADING", false) } shouldBe true
                atomic { repository.detail(ticket.id, owner, owner) }?.analysis shouldBe "NOTIFY_OPERATOR"
                repository.grants(owner) shouldBe SupportGrants()
            }
            Then("advertising stays notify only despite both account grants") {
                atomic { repository.setGrants(owner, SupportGrants(false, true)) }
                val ticket = atomic { repository.submit(owner, ip, submission(problem = SupportProblem.OTHER, category = SupportCategory.ADVERTISING)) }
                val claim = atomic { repository.claim() }!!
                claim.autoFixAllowed shouldBe false
                atomic { repository.complete(ticket.id, claim.leaseToken, "LOW_RISK_SUGGESTION", false) }
                atomic { repository.detail(ticket.id, owner, owner) }?.analysis shouldBe "NOTIFY_OPERATOR"
            }
            Then("expired fifth leases become visible review required instead of remaining claimed") {
                val ticket = submit()
                atomic { repository.claim() }
                sql.update(
                    "UPDATE support_requests SET attempts=5,lease_until=? WHERE id=?",
                    Timestamp.from(Instant.now().minusSeconds(1)),
                    ticket.id,
                )
                atomic { repository.claim() } shouldBe null
                atomic { repository.detail(ticket.id, owner, owner) }?.analysis shouldBe "REVIEW_REQUIRED"
            }
            Then("fifth retry becomes terminal and an expired token cannot complete a new lease") {
                val ticket = submit()
                val old = atomic { repository.claim() }!!
                sql.update("UPDATE support_requests SET lease_until=? WHERE id=?", Timestamp.from(Instant.now().minusSeconds(1)), ticket.id)
                val fresh = atomic { repository.claim() }!!
                atomic { repository.complete(ticket.id, old.leaseToken, "NOTIFY_OPERATOR", false) } shouldBe false
                sql.update("UPDATE support_requests SET attempts=5 WHERE id=?", ticket.id)
                atomic { repository.complete(ticket.id, fresh.leaseToken, "REVIEW_PENDING", true) } shouldBe true
                atomic { repository.detail(ticket.id, owner, owner) }?.analysis shouldBe "REVIEW_REQUIRED"
            }
            Then("pending review must return to the pool instead of finishing") {
                val ticket = submit()
                val claim = atomic { repository.claim() }!!
                shouldThrow<IllegalArgumentException> {
                    atomic { repository.complete(ticket.id, claim.leaseToken, "REVIEW_PENDING", false) }
                }
                atomic { repository.complete(ticket.id, claim.leaseToken, "REVIEW_PENDING", true) } shouldBe true
                atomic { repository.detail(ticket.id, owner, owner) }?.analysis shouldBe "REVIEW_PENDING"
                atomic { repository.claim() } shouldBe null
                sql.update("UPDATE support_requests SET next_attempt=? WHERE id=?", Timestamp.from(Instant.now().minusSeconds(1)), ticket.id)
                atomic { repository.claim() }?.ticket?.id shouldBe ticket.id
            }
            Then("TTL cleanup removes expired IP and account events but keeps recent events") {
                sql.update(
                    "INSERT INTO support_rate_events(key_hash,kind,occurred_at) VALUES (?,'IP',?)",
                    ip,
                    Timestamp.from(Instant.now().minusSeconds(3601)),
                )
                sql.update(
                    "INSERT INTO support_rate_events(key_hash,kind,occurred_at) VALUES (?,'WRITE',?)",
                    owner,
                    Timestamp.from(Instant.now().minusSeconds(86401)),
                )
                submit()
                atomic { repository.cleanup() }
                sql.queryForObject("SELECT COUNT(*) FROM support_rate_events", Int::class.java) shouldBe 2
                (sql.queryForObject("SELECT COUNT(*) FROM support_rate_locks", Int::class.java)!! <= 256) shouldBe true
            }
            Then("withdrawal purges support rows when configured and skips cleanly when disabled") {
                submit()
                atomic { repository.setGrants(owner, SupportGrants(false, true)) }
                val configured =
                    object : com.kgd.member.application.support.port.SupportOwnerKeyPort {
                        override fun keyFor(memberId: Long) = owner
                    }
                atomic { SupportPurgeAdapter(source, configured).purge(1) }
                sql.queryForObject("SELECT COUNT(*) FROM support_requests", Int::class.java) shouldBe 0
                sql.queryForObject("SELECT COUNT(*) FROM support_grants", Int::class.java) shouldBe 0
                val disabled =
                    object : com.kgd.member.application.support.port.SupportOwnerKeyPort {
                        override fun keyFor(memberId: Long): String? = null
                    }
                atomic { SupportPurgeAdapter(source, disabled).purge(1) }
            }
            Then("persisted grants and administrator context control lengths atomically") {
                val text = SupportText.create("문의 제목입니다", "😀".repeat(2001))
                shouldThrow<IllegalArgumentException> { atomic { repository.submit(owner, ip, submission(), text) } }
                sql.queryForObject("SELECT COUNT(*) FROM support_requests", Int::class.java) shouldBe 0
                atomic { repository.setGrants(owner, SupportGrants(autoFix = true)) }
                atomic { repository.submit(owner, ip, submission(), text) }.body shouldBe text.body
                atomic { repository.setGrants(owner, SupportGrants()) }
                shouldThrow<IllegalArgumentException> { atomic { repository.submit(owner, ip, submission(), text) } }
                atomic { repository.submit("b".repeat(64), ip, submission(), text, administrator = true) }.body shouldBe text.body
            }
            Then("trusted and admin minute windows enforce their distinct tiers") {
                for ((key, administrator, maximum) in listOf(Triple(owner, false, 3), Triple("b".repeat(64), true, 5))) {
                    if (!administrator) atomic { repository.setGrants(key, SupportGrants(autoFix = true)) }
                    repeat(maximum) { index ->
                        atomic { repository.submit(key, ip, submission(), SupportText.create("문의 제목입니다", "문의 내용입니다 서로 다른 화면 $index"), administrator) }
                    }
                    shouldThrow<SupportLimitException> {
                        atomic { repository.submit(key, ip, submission(), SupportText.create("문의 제목입니다", "문의 내용입니다 한도를 넘긴 화면"), administrator) }
                    }.retryAfterSeconds shouldBe 60
                }
            }
            Then("rate retry-after reflects the longest blocked window") {
                repeat(5) {
                    sql.update("INSERT INTO support_rate_events(key_hash,kind,occurred_at) VALUES (?,'WRITE',?)", owner, Timestamp.from(Instant.now().minusSeconds(7200)))
                }
                val limited = shouldThrow<SupportLimitException> { submit() }
                (limited.retryAfterSeconds in 79198..79200) shouldBe true
            }
            Then("retry-after includes an IP block even when the account minute window is also full") {
                submit()
                repeat(29) {
                    sql.update("INSERT INTO support_rate_events(key_hash,kind,occurred_at) VALUES (?,'IP',?)", ip, Timestamp.from(Instant.now().minusSeconds(120)))
                }
                val limited = shouldThrow<SupportLimitException> { submit(problem = SupportProblem.WRONG_CONTENT) }
                (limited.retryAfterSeconds in 3478..3480) shouldBe true
            }
            Then("closure starts a stable clock, blocks queued and leased work, and reopening clears it") {
                val ticket = submit()
                val claim = atomic { repository.claim() }!!
                atomic { repository.reply(ticket.id, "RESOLVED", com.kgd.member.domain.support.SupportStatus.CLOSED) }
                val closed = sql.queryForObject("SELECT closed_at FROM support_requests WHERE id=?", Timestamp::class.java, ticket.id)
                atomic { repository.reply(ticket.id, "RESOLVED", com.kgd.member.domain.support.SupportStatus.CLOSED) }
                sql.queryForObject("SELECT closed_at FROM support_requests WHERE id=?", Timestamp::class.java, ticket.id) shouldBe closed
                atomic { repository.claim() } shouldBe null
                atomic { repository.complete(ticket.id, claim.leaseToken, "NOTIFY_OPERATOR", false) } shouldBe false
                atomic { repository.reply(ticket.id, "INVESTIGATING", com.kgd.member.domain.support.SupportStatus.OPEN) }
                sql.queryForObject("SELECT closed_at FROM support_requests WHERE id=?", Timestamp::class.java, ticket.id) shouldBe null
                atomic { repository.claim() }?.ticket?.id shouldBe ticket.id
            }
            Then("retention deletes only closed tickets whose closed clock is at least ninety days old") {
                val ticket = submit()
                val old = Timestamp.from(Instant.now().minusSeconds(91L * 86400))
                sql.update("UPDATE support_requests SET created_at=?", old)
                atomic { repository.cleanup() }
                sql.queryForObject("SELECT COUNT(*) FROM support_requests", Int::class.java) shouldBe 1
                sql.update("UPDATE support_requests SET status='CLOSED',closed_at=NULL")
                atomic { repository.cleanup() }
                sql.queryForObject("SELECT COUNT(*) FROM support_requests", Int::class.java) shouldBe 1
                (sql.queryForObject("SELECT closed_at FROM support_requests WHERE id=?", Timestamp::class.java, ticket.id)!!.toInstant() > Instant.now().minusSeconds(5)) shouldBe true
                sql.update("UPDATE support_requests SET closed_at=?", old)
                atomic { repository.cleanup() }
                sql.queryForObject("SELECT COUNT(*) FROM support_requests", Int::class.java) shouldBe 0
            }
            Then("legacy category combinations remain readable but cannot be submitted anew") {
                val ticket = submit()
                sql.update("UPDATE support_requests SET category='ADVERTISING' WHERE id=?", ticket.id)
                atomic { repository.detail(ticket.id, owner, owner) }?.submission?.category shouldBe SupportCategory.ADVERTISING
                shouldThrow<IllegalArgumentException> { atomic { repository.submit(owner, ip, submission(category = SupportCategory.ADVERTISING)) } }
                atomic { repository.setGrants(owner, SupportGrants(attachments = true)) } shouldBe SupportGrants(attachments = true)
            }
            Then("trusted and admin hour and day limits are independent rolling windows") {
                for ((administrator, hour, day) in listOf(Triple(false, 10, 30), Triple(true, 20, 50))) {
                    atomic { repository.setGrants(owner, SupportGrants(autoFix = !administrator)) }
                    for ((maximum, age) in listOf(hour to 120L, day to 7200L)) {
                        sql.update("DELETE FROM support_rate_events")
                        repeat(maximum) {
                            sql.update("INSERT INTO support_rate_events(key_hash,kind,occurred_at) VALUES (?,'WRITE',?)", owner, Timestamp.from(Instant.now().minusSeconds(age)))
                        }
                        shouldThrow<SupportLimitException> { atomic { repository.submit(owner, ip, submission(), administrator = administrator) } }
                    }
                }
            }
            Then("retention cleanup bounds each deletion batch to one thousand") {
                val old = Timestamp.from(Instant.now().minusSeconds(91L * 86400))
                repeat(1001) {
                    sql.update("INSERT INTO support_requests(id,owner_key,service,page_key,category,problem,status,created_at,next_attempt,closed_at) VALUES (?,?, 'portal','home','BUG','OTHER','CLOSED',?,?,?)", UUID.randomUUID().toString(), owner, old, old, old)
                }
                atomic { repository.cleanup() }
                sql.queryForObject("SELECT COUNT(*) FROM support_requests", Int::class.java) shouldBe 1
            }
            Then("V5 backfills historical closed tickets from migration time and indexes the clock") {
                val historical = JdbcDataSource().apply { setURL("jdbc:h2:mem:support-historical;MODE=MySQL;DB_CLOSE_DELAY=-1") }
                val db = JdbcTemplate(historical)
                ResourceDatabasePopulator(ClassPathResource("memberdb/migration/V4__private_support.sql")).execute(historical)
                val old = Timestamp.from(Instant.now().minusSeconds(365L * 86400))
                db.update("INSERT INTO support_requests(id,owner_key,service,page_key,category,problem,status,created_at,next_attempt) VALUES (?,?, 'portal','home','BUG','OTHER','CLOSED',?,?)", UUID.randomUUID().toString(), owner, old, old)
                ResourceDatabasePopulator(ClassPathResource("memberdb/migration/V5__support_closed_retention.sql")).execute(historical)
                val clock = db.queryForObject("SELECT closed_at FROM support_requests", Timestamp::class.java)!!.toInstant()
                (clock > Instant.now().minusSeconds(5)) shouldBe true
                db.queryForObject("SELECT COUNT(*) FROM INFORMATION_SCHEMA.INDEXES WHERE INDEX_NAME='SUPPORT_CLOSED_RETENTION'", Int::class.java) shouldBe 1
            }
        }
    })
