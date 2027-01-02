package com.kgd.member.domain.support

import java.time.Instant

enum class SupportCategory { BUG, IMPROVEMENT, USAGE, PARTNERSHIP, ADVERTISING }

enum class SupportProblem { NOT_LOADING, WRONG_CONTENT, HARD_TO_USE, TOO_SLOW, MISSING_FEATURE, AD_PLACEMENT, OTHER }

enum class SupportStatus { OPEN, REVIEWED, ANSWERED, CLOSED }

data class SupportTarget(
    val service: String,
    val page: String,
) {
    init {
        require(service in SERVICES && (page in PAGES || (service == "game" && page in GAME_PAGES))) { "Invalid support target" }
    }

    companion object {
        val SERVICES = setOf("portal", "game", "place", "blog", "rank", "deal", "shop", "quant", "gifticon", "account")
        val GAME_PAGES =
            setOf(
                "game:abyss-drill",
                "game:abyssal-crown",
                "game:acid-rain",
                "game:aero-vendetta",
                "game:age-of-siege",
                "game:alley-pool",
                "game:archer-outbreak",
                "game:arena",
                "game:arena-real",
                "game:ashen-warband",
                "game:bankshot-poc",
                "game:beat-dojo",
                "game:bee-guard",
                "game:block-burst",
                "game:bracket-battle",
                "game:breeze-links",
                "game:card-flip",
                "game:cave-glide",
                "game:circle-trace",
                "game:cliff-climber",
                "game:cog-foundry",
                "game:coin-corgi",
                "game:crate-shift",
                "game:crimson-ravine",
                "game:curfew-siren",
                "game:dawn-ward",
                "game:deadline",
                "game:depth-delver",
                "game:dice-citadel",
                "game:drift-continent",
                "game:duel-defense",
                "game:echo-duel",
                "game:element-pilgrim",
                "game:ember-temple",
                "game:epoch-of-nations",
                "game:frost-outpost",
                "game:gate-holdout",
                "game:gear-bastion",
                "game:golden-forge",
                "game:gwiyahaeng",
                "game:hand-alchemy",
                "game:hero-dispatch",
                "game:hoop-order",
                "game:infinity-step",
                "game:infinity-tower",
                "game:iron-vanguard",
                "game:ladder-draw",
                "game:landslide",
                "game:last-lift",
                "game:last-one",
                "game:marble-race",
                "game:marine-command",
                "game:midnight-tide",
                "game:mine-pioneer",
                "game:monster-tamer",
                "game:moon-angler",
                "game:neon-drifter",
                "game:nether-return",
                "game:nine-bells",
                "game:nova-strike",
                "game:number-garden",
                "game:outlaw-frontier",
                "game:overworld-quest",
                "game:pixel-logic",
                "game:pixel-mine",
                "game:quad-weave",
                "game:raging-fist-saga",
                "game:random-card-defense",
                "game:random-tower-defense",
                "game:ranger-outpost",
                "game:relic-heir",
                "game:rift-front",
                "game:rope-works",
                "game:royal-grid",
                "game:rune-merge",
                "game:rustline-hold",
                "game:serpent-legion",
                "game:seven-seconds",
                "game:sheath-watch",
                "game:sketch-sleuth",
                "game:snake",
                "game:spud-arena",
                "game:starlight-farm",
                "game:stone-sage",
                "game:storm-corridor",
                "game:sum-trail",
                "game:table-derby",
                "game:territory",
                "game:territory-curve",
                "game:territory-lab",
                "game:twin-banner-defense",
                "game:wall-breaker",
                "game:windwake",
                "game:woodland-haven",
                "game:word-warden",
                "game:zombie-lane",
                "game:zombie-march",
            )
        val PAGES = setOf("service", "home", "list", "detail", "search", "favorites", "login", "other")
    }
}

data class SupportSubmission(
    val service: String,
    val page: String,
    val category: SupportCategory,
    val problem: SupportProblem,
) {
    init {
        SupportTarget(service, page)
    }

    fun validate() {
        SupportTarget(service, page)
        require(problem in SupportPolicy.PROBLEMS.getValue(category)) { "Invalid support problem" }
    }
}

data class SupportGrants(
    val attachments: Boolean = false,
    val autoFix: Boolean = false,
)

data class SupportTicket(
    val id: String,
    val ownerKey: String,
    val submission: SupportSubmission,
    val status: SupportStatus,
    val createdAt: Instant,
    val reply: String? = null,
    val analysis: String? = null,
    val title: String? = null,
    val body: String? = null,
    val hasScreenshot: Boolean = false,
)

data class SupportClaim(
    val ticket: SupportTicket,
    val leaseToken: String,
    val autoFixAllowed: Boolean,
)

object SupportPolicy {
    val WRITE_WINDOWS = listOf(60L to 1, 3600L to 3, 86400L to 5)
    val PROBLEMS = mapOf(
        SupportCategory.BUG to setOf(SupportProblem.NOT_LOADING, SupportProblem.WRONG_CONTENT, SupportProblem.TOO_SLOW, SupportProblem.OTHER),
        SupportCategory.IMPROVEMENT to setOf(SupportProblem.MISSING_FEATURE, SupportProblem.HARD_TO_USE, SupportProblem.OTHER),
        SupportCategory.USAGE to setOf(SupportProblem.HARD_TO_USE, SupportProblem.OTHER),
        SupportCategory.PARTNERSHIP to setOf(SupportProblem.OTHER),
        SupportCategory.ADVERTISING to setOf(SupportProblem.AD_PLACEMENT, SupportProblem.OTHER),
    )

    fun writeLimits(trusted: Boolean = false, administrator: Boolean = false) = when {
        administrator -> SupportWriteLimits(5, 20, 50)
        trusted -> SupportWriteLimits(3, 10, 30)
        else -> SupportWriteLimits(1, 3, 5)
    }

    fun textLimits(category: SupportCategory, elevated: Boolean = false) = SupportTextLimits(
        titleMax = if (category in setOf(SupportCategory.BUG, SupportCategory.IMPROVEMENT, SupportCategory.USAGE)) 80 else 100,
        bodyMax = when (category) {
            SupportCategory.BUG -> if (elevated) 5000 else 2000
            SupportCategory.IMPROVEMENT -> if (elevated) 5000 else 1000
            SupportCategory.USAGE -> if (elevated) 3000 else 1000
            SupportCategory.ADVERTISING, SupportCategory.PARTNERSHIP -> if (elevated) 3000 else 2000
        },
    )
    val READ_WINDOWS = listOf(60L to 60)
    val IP_WINDOWS = listOf(3600L to 30)
    const val DUPLICATE_SECONDS = 600L
    val REPLIES = setOf("RECEIVED", "INVESTIGATING", "PLANNED", "RESOLVED", "NEEDS_REVIEW", "DECLINED")
    val RESULTS =
        setOf(
            "NOTIFY_OPERATOR",
            "LOW_RISK_SUGGESTION",
            "CHECK_LOADING",
            "CHECK_CONTENT",
            "REVIEW_NAVIGATION",
            "PROFILE_PERFORMANCE",
            "EVALUATE_FEATURE",
            "REVIEW_PENDING",
            "REVIEW_REQUIRED",
        )

    fun autoFixAllowed(
        grants: SupportGrants,
        submission: SupportSubmission,
    ) = grants.autoFix && submission.category in setOf(SupportCategory.BUG, SupportCategory.IMPROVEMENT)
}

class SupportLimitException(val retryAfterSeconds: Long = 60) : RuntimeException("Support request limit exceeded")

data class SupportAccountGrants(val ownerKey: String, val attachments: Boolean, val autoFix: Boolean)
