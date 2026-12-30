package com.kgd.ranking.application.cafe.port

import com.kgd.ranking.application.cafe.dto.*

interface CafeStoreRepositoryPort {
    fun metadata(): CafeSnapshotMeta?
    fun areas(parent: String?): List<CafeArea>
    fun area(code: String): CafeArea?
    fun candidates(minLat: Double, maxLat: Double, minLng: Double, maxLng: Double, limit: Int): List<CafeStoreRecord>
    /** 브랜드별 확인된 매장 수. 주변 찾기에 나오는 매장과 같은 조건으로 센다. */
    fun storeCounts(): Map<String, Long>
    /** All writes plus active pointer switch share one ranking transaction. */
    fun replace(snapshot: CafeStoreSnapshot): Int
}
