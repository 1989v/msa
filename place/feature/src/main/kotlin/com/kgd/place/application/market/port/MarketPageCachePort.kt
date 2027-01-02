package com.kgd.place.application.market.port

/** 트랜잭션 안에서 부르면 커밋된 뒤에 지운다. 먼저 지우면 그 사이의 조회가 옛 값을 다시 담는다. */
interface MarketPageCachePort {
    fun evictPage(marketId: Long)
    fun evictIds()
}
