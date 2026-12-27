package com.kgd.place.application.map.port

import com.kgd.place.domain.map.model.PaidMapProvider
import java.time.YearMonth

/** 지도별 월 사용량 장부(`map_load_monthly`). */
interface MapLoadRepositoryPort {
    /**
     * 사용량이 [limit] 보다 작을 때만 1 올린다. 올렸으면 true.
     * 비교와 증가가 한 문장이라 동시에 들어와도 [limit] 을 넘지 않는다.
     */
    fun increaseBelow(provider: PaidMapProvider, month: YearMonth, limit: Long): Boolean
}
