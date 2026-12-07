package com.kgd.ranking.application.cafe.usecase

import com.kgd.ranking.application.cafe.dto.CafeCollectionBrand

interface GetCafeCollectionUseCase {
    fun latest(): List<CafeCollectionBrand>
}
