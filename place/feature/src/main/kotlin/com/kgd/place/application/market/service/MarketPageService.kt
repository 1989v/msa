package com.kgd.place.application.market.service

import com.kgd.place.application.market.usecase.QueryMarketUseCase
import com.kgd.place.application.market.usecase.ReadMarketPageUseCase
import org.springframework.stereotype.Service

/**
 * 관광지 화면은 그 관광지가 시장인지 모른 채 물어보고, 대부분은 시장이 아니다.
 * 번호마다 「시장 아님」을 담으면 다시 오지 않을 키만 쌓이므로, 시장 번호표로 먼저 거른다.
 */
@Service
class MarketPageService(private val loader: MarketPageLoader) : ReadMarketPageUseCase {
    override fun page(contentId: String, lang: String,
        render: (QueryMarketUseCase.MarketResult) -> ByteArray): ByteArray? {
        val marketId = loader.ids()[contentId] ?: return null
        return loader.page(marketId, contentId, lang, render)
    }
}
