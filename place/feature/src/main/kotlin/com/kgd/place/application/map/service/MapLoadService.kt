package com.kgd.place.application.map.service

import com.kgd.place.application.map.port.MapLoadRepositoryPort
import com.kgd.place.application.map.port.VisitorCheckPort
import com.kgd.place.application.map.usecase.AcquireMapLoadUseCase
import com.kgd.place.domain.map.model.PaidMapProvider
import io.github.oshai.kotlinlogging.KotlinLogging
import io.micrometer.core.instrument.MeterRegistry
import org.springframework.beans.factory.annotation.Autowired
import org.springframework.beans.factory.annotation.Value
import org.springframework.stereotype.Service
import java.time.Clock
import java.time.YearMonth
import java.time.ZoneId
import java.util.concurrent.ConcurrentHashMap

/**
 * 유료 지도 사용량 관리.
 *
 * 외부 API 일일 장부(common `ExternalApiQuotaLedger`)를 쓰지 않는다 — 그쪽은 하루 단위이고 장부가 고장 나면 호출을 통과시킨다.
 * 여기는 요금을 막는 자리라 반대다: DB 에 월 단위로 남기고, 장부에 못 닿으면 무료 지도를 고른다.
 */
@Service
class MapLoadService(
    private val loads: MapLoadRepositoryPort,
    private val visitors: VisitorCheckPort,
    private val clock: Clock,
    private val paidMapsEnabled: Boolean = true,
    private val meters: MeterRegistry? = null,
) : AcquireMapLoadUseCase {

    @Autowired
    constructor(
        loads: MapLoadRepositoryPort,
        visitors: VisitorCheckPort,
        @Value("\${place.maps.paid-enabled:true}") paidMapsEnabled: Boolean,
        meters: MeterRegistry,
    ) : this(loads, visitors, Clock.system(KST), paidMapsEnabled, meters)

    private val log = KotlinLogging.logger {}
    private val limitReached = ConcurrentHashMap<PaidMapProvider, YearMonth>()

    override fun execute(visitorToken: String?): PaidMapProvider? {
        if (!paidMapsEnabled) return free("disabled")
        val month = YearMonth.now(clock.withZone(KST))
        // Only a confirmed rejection is cached. Old in-flight requests must not overwrite a newer month.
        val available = PaidMapProvider.entries.filter { limitReached[it]?.let { exhausted -> exhausted >= month } != true }
        if (available.isEmpty()) return free("limit_cached")
        try {
            if (!visitors.isPerson(visitorToken)) return free("validation")
            val provider = available.firstOrNull { acquire(it, month) }
            outcome(if (provider == null) "limit" else "allowed")
            return provider
        } catch (exception: Exception) {
            // Do not log the token, request, or exception message (which may contain client data).
            log.warn { "Paid map gate unavailable; using OPEN" }
            return free("error")
        }
    }

    private fun free(reason: String): PaidMapProvider? {
        outcome(reason)
        return null
    }

    private fun outcome(reason: String) {
        meters?.counter("place.map.gate", "reason", reason)?.increment()
    }

    private fun acquire(provider: PaidMapProvider, month: YearMonth): Boolean {
        if (loads.increaseBelow(provider, month, provider.monthlyLimit)) return true
        // 상한에 닿은 뒤에는 모든 요청이 여기로 온다 — 달마다 한 번만 남긴다
        var firstRejection = false
        limitReached.compute(provider) { _, previous ->
            if (previous == null || previous < month) {
                firstRejection = true
                month
            } else previous
        }
        if (firstRejection) {
            log.warn { "지도 월 상한 도달 — $month 의 남은 기간은 쓰지 않는다. provider=$provider limit=${provider.monthlyLimit}" }
        }
        return false
    }

    private companion object {
        val KST: ZoneId = ZoneId.of("Asia/Seoul")
    }
}
