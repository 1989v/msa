package com.kgd.ranking.application.cafe.port

import com.kgd.ranking.application.cafe.dto.CafeStoreRecord
import com.kgd.ranking.application.cafe.dto.CafeStoreSupplementSource

/** Read-only, packaged public-source supplement. It never mutates the nationwide store snapshot. */
interface CafeStoreSupplementPort {
    fun source(): CafeStoreSupplementSource?
    fun candidates(minLat: Double, maxLat: Double, minLng: Double, maxLng: Double, limit: Int): List<CafeStoreRecord>

    companion object {
        val EMPTY = object : CafeStoreSupplementPort {
            override fun source(): CafeStoreSupplementSource? = null
            override fun candidates(minLat: Double, maxLat: Double, minLng: Double, maxLng: Double, limit: Int) = emptyList<CafeStoreRecord>()
        }
    }
}
