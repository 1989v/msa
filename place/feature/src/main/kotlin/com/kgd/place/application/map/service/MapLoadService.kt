package com.kgd.place.application.map.service

import com.kgd.place.application.map.port.MapLoadRepositoryPort
import com.kgd.place.application.map.port.VisitorCheckPort
import com.kgd.place.application.map.usecase.AcquireMapLoadUseCase
import com.kgd.place.domain.map.model.PaidMapProvider
import io.github.oshai.kotlinlogging.KotlinLogging
import org.springframework.beans.factory.annotation.Autowired
import org.springframework.stereotype.Service
import java.time.Clock
import java.time.YearMonth
import java.time.ZoneId
import java.util.concurrent.ConcurrentHashMap

/**
 * 유료 지도 사용량 관리.
 *
 * 외부 API 일일 장부(common `ExternalApiQuotaLedger`)를 쓰지 않는다 — 그쪽은 하루 단위이고 장부가 고장 나면 호출을 통과시킨다.
 * 여기는 요금을 막는 자리라 반대다: DB 에 월 단위로 남기고, 장부에 못 닿으면 예외가 그대로 나가 화면이 무료 지도를 고른다.
 */
@Service
class MapLoadService(
    private val loads: MapLoadRepositoryPort,
    private val visitors: VisitorCheckPort,
    private val clock: Clock,
) : AcquireMapLoadUseCase {

    @Autowired
    constructor(loads: MapLoadRepositoryPort, visitors: VisitorCheckPort) : this(loads, visitors, Clock.system(KST))

    private val log = KotlinLogging.logger {}
    private val limitReached = ConcurrentHashMap<PaidMapProvider, YearMonth>()

    override fun execute(visitorToken: String?): PaidMapProvider? {
        // 사용량을 올리기 전에 확인한다 — 봇이 상한을 채워 사람에게 갈 지도를 빼앗지 못한다
        if (!visitors.isPerson(visitorToken)) return null
        val month = YearMonth.now(clock)
        return PaidMapProvider.entries.firstOrNull { acquire(it, month) }
    }

    private fun acquire(provider: PaidMapProvider, month: YearMonth): Boolean {
        if (loads.increaseBelow(provider, month, provider.monthlyLimit)) return true
        // 상한에 닿은 뒤에는 모든 요청이 여기로 온다 — 달마다 한 번만 남긴다
        if (limitReached.put(provider, month) != month) {
            log.warn { "지도 월 상한 도달 — $month 의 남은 기간은 쓰지 않는다. provider=$provider limit=${provider.monthlyLimit}" }
        }
        return false
    }

    private companion object {
        val KST: ZoneId = ZoneId.of("Asia/Seoul")
    }
}
