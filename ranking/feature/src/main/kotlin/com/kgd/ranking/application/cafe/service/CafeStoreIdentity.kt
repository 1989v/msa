package com.kgd.ranking.application.cafe.service

import com.kgd.ranking.application.cafe.dto.CafeStoreRecord
import com.kgd.ranking.domain.cafe.model.CafeGeo
import java.text.Normalizer

/** Conservative public-venue identity: suites/floors are evidence, not disposable address noise. */
internal object CafeStoreIdentity {
    private fun normalized(value: String) = Normalizer.normalize(value, Normalizer.Form.NFKC).lowercase().replace(Regex("[^\\p{L}\\p{N}]"), "")
    private data class Units(val floor: Set<String>, val suite: Set<String>, val building: Set<String>) {
        fun conflicts(other: Units) = differ(floor, other.floor) || conflictsBeyondFloor(other)
        fun conflictsBeyondFloor(other: Units) = differ(suite, other.suite) || differ(building, other.building)
        private fun differ(a: Set<String>, b: Set<String>) = a.isNotEmpty() && b.isNotEmpty() && a.intersect(b).isEmpty()
    }
    private fun units(fullAddress: String): Units {
        val address = fullAddress.replaceFirst(Regex("[가-힣A-Za-z0-9]+(?:대로|로|길)\\s*[0-9]+(?:-[0-9]+)?"), "")
        val floor = Regex("(?:(지하|B)\\s*)?([0-9]+)(?:\\s*[~]\\s*([0-9]+))?\\s*층", RegexOption.IGNORE_CASE).findAll(address).flatMap { match ->
            val first = match.groupValues[2].toInt(); val last = match.groupValues[3].toIntOrNull() ?: first
            (minOf(first, last)..minOf(maxOf(first, last), first + 20)).map { (if (match.groupValues[1].isNotEmpty()) -it else it).toString() }
        }.toSet()
        val suite = Regex("([A-Za-z0-9-]+(?:\\s*[,·]\\s*[A-Za-z0-9-]+)*)\\s*호").findAll(address).flatMap { it.groupValues[1].split(Regex("\\s*[,·]\\s*")).map { token -> token.toIntOrNull()?.toString() ?: token.uppercase() } }.toSet()
        val building = Regex("([0-9]+)\\s*동").findAll(address).map { it.groupValues[1].toInt().toString() }.toSet()
        return Units(floor, suite, building)
    }
    private fun streetBuilding(record: CafeStoreRecord): String {
        val address = Normalizer.normalize(record.address, Normalizer.Form.NFKC)
        val region = Regex("^(?:서울특별시|서울)\\s+([가-힣]+구)\\s+").find(address)?.groupValues?.get(1) ?: return ""
        val road = Regex("(?<![가-힣A-Za-z0-9])([가-힣A-Za-z0-9]+(?:대로|로|길))\\s*([0-9]+(?:-[0-9]+)?)").find(address) ?: return ""
        return "$region|${normalized(road.groupValues[1])}|${road.groupValues[2]}"
    }
    private data class Identity(val row: CafeStoreRecord, val branch: String, val street: String, val units: Units)
    fun deduplicate(records: List<CafeStoreRecord>, displayName: (CafeStoreRecord) -> String): List<CafeStoreRecord> {
        val identities = records.map { row ->
            val name = normalized(displayName(row)).removePrefix("엠즈씨드")
            Identity(row, name.removePrefix(normalized(row.brandName.orEmpty())).removeSuffix("점"), streetBuilding(row), units(row.address))
        }
        // Collapse each source on its own first, so the per-building counts below count stores rather than rows.
        val (licensed, soho) = identities.sortedWith(compareBy({ it.row.missingRounds }, { it.row.storeKey })).partition { it.row.supplementSource != null }
        val baseline = collapse(soho)
        val licenses = collapse(licensed)
        val baselineCount = baseline.countByBuilding()
        val licenseCount = licenses.countByBuilding()
        val added = licenses.filter { license ->
            val building = license.building()
            val single = baselineCount[building] == 1 && licenseCount[building] == 1
            baseline.none { store -> sameStoreAcrossSources(store, license, single) }
        }
        return (baseline + added).map { it.row }
    }
    private fun Identity.building() = row.brandSlug to street
    private fun List<Identity>.countByBuilding() = filter { it.street.isNotEmpty() }.groupingBy { it.building() }.eachCount()
    private fun collapse(rows: List<Identity>) =
        foldNameless(rows.fold(mutableListOf()) { kept, row -> if (kept.none { sameSourceStore(it, row) }) kept += row; kept })
    /**
     * One store is sometimes registered again under the bare brand name, even per floor. It is that store only when
     * the building has a single named one; with several there is no telling which, so the row stays.
     */
    private fun foldNameless(rows: List<Identity>): List<Identity> {
        val named = rows.filter { it.branch.isNotEmpty() }.groupBy { it.row.brandSlug to it.place() }
        return rows.filterNot { row ->
            val only = named[row.row.brandSlug to row.place()]?.singleOrNull()
            row.branch.isEmpty() && only != null && !row.units.conflictsBeyondFloor(only.units) && distance(row, only) <= SAME_ADDRESS_MAX_M
        }
    }
    private fun Identity.place() = street.ifEmpty { normalized(row.address) }
    private fun distance(a: Identity, b: Identity) = CafeGeo.distanceM(a.row.latitude, a.row.longitude, b.row.latitude, b.row.longitude)
    private fun compatible(a: Identity, b: Identity) = a.row.brandSlug == b.row.brandSlug && !a.units.conflicts(b.units)

    private fun sameSourceStore(a: Identity, b: Identity): Boolean {
        if (!compatible(a, b)) return false
        val metres = distance(a, b)
        if (a.branch != b.branch) return metres <= 3 && (replaced(a, b) || extendsName(a.branch, b.branch) || extendsName(b.branch, a.branch))
        val address = normalized(a.row.address)
        return metres <= 3 || (metres <= SAME_ADDRESS_MAX_M && address.isNotEmpty() && address == normalized(b.row.address))
    }
    /** The registry reissues store ids, so a renamed store leaves its old row behind until the next refresh. */
    private fun replaced(a: Identity, b: Identity) = (a.row.missingRounds == 0) != (b.row.missingRounds == 0)
    /** One spot registered twice as "우송빌딩" and "강남역우송빌딩"; shorter tails are too common to mean the same store. */
    private fun extendsName(long: String, short: String) = short.length >= 3 && long.endsWith(short)
    /**
     * The two registries spell branch names differently and geocode one building to points hundreds of metres apart,
     * so one store per source at the same brand and street number is one store. With several, the branch name decides.
     */
    private fun sameStoreAcrossSources(store: Identity, license: Identity, single: Boolean): Boolean {
        if (!compatible(store, license)) return false
        val metres = distance(store, license)
        val sameBranch = store.branch == license.branch
        if (store.street.isEmpty() || store.street != license.street) return sameBranch && metres <= if (store.branch.isEmpty()) 3 else 50
        return (single || (sameBranch && store.branch.isNotEmpty())) && metres <= SAME_BUILDING_MAX_M
    }
    /** Beyond this, a matching address means a wrong coordinate or a reused street name, not one building. */
    private const val SAME_BUILDING_MAX_M = 1000
    private const val SAME_ADDRESS_MAX_M = 25
}
