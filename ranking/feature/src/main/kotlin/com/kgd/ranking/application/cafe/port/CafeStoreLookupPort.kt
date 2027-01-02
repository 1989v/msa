package com.kgd.ranking.application.cafe.port

import com.kgd.ranking.application.cafe.dto.*

/** 사용자 조회가 읽는 매장 정보. 저장은 [CafeStoreRepositoryPort] 가 맡고 여기서는 읽기만 한다. */
interface CafeStoreLookupPort {
    fun metadata(): CafeSnapshotMeta?
    fun areas(parent: String?): List<CafeArea>
    fun area(code: String): CafeArea?
    /** 브랜드별 확인된 매장 수. 주변 찾기에 나오는 매장과 같은 조건으로 센다. */
    fun storeCounts(): Map<String, Long>
    /** 위경도 상자 안의 매장을 키 순서로 [limit] 건까지. */
    fun candidates(minLat: Double, maxLat: Double, minLng: Double, maxLng: Double, limit: Int): List<CafeStoreRecord>
    /** 보관해 둔 값을 버리고 다음 조회에서 저장소를 다시 읽게 한다. */
    fun refresh()
}
