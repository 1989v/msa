package com.kgd.ranking.infrastructure.persistence.adapter

import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.application.cafe.port.CafeStoreRepositoryPort
import com.kgd.ranking.infrastructure.persistence.entity.*
import com.kgd.ranking.infrastructure.persistence.repository.*
import jakarta.persistence.EntityManager
import jakarta.persistence.PersistenceContext
import tools.jackson.databind.ObjectMapper
import org.springframework.data.domain.PageRequest
import org.springframework.stereotype.Component
import java.time.Instant

@Component
class CafeStoreRepositoryAdapter(
    private val snapshots: CafeStoreSnapshotJpaRepository, private val stores: CafeStoreJpaRepository,
    private val areaRepository: CafeStoreAreaJpaRepository, private val mapper: ObjectMapper,
) : CafeStoreRepositoryPort {
    @PersistenceContext(unitName = "ranking")
    private lateinit var entityManager: EntityManager
    override fun metadata() = snapshots.findById(1).orElse(null)?.let { CafeSnapshotMeta(it.version, it.sourceAsOf, it.fetchedAt, it.projectionAsOf, it.mappingRuleVersion) }
    private fun area(e: CafeStoreAreaJpaEntity) = CafeArea(e.code, e.name, e.level, e.parentCode, e.latitude, e.longitude, e.centerSource, sourceAsOf = e.sourceAsOf)
    override fun areas(parent: String?) = areaRepository.findByParentCodeOrderByCode(parent).map(::area)
    override fun area(code: String) = areaRepository.findById(code).orElse(null)?.let(::area)
    @Suppress("UNCHECKED_CAST")
    private fun record(e: CafeStoreJpaEntity) = CafeStoreRecord(e.storeKey, e.brandSlug, e.brandName, e.storeName, e.branchName, e.address, e.latitude, e.longitude, e.areaCode, e.mappingStatus, mapper.readValue(e.rawJson, Map::class.java) as Map<String, Any?>, e.missingRounds)
    override fun candidates(minLat: Double, maxLat: Double, minLng: Double, maxLng: Double, limit: Int) = stores.candidates(minLat, maxLat, minLng, maxLng, PageRequest.of(0, limit)).map(::record)
    override fun storeCounts() = stores.countByBrand().associate { it[0] as String to it[1] as Long }
    override fun visibleAfter(storeKey: String, limit: Int) = stores.visibleAfter(storeKey, PageRequest.of(0, limit)).map {
        CafeStoreRecord(it.storeKey, it.brandSlug, it.brandName, it.storeName, it.branchName, it.address, it.latitude, it.longitude, it.areaCode, "CONFIRMED", emptyMap(), it.missingRounds)
    }
    override fun replace(snapshot: CafeStoreSnapshot): Int {
        // Serialize concurrent batch writers; readers see old or new committed state under MVCC.
        val previous = snapshots.lockCurrent()
        if (previous?.version == snapshot.version) return 0 // retry must not count a missing round twice
        require(previous == null || snapshot.fetchedAt > previous.fetchedAt) { "Out of order snapshot" }
        val previousCount = stores.countByMissingRounds(0)
        require(previousCount == 0L || snapshot.stores.size >= previousCount * 0.7 && snapshot.stores.size <= previousCount * 1.5) { "Snapshot shrink requires source investigation" }
        val missing = stores.storeKeys() - snapshot.stores.mapTo(HashSet()) { it.storeKey }
        missing.chunked(WRITE_CHUNK).forEach(stores::addMissingRound)
        // 전국 매장을 영속성 컨텍스트에 한꺼번에 올리면 메모리 한도를 넘긴다. 나눠 쓰고 비우되 트랜잭션은 하나다.
        snapshot.stores.chunked(WRITE_CHUNK).forEach { chunk ->
            stores.findAllById(chunk.map { it.storeKey }) // saveAll 이 한 건씩 조회하지 않도록 미리 읽는다
            stores.saveAll(chunk.map { CafeStoreJpaEntity(it.storeKey, it.brandSlug, it.brandName, it.storeName, it.branchName, it.address, it.latitude, it.longitude, it.areaCode, it.mappingStatus, mapper.writeValueAsString(it.raw), 0) })
            entityManager.flush(); entityManager.clear()
        }
        areaRepository.deleteAllInBatch()
        areaRepository.saveAll(snapshot.areas.map { CafeStoreAreaJpaEntity(it.code, it.name, it.level, it.parentCode, it.latitude, it.longitude, it.centerSource, it.sourceAsOf) })
        areaRepository.flush()
        snapshots.saveAndFlush(CafeStoreSnapshotJpaEntity(version = snapshot.version, sourceAsOf = snapshot.sourceAsOf, fetchedAt = snapshot.fetchedAt, projectionAsOf = Instant.now(), mappingRuleVersion = snapshot.mappingRuleVersion))
        return snapshot.stores.size
    }
    private companion object { const val WRITE_CHUNK = 1000 }
}
