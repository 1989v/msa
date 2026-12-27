package com.kgd.place.infrastructure.persistence.map.entity

import jakarta.persistence.Column
import jakarta.persistence.Embeddable
import jakarta.persistence.EmbeddedId
import jakarta.persistence.Entity
import jakarta.persistence.Table
import java.io.Serializable

@Embeddable
data class MapLoadMonthlyId(
    @Column(name = "provider", length = 32)
    val provider: String = "",

    /** `yyyy-MM` (KST) */
    @Column(name = "usage_month", length = 7)
    val usageMonth: String = "",
) : Serializable

/** 지도별 월 사용량. 증가는 원자적 문장으로만 한다(`MapLoadMonthlyJpaRepository`). */
@Entity
@Table(name = "map_load_monthly")
class MapLoadMonthlyJpaEntity(
    @EmbeddedId
    val id: MapLoadMonthlyId = MapLoadMonthlyId(),

    @Column(name = "used", nullable = false)
    val used: Long = 0,
)
