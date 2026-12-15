package com.kgd.gateway.filter

import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import org.springframework.data.redis.connection.lettuce.LettuceConnectionFactory
import org.springframework.data.redis.core.ReactiveStringRedisTemplate
import reactor.core.publisher.Flux
import reactor.core.publisher.Mono
import java.net.ServerSocket
import java.nio.file.Files
import java.nio.file.Path
import java.time.Duration

class SupportWriteAttemptStoreTest : BehaviorSpec({
    fun <T : Any> Mono<T>.result(): T = requireNotNull(block(Duration.ofSeconds(10)))
    val binary = listOf("/opt/homebrew/bin/redis-server", "/usr/bin/redis-server").firstOrNull { Files.isExecutable(Path.of(it)) }
    val port = ServerSocket(0).use { it.localPort }
    var process: Process? = null
    var connection: LettuceConnectionFactory? = null
    lateinit var redis: ReactiveStringRedisTemplate
    lateinit var store: SupportWriteAttemptStore
    beforeSpec {
        if (binary != null) {
            process = ProcessBuilder(binary, "--bind", "127.0.0.1", "--port", port.toString(), "--save", "", "--appendonly", "no")
                .redirectOutput(ProcessBuilder.Redirect.DISCARD).redirectError(ProcessBuilder.Redirect.DISCARD).start()
            connection = LettuceConnectionFactory("127.0.0.1", port).also { it.afterPropertiesSet(); it.start() }
            redis = ReactiveStringRedisTemplate(requireNotNull(connection))
            redis.hasKey("support:test:startup")
                .retryWhen(reactor.util.retry.Retry.fixedDelay(30, Duration.ofMillis(50)))
                .block(Duration.ofSeconds(10))
            store = SupportWriteAttemptStore(redis, "s".repeat(32))
        }
    }
    afterSpec {
        connection?.destroy()
        process?.destroy()
        process?.waitFor()
    }
    Given("atomic support attempt policy in an isolated local Redis") {
        Then("concurrent account attempts accept exactly twenty and the twenty-first starts a fixed cooldown").config(enabled = binary != null) {
            val results = Flux.range(0, 40).flatMap({ store.account("account-concurrent", false) }, 40).collectList().result().toList()
            results.count { it.code == null } shouldBe 20
            results.count { it.code == "SUPPORT_WRITE_SUSPENDED" } shouldBe 20
            val keys = redis.keys("support:*").collectList().result()
            keys.none { "account-concurrent" in it } shouldBe true
            val cooldown = keys.single { it.endsWith(":cooldown") }
            redis.expire(cooldown, Duration.ofSeconds(123)).block()
            store.account("account-concurrent", false).result().retryAfter.let { it in 122..123 } shouldBe true
            redis.getExpire(cooldown).result().seconds.let { it in 122..123 } shouldBe true
            keys.forEach { redis.getExpire(it).result().isNegative shouldBe false }
        }
        Then("expired rolling-window members do not consume a fresh account budget").config(enabled = binary != null) {
            repeat(20) { store.account("rolling-account", false).result().code shouldBe null }
            val keys = redis.keys("support:*:window").collectList().result()
            val target = keys.single { redis.opsForZSet().size(it).block() == 20L }
            val entries = redis.opsForZSet().range(target, org.springframework.data.domain.Range.unbounded()).collectList().result()
            val stale = System.currentTimeMillis() - 601_000.0
            entries.forEach { redis.opsForZSet().add(target, it, stale).block() }
            store.account("rolling-account", false).result().code shouldBe null
            redis.opsForZSet().size(target).block() shouldBe 1L
        }
        Then("IP attempts cap storage at sixty and admin attempts are independent of submission cooldown").config(enabled = binary != null) {
            repeat(60) { store.ip("synthetic-ip-hmac").result().code shouldBe null }
            repeat(100) { store.ip("synthetic-ip-hmac").result().code shouldBe "SUPPORT_RATE_LIMIT" }
            val sizes = redis.keys("support:*:window").flatMap { redis.opsForZSet().size(it) }.collectList().result()
            sizes.max() shouldBe 60L
            repeat(21) { store.account("admin-independent", false).result() }
            repeat(30) { store.account("admin-independent", true).result().code shouldBe null }
            store.account("admin-independent", true).result().let {
                it.code shouldBe "SUPPORT_RATE_LIMIT"
                (it.retryAfter in 1..60) shouldBe true
            }
            store.account("admin-independent", false).result().code shouldBe "SUPPORT_WRITE_SUSPENDED"
        }
    }
})
