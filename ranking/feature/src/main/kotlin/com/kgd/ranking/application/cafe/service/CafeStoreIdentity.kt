package com.kgd.ranking.application.cafe.service

import com.kgd.ranking.application.cafe.dto.CafeStoreRecord
import com.kgd.ranking.domain.cafe.model.CafeGeo
import java.text.Normalizer

/** Conservative public-venue identity: suites/floors are evidence, not disposable address noise. */
internal object CafeStoreIdentity {
    private fun normalized(value: String) = Normalizer.normalize(value, Normalizer.Form.NFKC).lowercase().replace(Regex("[^\\p{L}\\p{N}]"), "")
    private data class Units(val floor: Set<String>, val suite: Set<String>, val building: Set<String>) {
        fun conflicts(other: Units) = listOf(floor to other.floor, suite to other.suite, building to other.building).any { (a, b) -> a.isNotEmpty() && b.isNotEmpty() && a.intersect(b).isEmpty() }
        fun signature() = listOf(floor.sorted(), suite.sorted(), building.sorted()).toString()
        fun known() = floor.isNotEmpty() || suite.isNotEmpty() || building.isNotEmpty()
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
            Identity(row, name.removePrefix(normalized(row.brandName.orEmpty())), streetBuilding(row), units(row.address))
        }
        // A bare SOHO business at a building with several independently licensed units is ambiguous.
        val licensedUnits = identities.filter { it.row.supplementSource != null && it.street.isNotEmpty() && it.units.known() }
            .groupBy { it.row.brandSlug to it.street }.mapValues { (_, values) -> values.map { it.units.signature() }.toSet().size }
        val retained = mutableListOf<Identity>()
        for (candidate in identities.sortedWith(compareBy({ if (it.row.supplementSource == null) 0 else 1 }, { it.row.storeKey }))) {
            val duplicate = retained.any { prior ->
                if (prior.row.brandSlug != candidate.row.brandSlug || prior.units.conflicts(candidate.units)) return@any false
                val distance = CafeGeo.distanceM(prior.row.latitude, prior.row.longitude, candidate.row.latitude, candidate.row.longitude)
                val mixedSource = (prior.row.supplementSource == null) != (candidate.row.supplementSource == null)
                val sameBranch = prior.branch == candidate.branch
                if (!mixedSource) return@any sameBranch && (distance <= 3 || (distance <= 25 && normalized(prior.row.address).isNotEmpty() && normalized(prior.row.address) == normalized(candidate.row.address)))
                if (prior.street.isEmpty() || prior.street != candidate.street) return@any sameBranch && distance <= 3
                if ((!prior.units.known() || !candidate.units.known()) && (licensedUnits[candidate.row.brandSlug to candidate.street] ?: 0) > 1) return@any false
                // Exact branch + exact street/building is stronger than geocoded entrance/centroid positions.
                (sameBranch && distance <= 100) || ((prior.branch.isEmpty() || candidate.branch.isEmpty()) && distance <= 25)
            }
            if (!duplicate) retained += candidate
        }
        return retained.map { it.row }
    }
}
