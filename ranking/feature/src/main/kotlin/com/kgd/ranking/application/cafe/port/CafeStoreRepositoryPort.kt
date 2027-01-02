package com.kgd.ranking.application.cafe.port

import com.kgd.ranking.application.cafe.dto.*

/** 매장의 원본(MySQL). 사용자 조회는 [CafeStoreLookupPort] 를 쓴다. */
interface CafeStoreRepositoryPort {
    fun metadata(): CafeSnapshotMeta?
    fun areas(): List<CafeArea>
    fun storeCounts(): Map<String, Long>
    /** 주변 찾기에 나오는 매장을 키 순서로 [limit] 건씩 읽는다. 원문(raw)은 색인에 쓰지 않아 비워 둔다. */
    fun visibleAfter(storeKey: String, limit: Int): List<CafeStoreRecord>
    /** All writes plus active pointer switch share one ranking transaction. */
    fun replace(snapshot: CafeStoreSnapshot): Int
}
