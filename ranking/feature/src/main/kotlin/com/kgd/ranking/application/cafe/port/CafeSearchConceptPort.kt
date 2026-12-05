package com.kgd.ranking.application.cafe.port

import com.kgd.ranking.domain.cafe.model.CafeSearchDictionary

interface CafeSearchConceptPort {
    fun dictionary(): CafeSearchDictionary
    /** Called inside the existing shared admin lock/transaction. */
    fun save(dictionary: CafeSearchDictionary)
}
