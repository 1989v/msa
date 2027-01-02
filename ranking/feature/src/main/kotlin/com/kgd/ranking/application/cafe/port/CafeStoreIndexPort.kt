package com.kgd.ranking.application.cafe.port

import com.kgd.ranking.application.cafe.dto.CafeStoreRecord

interface CafeStoreIndexPort {
    /**
     * 새 색인을 만들어 [pages] 를 모두 담고, 담긴 건수가 보낸 건수와 같을 때만 조회 대상을 새 색인으로 바꾼다.
     * 도중에 실패하면 새 색인을 지우고 예외를 던진다. 그때까지 쓰던 색인은 그대로 남는다.
     */
    fun rebuild(pages: Sequence<List<CafeStoreRecord>>): Int
}
