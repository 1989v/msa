package com.kgd.place.application.market.service

import com.kgd.place.application.market.port.MarketQueryPort
import com.kgd.place.application.market.usecase.QueryMarketUseCase
import org.springframework.cache.annotation.Cacheable
import org.springframework.stereotype.Service

/** 공개 시장 화면의 캐시 값. 다른 빈([MarketPageService])에서 불러야 프록시를 탄다. */
@Service
class MarketPageLoader(private val markets: MarketQueryPort, private val query: QueryMarketUseCase) {

    @Cacheable(MarketCaches.IDS, key = "'${MarketCaches.IDS_KEY}'")
    fun ids(): Map<String, Long> = markets.findMarketIds()

    @Cacheable(MarketCaches.PAGE, key = "#marketId + ':' + #lang", unless = "#result == null")
    fun page(marketId: Long, contentId: String, lang: String,
        render: (QueryMarketUseCase.MarketResult) -> ByteArray): ByteArray? =
        query.find(contentId, false, lang)?.let(render)
}
