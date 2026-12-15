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
            Then("every category accepts exactly its registered problem codes") {
                SupportCategory.entries.forEach { category ->
                    SupportProblem.entries.forEach { problem ->
                        val submission = SupportSubmission("portal", "home", category, problem)
                        if (problem in SupportPolicy.PROBLEMS.getValue(category)) submission.validate()
                        else shouldThrow<IllegalArgumentException> { submission.validate() }
                    }
                }
            }
            Then("role tiers have fixed category lengths and rolling successful-write ceilings") {
                SupportPolicy.writeLimits().windows() shouldBe listOf(60L to 1, 3600L to 3, 86400L to 5)
                SupportPolicy.writeLimits(true).windows() shouldBe listOf(60L to 3, 3600L to 10, 86400L to 30)
                SupportPolicy.writeLimits(false, true).windows() shouldBe listOf(60L to 5, 3600L to 20, 86400L to 50)
                SupportCategory.entries.forEach { category ->
                    val normal = SupportPolicy.textLimits(category)
                    val elevated = SupportPolicy.textLimits(category, true)
                    normal.titleMax shouldBe elevated.titleMax
                    val atLimit = SupportText.create("😀".repeat(normal.titleMax), "😀".repeat(normal.bodyMax))
                    atLimit.validate(normal)
                    shouldThrow<IllegalArgumentException> { SupportText.create(atLimit.title, atLimit.body + "😀").validate(normal) }
                    SupportText.create(atLimit.title, "😀".repeat(elevated.bodyMax)).validate(elevated)
                }
            }
        }
    })
