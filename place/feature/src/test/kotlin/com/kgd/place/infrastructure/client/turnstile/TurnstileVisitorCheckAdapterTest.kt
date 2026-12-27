package com.kgd.place.infrastructure.client.turnstile

import com.kgd.common.quota.ExternalApiProvider
import com.kgd.common.quota.InMemoryExternalApiQuotaLedger
import com.sun.net.httpserver.HttpServer
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.collections.shouldBeEmpty
import io.kotest.matchers.shouldBe
import java.net.InetSocketAddress
import java.util.concurrent.CopyOnWriteArrayList

/** Cloudflare 확인 계약 — 실제 HTTP 로 보내고, 서버가 받은 본문과 그 답에 따른 판정을 본다. */
class TurnstileVisitorCheckAdapterTest : BehaviorSpec({

    val received = CopyOnWriteArrayList<String>()
    var status = 200
    var answer = ""
    val server = HttpServer.create(InetSocketAddress("127.0.0.1", 0), 0).apply {
        createContext("/siteverify") { exchange ->
            received += exchange.requestBody.readBytes().decodeToString()
            val body = answer.toByteArray()
            exchange.responseHeaders.add("Content-Type", "application/json")
            exchange.sendResponseHeaders(status, body.size.toLong())
            exchange.responseBody.use { it.write(body) }
        }
        start()
    }
    afterSpec { server.stop(0) }

    var ledger = InMemoryExternalApiQuotaLedger()
    fun check(secret: String = "s3cret", port: Int = server.address.port) =
        TurnstileVisitorCheckAdapter(secret, "http://127.0.0.1:$port/siteverify", ledger)

    beforeTest {
        received.clear()
        status = 200
        answer = """{"success":true,"error-codes":[]}"""
        ledger = InMemoryExternalApiQuotaLedger()
    }

    Given("비밀 키가 있을 때") {
        Then("키와 확인 값을 보내고 Cloudflare 가 통과라고 하면 사람이다") {
            check().isPerson("tok en") shouldBe true
            received.single() shouldBe "secret=s3cret&response=tok+en"
            ledger.used(ExternalApiProvider.TURNSTILE) shouldBe 1
        }
        Then("통과가 아니면 사람이 아니다") {
            answer = """{"success":false,"error-codes":["timeout-or-duplicate"]}"""
            check().isPerson("token") shouldBe false
        }
        Then("비밀 키가 틀렸거나, 답이 오류이거나, 닿지 못하면 사람이 아니다") {
            status = 400
            answer = """{"success":false,"error-codes":["invalid-input-secret"]}"""
            check().isPerson("token") shouldBe false
            status = 500
            check().isPerson("token") shouldBe false
            check(port = 1).isPerson("token") shouldBe false
        }
        Then("확인 값이 없거나 지나치게 길면 묻지도 않는다") {
            listOf(null, "", " ", "a".repeat(2049)).forEach { check().isPerson(it) shouldBe false }
            received.shouldBeEmpty()
        }
        Then("하루 상한을 넘으면 묻지 않고 확인을 건너뛴다 — 상한을 채워 모두의 지도를 끌 수 없다") {
            ledger.tryAcquire(ExternalApiProvider.TURNSTILE, ExternalApiProvider.TURNSTILE.dailyLimit!!)
            check().isPerson("token") shouldBe true
            received.shouldBeEmpty()
        }
    }

    Given("비밀 키가 없을 때") {
        Then("확인을 켜지 않은 것이라 묻지 않고 통과시킨다") {
            check(secret = "").isPerson(null) shouldBe true
            received.shouldBeEmpty()
        }
    }
})
