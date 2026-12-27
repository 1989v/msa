package com.kgd.place.infrastructure.persistence.map.repository

import com.kgd.place.infrastructure.persistence.map.entity.MapLoadMonthlyId
import com.kgd.place.infrastructure.persistence.map.entity.MapLoadMonthlyJpaEntity
import org.springframework.data.jpa.repository.JpaRepository
import org.springframework.data.jpa.repository.Modifying
import org.springframework.data.jpa.repository.Query
import org.springframework.data.repository.query.Param

interface MapLoadMonthlyJpaRepository : JpaRepository<MapLoadMonthlyJpaEntity, MapLoadMonthlyId> {

    /** 그달의 행을 만들어 둔다. `INSERT IGNORE` 는 이미 있는 행에 공유 잠금을 걸어 뒤따르는 증가와 교착한다. */
    @Modifying
    @Query(
        value = "INSERT INTO map_load_monthly (provider, usage_month, used) VALUES (:provider, :month, 0) ON DUPLICATE KEY UPDATE used = used",
        nativeQuery = true,
    )
    fun ensure(@Param("provider") provider: String, @Param("month") month: String): Int

    @Modifying
    @Query(
        value = "UPDATE map_load_monthly SET used = used + 1 WHERE provider = :provider AND usage_month = :month AND used < :limit",
        nativeQuery = true,
    )
    fun increaseBelow(@Param("provider") provider: String, @Param("month") month: String, @Param("limit") limit: Long): Int
}
