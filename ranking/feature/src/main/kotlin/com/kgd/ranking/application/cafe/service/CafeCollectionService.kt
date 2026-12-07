package com.kgd.ranking.application.cafe.service

import com.kgd.ranking.application.cafe.port.CafeCollectionPort
import com.kgd.ranking.application.cafe.usecase.GetCafeCollectionUseCase
import org.springframework.stereotype.Service

@Service
class CafeCollectionService(private val collection: CafeCollectionPort) : GetCafeCollectionUseCase {
    override fun latest() = collection.latest()
}
