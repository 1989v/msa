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
        beforeSpec { ResourceDatabasePopulator(ClassPathResource("memberdb/migration/V3__private_support.sql")).execute(source) }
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
                val different =
                    atomic { repository.submit(owner, ip, submission(), SupportText.create("문의 제목입니다", "첫 화면에서 다른 버튼을 눌렀는데 반응하지 않습니다")) }
                (different.id != first.id) shouldBe true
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
            Then("third distinct account submission within a minute is blocked") {
                submit(problem = SupportProblem.NOT_LOADING)
                submit(problem = SupportProblem.WRONG_CONTENT)
                shouldThrow<SupportLimitException> { submit(problem = SupportProblem.TOO_SLOW) }
            }
            Then("hour and day account ceilings are enforced independently") {
                repeat(5) {
                    sql.update(
                        "INSERT INTO support_rate_events(key_hash,kind,occurred_at) VALUES (?,'WRITE',?)",
                        owner,
                        Timestamp.from(Instant.now().minusSeconds(120)),
                    )
                }
                shouldThrow<SupportLimitException> { submit() }
                sql.update("DELETE FROM support_rate_events")
                repeat(10) {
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
                atomic { repository.setGrants(owner, SupportGrants(attachments = true)) }
                atomic { repository.complete(ticket.id, claim.leaseToken, "CHECK_LOADING", false) } shouldBe true
                atomic { repository.detail(ticket.id, owner, owner) }?.analysis shouldBe "NOTIFY_OPERATOR"
                repository.grants(owner) shouldBe SupportGrants(attachments = true, autoFix = false)
            }
            Then("advertising stays notify only despite both account grants") {
                atomic { repository.setGrants(owner, SupportGrants(true, true)) }
                val ticket = atomic { repository.submit(owner, ip, submission(category = SupportCategory.ADVERTISING)) }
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
                atomic { repository.setGrants(owner, SupportGrants(true, true)) }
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
        }
    })
