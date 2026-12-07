package com.kgd.ranking.application.cafe.port

import com.kgd.ranking.application.cafe.dto.CafeCollectionBrand

interface CafeCollectionPort {
    fun latest(): List<CafeCollectionBrand>
}
