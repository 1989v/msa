package com.kgd.ranking.application.cafe.service

import com.kgd.ranking.application.cafe.dto.*
import java.net.URI
import java.time.LocalDate
import java.time.ZoneId

/** Explicit source facts only. This projection never grants menu eligibility. */
object CafeCollectionProjection {
    private val hosts = mapOf(
        "starbucks" to setOf("starbucks.co.kr", "shinsegaegroupnewsroom.com"),
        "coffeebean" to setOf("coffeebeankorea.com"), "mammoth" to setOf("mmthcoffee.com"),
        "paulbassett" to setOf("baristapaulbassett.co.kr"))
    private val milkTypes = setOf("low-fat", "lactose-free", "soy", "almond", "oat")
    private val states = setOf("ok", "partial", "review", "failed", "unknown")
    fun of(value: CafeRefreshObservation): CafeCollectionBrand {
        val r = value.result
        val today = LocalDate.now(ZoneId.of("Asia/Seoul"))
        fun date(value: Any?): LocalDate? = runCatching { LocalDate.parse(value as String) }.getOrNull()?.takeIf { it.year >= 2020 && !it.isAfter(today) }
        val options = value.observations.mapNotNull { o ->
            val historicalPolicy = o["kind"] == "brand-policy" && o["status"] == "verified" && o["temporalScope"] == "historical"
            if (o["kind"] != "milk_scope_observation" && !historicalPolicy) return@mapNotNull null
            if (o["appliesToRequestedBrand"] == false || (o["subjectBrandSlug"] != null && o["subjectBrandSlug"] != r.brandSlug)) return@mapNotNull null
            val scope = o["scope"] as? String ?: return@mapNotNull null
            if (scope !in setOf("brand", "store", "product")) return@mapNotNull null
            val availability = if (historicalPolicy) "historical-campaign-statement" else o["observedAvailability"] as? String
            if (availability !in setOf("listed-at-store", "historical-campaign-statement", "brand-option-statement", "current-official-faq", "named-product-statement", "historical-named-product")) return@mapNotNull null
            if (availability == "listed-at-store" && scope != "store") return@mapNotNull null
            val types = ((o[if (historicalPolicy) "options" else "observedOptions"] as? List<*>)?.filterIsInstance<String>() ?: emptyList()).filter { it in milkTypes }.distinct()
            if (types.isEmpty()) return@mapNotNull null
            val checked = date(o["checkedAt"]) ?: return@mapNotNull null
            val published = date(o["sourcePublishedAt"])
            if (availability in setOf("historical-campaign-statement", "named-product-statement", "historical-named-product") && published == null) return@mapNotNull null
            val url = o["sourceUrl"] as? String ?: return@mapNotNull null
            val uri = runCatching { URI(url) }.getOrNull() ?: return@mapNotNull null
            val host = uri.host?.lowercase()?.removePrefix("www.")
            if (uri.scheme != "https" || uri.userInfo != null || uri.port !in listOf(-1, 443) || host !in hosts[r.brandSlug].orEmpty() || url.length > 2000) return@mapNotNull null
            val storeId = (o["storeId"] as? String)?.takeIf { it.matches(Regex("[A-Za-z0-9-]{1,50}")) }
            if (scope == "store" && storeId == null) return@mapNotNull null
            val name = (o["storeName"] as? String)?.takeIf { it.length in 1..100 && it.none(Char::isISOControl) }
            val coverage = (o["coverage"] as? String)?.takeIf { it in setOf("single-official-store", "original-mammoth-brand-only", "crown-order-selected-drinks") }
            val menuName = (o["menuName"] as? String)?.takeIf { it.length in 1..100 && it.none(Char::isISOControl) }
            if (scope == "product" && (availability !in setOf("named-product-statement", "historical-named-product") || menuName == null)) return@mapNotNull null
            if (availability in setOf("named-product-statement", "historical-named-product") && scope != "product") return@mapNotNull null
            CafeCollectionOption(scope, types, requireNotNull(availability), checked, published, url, storeId, name, coverage, menuName)
        }.distinct().take(12)
        return CafeCollectionBrand(r.brandSlug, r.finishedAt, r.menuStatus.takeIf { it in states } ?: "unknown",
            r.milkStatus.takeIf { it in states } ?: "unknown", r.changedRows.coerceAtLeast(0), r.publishedMilk.coerceAtLeast(0), options)
    }
}
