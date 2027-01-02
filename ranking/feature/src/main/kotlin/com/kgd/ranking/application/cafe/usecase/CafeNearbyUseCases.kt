package com.kgd.ranking.application.cafe.usecase

import com.kgd.ranking.application.cafe.dto.*

interface GetCafeNearbyUseCase {
    fun capability(): CafeNearbyCapability
    fun areas(parent: String?): List<CafeArea>
    fun search(request: CafeNearbyRequest): CafeNearbyResult
}
interface SyncCafeStoresUseCase { fun sync(snapshot: CafeStoreSnapshot): Int }
/** 저장된 매장으로 주변 찾기 색인을 다시 만든다. 저장과 따로 부를 수 있어 색인만 실패했을 때 수집을 다시 하지 않는다. */
interface IndexCafeStoresUseCase { fun index(): Int }

class CafeNearbyUnavailable : RuntimeException("Nearby data unavailable")
class CafeNearbyInvalid : RuntimeException("Invalid nearby request")
class CafeNearbyNotFound : RuntimeException("Selected resource unavailable")


class CafeNearbyBusy : RuntimeException("Nearby capacity exceeded")
