package com.kgd.ranking.infrastructure.persistence.repository

import com.kgd.ranking.infrastructure.persistence.entity.*
import org.springframework.data.jpa.repository.JpaRepository
import org.springframework.data.jpa.repository.Modifying
import org.springframework.data.jpa.repository.Query
import org.springframework.data.domain.Pageable

interface CafeStoreSnapshotJpaRepository : JpaRepository<CafeStoreSnapshotJpaEntity, Long> {
    @org.springframework.data.jpa.repository.Lock(jakarta.persistence.LockModeType.PESSIMISTIC_WRITE)
    @Query("select s from CafeStoreSnapshotJpaEntity s where s.id = 1")
    fun lockCurrent(): CafeStoreSnapshotJpaEntity?
}
interface CafeStoreAreaJpaRepository : JpaRepository<CafeStoreAreaJpaEntity, String> {
    fun findByParentCodeOrderByCode(parent: String?): List<CafeStoreAreaJpaEntity>
}
interface CafeStoreJpaRepository : JpaRepository<CafeStoreJpaEntity, String> {
    @Query("select s from CafeStoreJpaEntity s where s.mappingStatus = 'CONFIRMED' and s.missingRounds < 2 and s.latitude between :minLat and :maxLat and s.longitude between :minLng and :maxLng order by s.storeKey")
    fun candidates(minLat: Double, maxLat: Double, minLng: Double, maxLng: Double, pageable: Pageable): List<CafeStoreJpaEntity>
    /** 원문 열은 읽지 않는다 — 전국 매장을 훑을 때 받는 양의 대부분이 원문이다. */
    @Query("select s.storeKey as storeKey, s.brandSlug as brandSlug, s.brandName as brandName, s.storeName as storeName, s.branchName as branchName, s.address as address, s.latitude as latitude, s.longitude as longitude, s.areaCode as areaCode, s.missingRounds as missingRounds from CafeStoreJpaEntity s where s.mappingStatus = 'CONFIRMED' and s.missingRounds < 2 and s.storeKey > :after order by s.storeKey")
    fun visibleAfter(after: String, pageable: Pageable): List<CafeStoreRow>
    @Query("select s.brandSlug, count(s) from CafeStoreJpaEntity s where s.mappingStatus = 'CONFIRMED' and s.missingRounds < 2 and s.brandSlug is not null group by s.brandSlug")
    fun countByBrand(): List<Array<Any>>
    fun countByMissingRounds(missingRounds: Int): Long
    @Query("select s.storeKey from CafeStoreJpaEntity s")
    fun storeKeys(): List<String>
    @Modifying
    @Query("update CafeStoreJpaEntity s set s.missingRounds = case when s.missingRounds = 0 then 1 else 2 end where s.storeKey in :storeKeys")
    fun addMissingRound(storeKeys: Collection<String>): Int
}

interface CafeStoreRow {
    val storeKey: String
    val brandSlug: String?
    val brandName: String?
    val storeName: String
    val branchName: String?
    val address: String
    val latitude: Double
    val longitude: Double
    val areaCode: String?
    val missingRounds: Int
}
