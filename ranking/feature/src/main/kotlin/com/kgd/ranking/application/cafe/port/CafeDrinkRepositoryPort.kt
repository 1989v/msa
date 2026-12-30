package com.kgd.ranking.application.cafe.port

import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.domain.cafe.model.CafeDrink

interface CafeDrinkRepositoryPort {
    fun deleteByBrands(brands: Set<String>)
    fun saveAll(drinks: List<CafeDrink>)
    fun upsertAll(drinks: List<CafeDrink>)
    fun search(query: CafeDrinkQuery): CafeDrinkPage
    /** 조건에 맞는 행 전부. 쪽으로 나눠 부르면 쪽마다 같은 조회를 되풀이한다. */
    fun searchAll(query: CafeDrinkQuery): List<CafeDrinkResponse>
    fun find(drinkKey: String): CafeDrinkResponse?
    fun names(q: String): List<CafeDrinkNameCount>
    fun sharedNames(minBrands: Int): List<CafeDrinkNameCount>
    fun variants(name: String): List<CafeDrinkResponse>
    fun groups(): List<CafeGroupCount>
    fun brands(): List<CafeBrandCount>
}
