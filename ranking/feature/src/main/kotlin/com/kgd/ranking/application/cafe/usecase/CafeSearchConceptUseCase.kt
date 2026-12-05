package com.kgd.ranking.application.cafe.usecase

import com.kgd.ranking.application.cafe.dto.CafeDrinkPage
import com.kgd.ranking.application.cafe.dto.CafeDrinkQuery
import com.kgd.ranking.domain.cafe.model.CafeSearchDictionary

/** Inbound administrator contract; persistence and transaction ownership stay behind the service. */
interface CafeSearchConceptUseCase {
    fun dictionary(): CafeSearchDictionary
    fun replace(request: CafeSearchDictionary, actor: Long): CafeSearchDictionary
    fun menus(q: String, unassigned: Boolean, page: Int, size: Int): CafeDrinkPage
    fun preview(request: CafeDrinkQuery): CafeDrinkPage
}
