package com.kgd.place.application.market.usecase

interface ReadMarketPageUseCase {
    /**
     * 공개 시장 화면의 응답 본문. 시장이 아닌 번호면 null 이다.
     * [render] 는 담아 둔 본문이 없을 때만 부른다.
     */
    fun page(contentId: String, lang: String, render: (QueryMarketUseCase.MarketResult) -> ByteArray): ByteArray?
}
