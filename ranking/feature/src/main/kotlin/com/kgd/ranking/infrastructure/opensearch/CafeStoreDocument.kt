package com.kgd.ranking.infrastructure.opensearch

import com.kgd.ranking.application.cafe.dto.CafeStoreRecord

data class CafeStorePoint(val lat: Double, val lon: Double)

/** 주변 찾기 색인 문서. 필드 정의는 `opensearch/cafe-stores-index.json` 이 원본이다. */
data class CafeStoreDocument(
    val storeKey: String,
    val brandSlug: String?,
    val brandName: String?,
    val storeName: String,
    val branchName: String?,
    val address: String,
    val location: CafeStorePoint,
    val areaCode: String?,
    val missingRounds: Int,
) {
    fun toRecord() = CafeStoreRecord(
        storeKey, brandSlug, brandName, storeName, branchName, address, location.lat, location.lon, areaCode,
        mappingStatus = "CONFIRMED", raw = emptyMap(), missingRounds = missingRounds,
    )

    companion object {
        fun of(store: CafeStoreRecord) = CafeStoreDocument(
            storeKey = store.storeKey,
            brandSlug = store.brandSlug,
            brandName = store.brandName,
            storeName = store.storeName,
            branchName = store.branchName,
            address = store.address,
            location = CafeStorePoint(store.latitude, store.longitude),
            areaCode = store.areaCode,
            missingRounds = store.missingRounds,
        )
    }
}
