package com.kgd.ranking.application.cafe.service

import com.kgd.ranking.application.cafe.dto.CafeStoreSnapshot
import com.kgd.ranking.application.cafe.port.CafeStoreIndexPort
import com.kgd.ranking.application.cafe.port.CafeStoreLookupPort
import com.kgd.ranking.application.cafe.port.CafeStoreRepositoryPort
import com.kgd.ranking.application.cafe.usecase.IndexCafeStoresUseCase
import com.kgd.ranking.application.cafe.usecase.SyncCafeStoresUseCase
import org.springframework.stereotype.Service
import org.springframework.transaction.annotation.Transactional
import java.time.Clock
import java.time.LocalDate

@Service
class CafeStoreSyncService(
    private val stores: CafeStoreRepositoryPort,
    private val index: CafeStoreIndexPort,
    private val lookup: CafeStoreLookupPort,
) : SyncCafeStoresUseCase, IndexCafeStoresUseCase {
    private val clock = Clock.systemUTC()

    @Transactional("rankingTransactionManager")
    override fun sync(snapshot: CafeStoreSnapshot): Int {
        require(snapshot.complete && snapshot.sourceTotal > 0 && snapshot.sourceTotal == snapshot.receivedTotal)
        require(snapshot.version.matches(Regex("[A-Za-z0-9._-]{1,80}")))
        require(snapshot.stores.isNotEmpty() && snapshot.stores.size <= 100000)
        require(snapshot.stores.distinctBy { it.storeKey }.size == snapshot.stores.size)
        require(snapshot.fetchedAt <= clock.instant().plusSeconds(300))
        require(snapshot.sourceAsOf == null || snapshot.sourceAsOf <= LocalDate.now(clock))
        require(snapshot.stores.all { it.storeKey.isNotBlank() && !it.storeKey.startsWith("SAMPLE") && it.latitude.isFinite() && it.longitude.isFinite() && it.latitude in 33.0..39.0 && it.longitude in 124.0..132.0 && it.mappingStatus in setOf("CONFIRMED", "REVIEW", "UNMAPPED") && (it.mappingStatus != "CONFIRMED" || it.brandSlug in CafeNearbyService.BRANDS) && it.raw.isNotEmpty() })
        require(snapshot.areas.distinctBy { it.code }.size == snapshot.areas.size)
        require(snapshot.areas.filter { it.level == "DISTRICT" }.all { child -> snapshot.areas.any { it.code == child.parentCode && it.level == "PROVINCE" } })
        require(snapshot.areas.all { it.code.matches(Regex("[0-9]{10}")) && it.level in setOf("PROVINCE", "DISTRICT") && it.centerSource.startsWith("https://") && (it.latitude != null && it.longitude != null && it.latitude in 33.0..39.0 && it.longitude in 124.0..132.0) && (if (it.level == "DISTRICT") it.code.endsWith("00000") && it.parentCode == it.code.take(2) + "00000000" else it.code.drop(2) == "00000000") })
        return stores.replace(snapshot)
    }

    /**
     * 트랜잭션을 열지 않는다. 색인을 쓰는 동안 DB 연결을 잡아 두지 않으려고 페이지마다 따로 읽는다.
     * 캐시는 색인을 바꾼 뒤에 비운다. 색인이 실패하면 기준 시각과 매장이 함께 이전 판으로 남는다.
     */
    override fun index(): Int = index.rebuild(
        generateSequence(stores.visibleAfter("", PAGE_SIZE)) { page -> stores.visibleAfter(page.last().storeKey, PAGE_SIZE) }
            .takeWhile { it.isNotEmpty() },
    ).also { lookup.refresh() }

    private companion object {
        const val PAGE_SIZE = 2000
    }
}
