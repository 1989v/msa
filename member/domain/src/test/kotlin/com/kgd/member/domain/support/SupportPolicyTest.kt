package com.kgd.member.domain.support

import io.kotest.assertions.throwables.shouldThrow
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe

class SupportPolicyTest :
    BehaviorSpec({
        Given("structured support privacy and execution policy") {
            Then("unknown pages, private games and mismatched concrete targets are rejected") {
                shouldThrow<IllegalArgumentException> { SupportTarget("game", "game:deep-night") }
                shouldThrow<IllegalArgumentException> { SupportTarget("portal", "game:deadline") }
                shouldThrow<IllegalArgumentException> { SupportTarget("game", "/games/deadline?email=secret") }
                SupportTarget("game", "game:deadline").page shouldBe "game:deadline"
            }
            Then("auto fix requires explicit permission and a positive category allowlist") {
                SupportCategory.entries.forEach { category ->
                    val submission = SupportSubmission("portal", "service", category, SupportProblem.OTHER)
                    SupportPolicy.autoFixAllowed(SupportGrants(), submission) shouldBe false
                    SupportPolicy.autoFixAllowed(SupportGrants(attachments = true), submission) shouldBe false
                    SupportPolicy.autoFixAllowed(SupportGrants(autoFix = true), submission) shouldBe
                        (category in setOf(SupportCategory.BUG, SupportCategory.IMPROVEMENT))
                }
            }
        }
    })
