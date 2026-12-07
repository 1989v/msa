package com.kgd.ranking.application.cafe.usecase

import com.kgd.ranking.application.cafe.dto.*

interface RefreshOfficialCafeUseCase {
    fun refresh(request: CafeRefreshRequest): CafeRefreshResult
    fun latest(): List<CafeRefreshObservation>
    fun run(runId: String, brand: String): CafeRefreshObservation?
}
