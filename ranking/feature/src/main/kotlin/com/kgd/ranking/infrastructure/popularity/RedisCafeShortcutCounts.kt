package com.kgd.ranking.infrastructure.popularity

import com.kgd.ranking.application.cafe.port.CafeShortcutCountsPort
import org.springframework.data.redis.core.StringRedisTemplate
import org.springframework.data.redis.core.script.DefaultRedisScript
import org.springframework.stereotype.Component
import java.time.LocalDate

/** Reuses the host's shared Redis. 16 fixed fields/day, 3-day TTL; no identities or raw-query ledger. */
@Component
class RedisCafeShortcutCounts(private val redis: StringRedisTemplate) : CafeShortcutCountsPort {
    override fun read(day: LocalDate): Map<String, Long>? = runCatching {
        redis.opsForHash<String, String>().entries(key(day)).mapValues { (_, count) -> count.toLongOrNull() ?: 0L }
    }.getOrNull()
    override fun increment(day: LocalDate, field: String): Boolean = runCatching {
        (redis.execute(INCREMENT, listOf(key(day)), field) ?: 0) > 0
    }.getOrDefault(false)
    companion object {
        fun key(day: LocalDate) = "cafe:shortcut-counts:v1:$day"
        // Increment and expiry are one operation: crashes cannot leave an immortal counter.
        val INCREMENT = DefaultRedisScript<Long>("""
            local total = tonumber(redis.call('HGET', KEYS[1], '_total') or '0')
            if total >= 100000 then return 0 end
            redis.call('HINCRBY', KEYS[1], '_total', 1)
            local count = tonumber(redis.call('HGET', KEYS[1], ARGV[1]) or '0')
            if count < 1000000 then count = redis.call('HINCRBY', KEYS[1], ARGV[1], 1) end
            redis.call('EXPIRE', KEYS[1], 259200)
            return count
        """.trimIndent(), Long::class.java)
    }
}
