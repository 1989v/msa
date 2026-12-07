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
        "paulbassett" to setOf("baristapaulbassett.co.kr"), "ediya" to setOf("ediya.com"))
    private val milkTypes = setOf("low-fat", "lactose-free", "soy", "almond", "oat")
    private val states = setOf("ok", "partial", "review", "failed", "unknown")
    fun fresh(value: CafeCollectionBrand): CafeCollectionBrand {
        val today = LocalDate.now(ZoneId.of("Asia/Seoul"))
        return value.copy(options = value.options.filter {
            it.scope != "store" || (!it.checkedAt.isAfter(today) && !it.checkedAt.isBefore(today.minusDays(21)))
        })
    }
    fun of(value: CafeRefreshObservation, previous: CafeCollectionBrand? = null): CafeCollectionBrand {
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
            if (r.brandSlug == "ediya" && (uri.path != "/C/contents/media.html" || uri.rawQuery != "tb_name=media&bbs_section=view&idx=569" ||
                    scope != "product" || availability != "historical-named-product" || published != LocalDate.parse("2023-03-14"))) return@mapNotNull null
            val storeId = (o["storeId"] as? String)?.takeIf { it.matches(Regex("[A-Za-z0-9-]{1,50}")) }
            if (scope == "store" && storeId == null) return@mapNotNull null
            val name = (o["storeName"] as? String)?.takeIf { it.length in 1..100 && it.none(Char::isISOControl) }
            val coverage = (o["coverage"] as? String)?.takeIf { it in setOf("single-official-store", "original-mammoth-brand-only", "crown-order-selected-drinks", "discovered-official-store-listings", "brand-newsroom-linked-report") }
            val menuName = (o["menuName"] as? String)?.takeIf { it.length in 1..100 && it.none(Char::isISOControl) }
            if (r.brandSlug == "ediya" && (coverage != "brand-newsroom-linked-report" || types != listOf("oat") ||
                    menuName !in setOf("카페라떼", "바닐라라떼", "토피넛라떼"))) return@mapNotNull null
            if (scope == "product" && (availability !in setOf("named-product-statement", "historical-named-product") || menuName == null)) return@mapNotNull null
            if (availability in setOf("named-product-statement", "historical-named-product") && scope != "product") return@mapNotNull null
            val storeUrl = (o["storeUrl"] as? String)?.takeIf { link ->
                val target = runCatching { URI(link) }.getOrNull()
                scope == "store" && target?.scheme == "https" && target.userInfo == null && target.port in listOf(-1, 443) &&
                    target.host?.lowercase()?.removePrefix("www.") in hosts[r.brandSlug].orEmpty() && link.length <= 2000
            }
            CafeCollectionOption(scope, types, requireNotNull(availability), checked, published, url, storeId, name, coverage, menuName, storeUrl)
        }.distinct()
        val removedStores = (value.details["storesWithoutSoy"] as? List<*>)?.filterIsInstance<String>().orEmpty().toSet()
        val retainStores = value.details["storeCoverage"] == "partial-official-listings" || r.milkStatus in setOf("partial", "failed", "unknown")
        val priorStores = if (retainStores && previous?.brandSlug == r.brandSlug) previous.options.filter {
            it.scope == "store" && it.storeId !in removedStores && options.none { fresh -> fresh.scope == "store" && fresh.storeId == it.storeId }
        } else emptyList()
        val current = options + priorStores
        return fresh(CafeCollectionBrand(r.brandSlug, r.finishedAt, r.menuStatus.takeIf { it in states } ?: "unknown",
            r.milkStatus.takeIf { it in states } ?: "unknown", r.changedRows.coerceAtLeast(0), r.publishedMilk.coerceAtLeast(0), current))
    }
}
