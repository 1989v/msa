package com.kgd.gateway.filter

import org.springframework.beans.factory.annotation.Value
import org.springframework.data.redis.core.ReactiveStringRedisTemplate
import org.springframework.data.redis.core.script.DefaultRedisScript
import org.springframework.stereotype.Component
import reactor.core.publisher.Mono
import java.util.UUID
import javax.crypto.Mac
import javax.crypto.spec.SecretKeySpec

@Component
class SupportWriteAttemptStore(
    private val redis: ReactiveStringRedisTemplate,
    @Value("\${support.ip-secret:\${SUPPORT_IP_SECRET:}}") private val secret: String,
) {
    data class Decision(val code: String? = null, val retryAfter: Long = 0)

    fun account(userId: String, admin: Boolean): Mono<Decision> =
        record(if (admin) "admin" else "account", userId, if (admin) 30 else 20, if (admin) 60 else 600, if (admin) 0 else 3600)

    fun ip(ipKey: String): Mono<Decision> = record("ip", ipKey, 60, 60, 0)

    private fun record(domain: String, identity: String, limit: Int, window: Int, cooldown: Int): Mono<Decision> = Mono.defer {
        if (secret.length < 32) return@defer Mono.error(IllegalStateException("Support limiter unavailable"))
        val digest = Mac.getInstance("HmacSHA256").run {
            init(SecretKeySpec(secret.toByteArray(Charsets.UTF_8), "HmacSHA256"))
            doFinal("support-attempt-$domain:$identity".toByteArray(Charsets.UTF_8)).joinToString("") { "%02x".format(it) }
        }
        // Each identity's window and cooldown share a Redis Cluster slot without storing that identity.
        val prefix = "support:{$digest}"
        redis.execute(SCRIPT, listOf("$prefix:window", "$prefix:cooldown"), listOf(limit.toString(), window.toString(), cooldown.toString(), UUID.randomUUID().toString()))
            .next()
            .switchIfEmpty(Mono.error(IllegalStateException("Support limiter unavailable")))
            .map { result ->
                when {
                    result < 0 -> Decision("SUPPORT_WRITE_SUSPENDED", -result)
                    result > 0 -> Decision("SUPPORT_RATE_LIMIT", result)
                    else -> Decision()
                }
            }
    }

    companion object {
        // Redis TIME avoids clock skew; a cooldown read never extends its original expiry.
        internal val SCRIPT = DefaultRedisScript(
            """
            local blocked = redis.call('TTL', KEYS[2])
            if blocked >= 0 then return -math.max(1, blocked) end
            local t = redis.call('TIME')
            local now = tonumber(t[1]) * 1000 + math.floor(tonumber(t[2]) / 1000)
            local window = tonumber(ARGV[2]) * 1000
            redis.call('ZREMRANGEBYSCORE', KEYS[1], '-inf', now - window)
            local count = redis.call('ZCARD', KEYS[1])
            if tonumber(ARGV[3]) == 0 and count >= tonumber(ARGV[1]) then
                local first = redis.call('ZRANGE', KEYS[1], 0, 0, 'WITHSCORES')
                return math.max(1, math.ceil((tonumber(first[2]) + window - now) / 1000))
            end
            redis.call('ZADD', KEYS[1], now, ARGV[4])
            redis.call('EXPIRE', KEYS[1], ARGV[2])
            count = count + 1
            if count <= tonumber(ARGV[1]) then return 0 end
            if tonumber(ARGV[3]) > 0 then
                redis.call('SET', KEYS[2], '1', 'EX', ARGV[3], 'NX')
                return -math.max(1, redis.call('TTL', KEYS[2]))
            end
            local first = redis.call('ZRANGE', KEYS[1], 0, 0, 'WITHSCORES')
            return math.max(1, math.ceil((tonumber(first[2]) + window - now) / 1000))
            """.trimIndent(),
            Long::class.javaObjectType,
        )
    }
}
