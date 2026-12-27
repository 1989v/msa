package com.kgd.place.infrastructure.persistence.map.adapter

import com.kgd.place.application.map.port.MapLoadRepositoryPort
import com.kgd.place.domain.map.model.PaidMapProvider
import com.kgd.place.infrastructure.persistence.map.repository.MapLoadMonthlyJpaRepository
import org.springframework.stereotype.Repository
import org.springframework.transaction.annotation.Transactional
import java.time.YearMonth

@Repository
class MapLoadRepositoryAdapter(
    private val loads: MapLoadMonthlyJpaRepository,
) : MapLoadRepositoryPort {

    @Transactional(transactionManager = "placeTransactionManager")
    override fun increaseBelow(provider: PaidMapProvider, month: YearMonth, limit: Long): Boolean {
        loads.ensure(provider.name, month.toString())
        return loads.increaseBelow(provider.name, month.toString(), limit) == 1
    }
}
