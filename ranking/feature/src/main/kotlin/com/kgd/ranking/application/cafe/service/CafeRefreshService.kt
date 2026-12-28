package com.kgd.ranking.application.cafe.service

import com.kgd.ranking.application.admin.port.RankingAdminPort
import com.kgd.ranking.application.admin.usecase.CafeAdminIngestUseCase
import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.domain.cafe.model.*
import org.springframework.stereotype.Service
import java.math.BigDecimal
import java.security.MessageDigest
import java.time.LocalDate
import java.time.ZoneId

/** Incremental official observations never round-trip public/effective data into raw source rows. */
@Service
class CafeRefreshService(private val store: RankingAdminPort, private val ingest: CafeAdminIngestUseCase) : com.kgd.ranking.application.cafe.usecase.RefreshOfficialCafeUseCase {
    private val states = setOf("ok", "partial", "review", "failed", "unknown")
    private val numbers = CafeCorrectionProjection.numericFields
    private val texts = setOf("brandName", "menuNameEn", "sourceCategory", "servingBasis", "priceNote", "allergens", "notes", "sourceUrl")
    private fun stable(value: Any?): String = when (value) {
        null -> "null"
        is BigDecimal -> value.stripTrailingZeros().toPlainString()
        is Map<*, *> -> value.entries.sortedBy { it.key.toString() }.joinToString(prefix = "{", postfix = "}") { stable(it.key.toString()) + ":" + stable(it.value) }
        is Iterable<*> -> value.joinToString(prefix = "[", postfix = "]") { stable(it) }
        else -> value.toString().length.toString() + ":" + value.toString()
    }
    private fun digest(value: Any?) = MessageDigest.getInstance("SHA-256").digest(stable(value).toByteArray()).joinToString("") { "%02x".format(it) }
    private fun content(row: CafeDrink) = digest(listOf(row.brandSlug, row.brandName, row.menuName, row.menuNameEn, row.sourceCategory,
        row.temperature, row.sizeLabel, row.volumeMl, row.servingBasis, row.kcal, row.sugarG, row.sodiumMg, row.carbsG, row.fatG,
        row.satFatG, row.proteinG, row.caffeineMg, row.caffeineStatus, row.rawNutrition, row.priceKrw, row.priceNote, row.allergens, row.sourceUrl, row.notes))
    private fun validDate(date: LocalDate) = require(!date.isAfter(LocalDate.now(ZoneId.of("Asia/Seoul"))) && date.year >= 2020) { "Invalid observation date" }
    private fun input(row: CafeDrink) = CafeDrinkUpsertItem(brandSlug = row.brandSlug, brandName = row.brandName, menuName = row.menuName,
        menuNameEn = row.menuNameEn, sourceCategory = row.sourceCategory, temperature = row.temperature, sizeLabel = row.sizeLabel,
        volumeMl = row.volumeMl, servingBasis = row.servingBasis, kcal = row.kcal, sugarG = row.sugarG, sodiumMg = row.sodiumMg,
        carbsG = row.carbsG, fatG = row.fatG, satFatG = row.satFatG, proteinG = row.proteinG, caffeineMg = row.caffeineMg,
        caffeineStatus = row.caffeineStatus, rawNutrition = row.rawNutrition, priceKrw = row.priceKrw, priceNote = row.priceNote,
        allergens = row.allergens, sourceUrl = row.sourceUrl, checkedAt = row.checkedAt, notes = row.notes)
    private fun patch(source: CafeDrink, fields: Map<String, String?>, raw: Map<String, String>?, url: String, date: LocalDate): CafeDrink {
        require(fields.keys.all { it in numbers || it in texts || it == "priceKrw" }) { "Unknown or identity patch field" }
        fun n(key: String, old: BigDecimal?) = fields[key]?.toBigDecimal() ?: old
        fun t(key: String, old: String?) = fields[key]?.takeIf { it.isNotBlank() } ?: old
        return source.copy(brandName = t("brandName", source.brandName)!!, menuNameEn = t("menuNameEn", source.menuNameEn),
            sourceCategory = t("sourceCategory", source.sourceCategory), servingBasis = t("servingBasis", source.servingBasis),
            kcal = n("kcal", source.kcal), sugarG = n("sugarG", source.sugarG), caffeineMg = n("caffeineMg", source.caffeineMg),
            sodiumMg = n("sodiumMg", source.sodiumMg), carbsG = n("carbsG", source.carbsG), fatG = n("fatG", source.fatG),
            satFatG = n("satFatG", source.satFatG), proteinG = n("proteinG", source.proteinG), volumeMl = n("volumeMl", source.volumeMl),
            priceKrw = fields["priceKrw"]?.toInt() ?: source.priceKrw, priceNote = t("priceNote", source.priceNote),
            allergens = t("allergens", source.allergens), notes = t("notes", source.notes), sourceUrl = url, checkedAt = date,
            rawNutrition = source.rawNutrition + raw.orEmpty())
    }
    private fun same(a: BigDecimal?, b: BigDecimal?) = if (a == null || b == null) a == b else a.compareTo(b) == 0
    private fun normalized(value: String?) = java.text.Normalizer.normalize(value.orEmpty(), java.text.Normalizer.Form.NFKC).lowercase().filterNot { it.isWhitespace() || Character.isSpaceChar(it) }
    private fun detailedUrl(value: String): Boolean {
        val uri = java.net.URI(value)
        val query = uri.rawQuery.orEmpty().split("&").map { it.substringBefore("=").lowercase() }
        val path = uri.path.lowercase()
        if (listOf("list", "category", "nutrition").any { it in path }) return false
        if (query.any { it in setOf("dpid", "productseq", "productno", "goodsno", "productid", "menuid") }) return true
        return ("view" in path || "detail" in path) && query.any { it in setOf("idx", "seq", "id") }
    }
    private fun milkMatches(row: CafeDrink, milk: CafeRefreshMilk) = milk.drinkKey == CafeDrinkKey.of(row) && milk.sourceUrl == row.sourceUrl &&
        milk.temperature == row.temperature && milk.sizeLabel == row.sizeLabel && same(milk.volumeMl, row.volumeMl) &&
        same(milk.kcal, row.kcal) && same(milk.sugarG, row.sugarG) && same(milk.caffeineMg, row.caffeineMg) && milk.caffeineStatus == row.caffeineStatus.name

    override fun latest() = store.refreshBrands().map { it.copy(details = it.details.filterKeys { key -> key in setOf("cursor", "requestCount", "menuStatus", "milkStatus", "coverage") }, observations = it.observations.take(10)) }
    override fun run(runId: String, brand: String) = store.refresh(runId + ":" + brand)
    override fun refresh(request: CafeRefreshRequest): CafeRefreshResult {
        require(request.runId.matches(Regex("[A-Za-z0-9._-]{1,100}")) && request.brandSlug.matches(Regex("[a-z0-9-]{1,40}")))
        require(listOf(request.status, request.menuStatus, request.milkStatus).all { it in states })
        require(request.details["evidenceOnly"] != true || (request.rows.isEmpty() && request.milk.all { it.status == "native" })) { "Evidence-only batches contain native evidence only" }
        require(request.rows.size <= 5000 && request.milk.size <= 5000 && request.observations.size <= 1000 && request.observations.toString().length <= 4_000_000)
        val fingerprint = digest(listOf(request.brandSlug, request.status, request.menuStatus, request.milkStatus,
            request.rows.map { listOf(it.newRow?.toDomain()?.let(::content), it.newRow?.checkedAt, it.drinkKey, it.fields, it.rawNutrition, it.sourceUrl, it.checkedAt) }.sortedBy(::stable),
            request.milk.map { listOf(it.drinkKey, it.sourceUrl, it.checkedAt, it.status, it.options.sorted(), it.quote, it.scope, it.temperature, it.sizeLabel, it.volumeMl, it.kcal, it.sugarG, it.caffeineMg, it.caffeineStatus, it.nativeMilk, it.lactoseFreeRecipeKey, it.oatRecipeKey) }.sortedBy(::stable),
            request.observations.sortedBy(::stable), request.details))
        val runKey = request.runId + ":" + request.brandSlug
        return try { store.atomic(listOf(request.brandSlug)) {
            store.refresh(runKey)?.let { require(it.result.fingerprint == fingerprint) { "Run ID reused for different content" }; return@atomic it.result }
            val old = store.sourceBrand(request.brandSlug).associateBy(CafeDrinkKey::of)
            val errors = mutableListOf<String>(); val proposed = mutableListOf<CafeDrink>()
            if (request.menuStatus in setOf("ok", "partial")) request.rows.forEachIndexed { index, update ->
                try {
                    val row = if (update.newRow != null) {
                        require(update.drinkKey == null && update.fields.isEmpty())
                        val fresh = update.newRow.toDomain()
                        require(listOf(fresh.kcal, fresh.sugarG, fresh.caffeineMg).any { it != null }) { "Catalog-only discovery requires review" }
                        val existing = old[CafeDrinkKey.of(fresh)]
                        if (existing == null) {
                            val collision = old.values.any { row ->
                                normalized(row.temperature) == normalized(fresh.temperature) && normalized(row.sizeLabel) == normalized(fresh.sizeLabel) && row.caffeineStatus == fresh.caffeineStatus &&
                                    (normalized(row.menuName) == normalized(fresh.menuName) || (detailedUrl(fresh.sourceUrl) && row.sourceUrl == fresh.sourceUrl && same(row.volumeMl, fresh.volumeMl)))
                            }
                            require(!collision) { "Changed natural identity requires review" }
                            fresh
                        } else {
                            val values = mutableMapOf<String, String?>()
                            numbers.forEach { field -> CafeCorrectionProjection.value(fresh, field)?.let { values[field] = it } }
                            listOf("brandName" to fresh.brandName, "menuNameEn" to fresh.menuNameEn, "sourceCategory" to fresh.sourceCategory,
                                "servingBasis" to fresh.servingBasis, "priceNote" to fresh.priceNote, "allergens" to fresh.allergens, "notes" to fresh.notes).forEach { (key, value) -> if (value != null) values[key] = value }
                            fresh.priceKrw?.let { values["priceKrw"] = it.toString() }
                            patch(existing, values, fresh.rawNutrition, fresh.sourceUrl, fresh.checkedAt)
                        }
                    } else {
                        val existing = old[update.drinkKey] ?: error("Exact raw source key required")
                        require(update.fields.isNotEmpty() || !update.rawNutrition.isNullOrEmpty())
                        patch(existing, update.fields, update.rawNutrition, requireNotNull(update.sourceUrl), requireNotNull(update.checkedAt))
                    }
                    require(row.brandSlug == request.brandSlug); validDate(row.checkedAt); CafeCorrectionProjection.https(row.sourceUrl)
                    CafeCorrectionProjection.validateSource(row)
                    require(row.caffeineStatus != CaffeineStatus.UNDISCLOSED || row.caffeineMg == null) { "Undisclosed caffeine cannot be estimated" }
                    proposed += row
                } catch (_: RuntimeException) { errors += "row[$index]:review_invalid_or_unmatched" }
            }
            val duplicates = proposed.groupBy(CafeDrinkKey::of).filterValues { it.size > 1 }.keys
            val corrections = store.corrections().associateBy { it.drinkKey }
            var valid = proposed.filter { row ->
                val key = CafeDrinkKey.of(row)
                val held = corrections[key]?.fields?.any { (field, correction) ->
                    correction.state != "ACTIVE" || (if (correction.dependencies.isEmpty()) correction.baseline != CafeCorrectionProjection.baseline(row, field)
                    else correction.dependencies != CafeCorrectionProjection.dependencies(row, field))
                } == true
                if (held && old[key]?.let(::content) != content(row)) errors += "source_change_held_for_admin_review:$key"
                key !in duplicates && !(held && old[key]?.let(::content) != content(row))
            }
            var changed = valid.filter { old[CafeDrinkKey.of(it)]?.let(::content) != content(it) }
            if (changed.isNotEmpty()) try { store.validateSourceKeys(changed) } catch (_: IllegalArgumentException) {
                errors += "batch_db_identity_review"
                val rejected = changed.map(CafeDrinkKey::of).toSet()
                valid = valid.filter { CafeDrinkKey.of(it) !in rejected }; changed = emptyList()
            }
            if (changed.isNotEmpty()) ingest.sync(CafeDrinkBulkRequest(changed.map(::input), request.runId, incremental = true))
            val changedKeys = changed.map(CafeDrinkKey::of).toSet()
            store.renewCheckedAt(valid.filter { row -> CafeDrinkKey.of(row).let { it !in changedKeys && old[it]?.checkedAt?.isBefore(row.checkedAt) == true } })
            val current = (old.values + changed).associateBy(CafeDrinkKey::of)
            val published = mutableSetOf<String>()
            val evidencedKeys = store.milkKeys()
            if (request.milkStatus in setOf("ok", "partial")) request.milk.forEachIndexed { index, evidence ->
                try {
                    require(evidence.scope == "recipe"); require(evidence.status in setOf("verified", "unavailable", "native", "unknown"))
                    validDate(evidence.checkedAt); CafeCorrectionProjection.https(evidence.sourceUrl)
                    require(evidence.quote.isNotBlank() && evidence.quote.length <= 4000)
                    require(evidence.options.all { it in CafeAlternativeMilk.types || it == "low-fat" })
                    require(evidence.status != "verified" || evidence.options.isNotEmpty())
                    require(evidence.status != "unavailable" || evidence.options.isEmpty())
                    require(evidence.status != "native" || (evidence.nativeMilk in CafeAlternativeMilk.types && evidence.options.isEmpty()))
                    val row = current[evidence.drinkKey] ?: error("Exact recipe required")
                    require(milkMatches(row, evidence)) { "Evidence serving/nutrition association mismatch" }
                    // A recipe may already have confirmed changeable options; native describes its base only.
                    if (evidence.status == "native" && store.milkStatus(old[CafeDrinkKey.of(row)] ?: row) == "verified") return@forEachIndexed
                    val references = store.milkReferences(old[CafeDrinkKey.of(row)] ?: row)
                    val renewed = evidence.copy(lactoseFreeRecipeKey = evidence.lactoseFreeRecipeKey ?: references.first, oatRecipeKey = evidence.oatRecipeKey ?: references.second)
                    store.saveMilk(CafeRefreshMilkRecord(request.brandSlug, renewed)); published += requireNotNull(evidence.drinkKey)
                } catch (_: RuntimeException) { errors += "milk[$index]:review_scope_or_association" }
            }
            // Raw facts changing without fresh exact milk evidence must not inherit a static positive.
            changed.filter { CafeDrinkKey.of(it) !in published && CafeDrinkKey.of(it) in evidencedKeys }.forEach { row ->
                val references = store.milkReferences(old[CafeDrinkKey.of(row)] ?: row)
                store.saveMilk(CafeRefreshMilkRecord(request.brandSlug,
                CafeRefreshMilk(CafeDrinkKey.of(row), row.sourceUrl, row.checkedAt, "unknown", quote = "Source recipe changed; milk option requires review", temperature = row.temperature, sizeLabel = row.sizeLabel,
                    volumeMl = row.volumeMl, kcal = row.kcal, sugarG = row.sugarG, caffeineMg = row.caffeineMg, caffeineStatus = row.caffeineStatus.name, lactoseFreeRecipeKey = references.first, oatRecipeKey = references.second))) }
            val review = request.rows.size - valid.size
            val status = if (errors.isNotEmpty() || duplicates.isNotEmpty()) "review" else request.status
            val result = CafeRefreshResult(request.runId, request.brandSlug, status, request.menuStatus, if (errors.any { it.startsWith("milk[") }) "review" else request.milkStatus,
                request.rows.size, changed.size, valid.size - changed.size, review, published.size, request.observations.size, fingerprint, errors = errors + duplicates.map { "duplicate_natural_key" })
            store.saveRefresh(CafeRefreshObservation(result, request.details + (if (review > 0 || errors.isNotEmpty() || duplicates.isNotEmpty()) mapOf("reviewProposals" to request.rows, "milkReviewProposals" to request.milk) else emptyMap()), request.observations)); result
        } } catch (error: RuntimeException) {
            if (error is IllegalArgumentException) throw error
            val failed = CafeRefreshResult(request.runId, request.brandSlug, "failed", "failed", "unknown", request.rows.size, 0, 0,
                request.rows.size, 0, request.observations.size, fingerprint, errors = listOf("transaction_rolled_back"))
            store.atomic(listOf(request.brandSlug)) {
                store.saveRefresh(CafeRefreshObservation(failed, request.details + mapOf("reviewProposals" to request.rows, "milkReviewProposals" to request.milk), request.observations)); failed
            }
        }
    }
}
