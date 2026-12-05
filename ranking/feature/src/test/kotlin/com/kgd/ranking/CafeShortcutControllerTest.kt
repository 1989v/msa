package com.kgd.ranking

import com.kgd.ranking.application.cafe.port.CafeShortcutCountsPort
import com.kgd.ranking.application.cafe.service.*
import com.kgd.ranking.presentation.controller.*
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import org.springframework.mock.web.MockHttpServletRequest
import java.time.LocalDate

class CafeShortcutControllerTest : BehaviorSpec({
    val port=object:CafeShortcutCountsPort{override fun read(day:LocalDate)=emptyMap<String,Long>();override fun increment(day:LocalDate,field:String)=true}
    Given("public, identity-free counter admission") {
        Then("direct traffic has a constant-memory cap even if gateway Redis fails open") {
            val controller=CafeShortcutController(CafeShortcutService(port))
            (1..20).count { controller.admit(1000) } shouldBe 20
            controller.admit(1000) shouldBe false
            controller.admit(2000) shouldBe true
        }
        Then("crawlers and cross-site submissions are discarded") {
            val controller=CafeShortcutController(CafeShortcutService(port))
            val bot=MockHttpServletRequest().apply{addHeader("User-Agent","Googlebot")}
            controller.record(CafeShortcutUse("latte",CafeShortcutAction.SEARCH),bot).data shouldBe false
            val crossSite=MockHttpServletRequest().apply{addHeader("Sec-Fetch-Site","cross-site")}
            controller.record(CafeShortcutUse("latte",CafeShortcutAction.SHORTCUT),crossSite).data shouldBe false
        }
    }
})
