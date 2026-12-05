package com.kgd.ranking

import com.kgd.ranking.application.cafe.port.CafeShortcutCountsPort
import com.kgd.ranking.application.cafe.service.*
import com.kgd.ranking.domain.cafe.model.CafeShortcut
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import io.kotest.assertions.throwables.shouldThrow
import java.time.Clock
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneOffset

class CafeShortcutServiceTest : BehaviorSpec({
    val data=mutableMapOf<LocalDate,MutableMap<String,Long>>()
    val port=object:CafeShortcutCountsPort {
        override fun read(day:LocalDate)=data[day].orEmpty()
        override fun increment(day:LocalDate,field:String):Boolean { val counts=data.getOrPut(day){mutableMapOf()};counts[field]=(counts[field]?:0)+1;return true }
    }
    fun at(time:String)=Clock.fixed(Instant.parse(time),ZoneOffset.UTC)
    beforeTest { data.clear() }
    Given("shared committed-search and shortcut counters") {
        Then("reads previous KST calendar day and never today's shifting counts") {
            val service=CafeShortcutService(port)
            service.record("green-tea",CafeShortcutAction.SEARCH,at("2026-12-04T14:59:59Z"))
            service.record("green-tea",CafeShortcutAction.SHORTCUT,at("2026-12-04T14:59:59Z"))
            repeat(20){service.record("latte",CafeShortcutAction.SHORTCUT,at("2026-12-04T15:00:00Z"))}
            val ranking=service.ranking(at("2026-12-04T15:00:00Z"))
            ranking.asOf shouldBe LocalDate.parse("2026-12-04")
            ranking.source shouldBe "SHARED_DAILY"
            ranking.entries.first().key shouldBe "green-tea"
            ranking.entries.first().searchCount shouldBe 1
            ranking.entries.first().shortcutCount shouldBe 1
            ranking.entries shouldBe service.ranking(at("2026-12-05T14:59:59Z")).entries
        }
        Then("caps cardinality to known codes and separates missing data from unavailable") {
            val service=CafeShortcutService(port)
            val cold=service.ranking(at("2026-12-05T01:00:00Z"))
            cold.source shouldBe "COLD_START"
            cold.entries.map{it.key} shouldBe CafeShortcut.entries.map{it.key}
            shouldThrow<IllegalArgumentException>{service.record("raw private search",CafeShortcutAction.SEARCH)}
            data shouldBe emptyMap()
            val failed=CafeShortcutService(object:CafeShortcutCountsPort{override fun read(day:LocalDate):Map<String,Long>?=null;override fun increment(day:LocalDate,field:String)=false}).ranking(at("2026-12-05T01:00:00Z"))
            failed.source shouldBe "UNAVAILABLE"
            failed.entries.all{it.searchCount==null&&it.shortcutCount==null} shouldBe true
        }
        Then("orders combined action counts with deterministic ties and canonical aliases") {
            data[LocalDate.parse("2026-12-04")]=mutableMapOf("latte:SEARCH" to 1,"latte:SHORTCUT" to 2,"vanilla:SHORTCUT" to 3)
            val ranked=CafeShortcutService(port).ranking(at("2026-12-05T01:00:00Z"))
            ranked.entries.take(2).map{it.key} shouldBe listOf("latte","vanilla")
            listOf("말차","녹차","green tea","matcha latte","녹차라테").forEach{CafeShortcut.resolve(it) shouldBe CafeShortcut.GREEN}
            CafeShortcut.resolve("unregistered private query") shouldBe null
        }
    }
})
