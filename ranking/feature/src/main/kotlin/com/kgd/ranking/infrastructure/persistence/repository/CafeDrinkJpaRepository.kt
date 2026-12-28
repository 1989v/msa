package com.kgd.ranking.infrastructure.persistence.repository

import com.kgd.ranking.infrastructure.persistence.entity.CafeDrinkJpaEntity
import org.springframework.data.jpa.repository.JpaRepository
import org.springframework.data.jpa.repository.Modifying
import org.springframework.data.jpa.repository.Query
import java.time.LocalDate

interface CafeDrinkJpaRepository : JpaRepository<CafeDrinkJpaEntity, Long> {
    fun findByBrandSlug(brandSlug: String): List<CafeDrinkJpaEntity>
    fun findByBrandSlugAndMenuNameAndTemperatureAndSizeLabelAndCaffeineStatus(brand: String, menu: String, temperature: String, size: String, status: com.kgd.ranking.domain.cafe.model.CaffeineStatus): CafeDrinkJpaEntity?
    fun deleteByBrandSlugIn(brands: Collection<String>)
    @Modifying
    @Query("update CafeDrinkJpaEntity d set d.checkedAt = :date where d.brandSlug = :brand and d.menuName = :menu and d.temperature = :temperature and d.sizeLabel = :size and d.caffeineStatus = :status and d.checkedAt < :date")
    fun renewCheckedAt(brand: String, menu: String, temperature: String, size: String, status: com.kgd.ranking.domain.cafe.model.CaffeineStatus, date: LocalDate): Int
}

interface CafeEffectiveDrinkJpaRepository : JpaRepository<com.kgd.ranking.infrastructure.persistence.entity.CafeEffectiveDrinkJpaEntity, Long> {
    fun findByBrandSlugAndMenuNameAndTemperatureAndSizeLabelAndCaffeineStatus(brand: String, menu: String, temperature: String, size: String, status: com.kgd.ranking.domain.cafe.model.CaffeineStatus): com.kgd.ranking.infrastructure.persistence.entity.CafeEffectiveDrinkJpaEntity?
    fun deleteByBrandSlugIn(brands: Collection<String>)
    @Modifying
    @Query("update CafeEffectiveDrinkJpaEntity d set d.checkedAt = :date, d.officialCheckedAt = :date where d.brandSlug = :brand and d.menuName = :menu and d.temperature = :temperature and d.sizeLabel = :size and d.caffeineStatus = :status and d.checkedAt < :date")
    fun renewCheckedAt(brand: String, menu: String, temperature: String, size: String, status: com.kgd.ranking.domain.cafe.model.CaffeineStatus, date: LocalDate): Int
}
