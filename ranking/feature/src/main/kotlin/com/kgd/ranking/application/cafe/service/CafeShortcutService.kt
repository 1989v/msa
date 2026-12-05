package com.kgd.ranking.application.cafe.service

import com.kgd.ranking.application.cafe.port.CafeShortcutCountsPort
import com.kgd.ranking.domain.cafe.model.CafeShortcut
import org.springframework.stereotype.Service
import java.time.Clock
import java.time.LocalDate
import java.time.ZoneId

enum class CafeShortcutAction { SEARCH, SHORTCUT }
data class CafeShortcutEntry(val key: String, val label: String, val query: String, val aliases: List<String>, val searchCount: Long?, val shortcutCount: Long?)
data class CafeShortcutRanking(val source: String, val asOf: LocalDate, val entries: List<CafeShortcutEntry>)

@Service
class CafeShortcutService(private val counts: CafeShortcutCountsPort) {
    fun ranking(clock: Clock = Clock.systemUTC()): CafeShortcutRanking {
        val day = LocalDate.now(clock.withZone(SEOUL)).minusDays(1)
        val totals = counts.read(day)
        fun count(term: CafeShortcut, action: CafeShortcutAction) = totals?.get("${term.key}:${action.name}")?.coerceIn(0, MAX_COUNT) ?: 0L
        val ordered = CafeShortcut.entries.sortedWith(compareByDescending<CafeShortcut> { count(it, CafeShortcutAction.SEARCH) + count(it, CafeShortcutAction.SHORTCUT) }.thenBy { it.ordinal })
        val source = when { totals == null -> "UNAVAILABLE"; ordered.any { count(it, CafeShortcutAction.SEARCH) + count(it, CafeShortcutAction.SHORTCUT) > 0 } -> "SHARED_DAILY"; else -> "COLD_START" }
        return CafeShortcutRanking(source, day, ordered.map { CafeShortcutEntry(it.key, it.label, it.query, it.aliases, if (totals == null) null else count(it, CafeShortcutAction.SEARCH), if (totals == null) null else count(it, CafeShortcutAction.SHORTCUT)) })
    }
    fun record(key: String, action: CafeShortcutAction, clock: Clock = Clock.systemUTC()): Boolean {
        val term = requireNotNull(CafeShortcut.fromKey(key)) { "Unsupported shortcut" }
        return counts.increment(LocalDate.now(clock.withZone(SEOUL)), "${term.key}:${action.name}")
    }
    companion object {
        val SEOUL: ZoneId = ZoneId.of("Asia/Seoul")
        const val MAX_COUNT = 1_000_000L
    }
}
