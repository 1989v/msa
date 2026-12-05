package com.kgd.ranking.application.cafe.port

import java.time.LocalDate

interface CafeShortcutCountsPort {
    /** null means unavailable, empty means a verified cold day. */
    fun read(day: LocalDate): Map<String, Long>?
    fun increment(day: LocalDate, field: String): Boolean
}
