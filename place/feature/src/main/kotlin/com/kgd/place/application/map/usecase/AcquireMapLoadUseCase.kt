package com.kgd.place.application.map.usecase

import com.kgd.place.domain.map.model.PaidMapProvider

/** 이번에 띄울 유료 지도를 고르고, 그 한 번을 이번 달 사용량에 더한다. */
interface AcquireMapLoadUseCase {
    /**
     * [visitorToken] 은 화면이 받아 온 사람 확인 값이다.
     * 사람으로 확인되지 않았거나 모두 이번 달 상한에 닿았으면 null — 부르는 쪽은 무료 지도를 띄운다.
     */
    fun execute(visitorToken: String?): PaidMapProvider?
}
