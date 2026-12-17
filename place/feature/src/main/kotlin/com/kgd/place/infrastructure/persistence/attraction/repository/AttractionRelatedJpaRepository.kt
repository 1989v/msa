package com.kgd.place.infrastructure.persistence.attraction.repository

import com.kgd.place.infrastructure.persistence.attraction.entity.AttractionRelatedJpaEntity
import org.springframework.data.jpa.repository.JpaRepository
import org.springframework.data.jpa.repository.Modifying
import org.springframework.data.jpa.repository.Query
import org.springframework.data.repository.query.Param

interface AttractionRelatedJpaRepository : JpaRepository<AttractionRelatedJpaEntity, Long> {

    /**
     * 그 시군구의 행을 지운다. 벌크 DELETE 라 바로 실행된다 — `deleteAll(엔티티)` 는 flush 때 INSERT 를 먼저 보내
     * 같은 (시군구, 출발) 유니크 키에 걸린다(집중률과 같은 이유).
     */
    @Modifying
    @Query("DELETE FROM AttractionRelatedJpaEntity r WHERE r.signguCd = :signguCd")
    fun deleteBySignguCd(@Param("signguCd") signguCd: String): Int

    /** 시군구별 최신 기준 월 — [0] 시군구 코드, [1] 기준 월. */
    @Query("SELECT r.signguCd, MAX(r.baseYm) FROM AttractionRelatedJpaEntity r GROUP BY r.signguCd")
    fun findLatestBaseYmBySigungu(): List<Array<Any>>

    /**
     * 대상 관광지 id 별 출발 수 — [0] 관광지 id, [1] 출발 수. 자기 자신을 대상으로 가진 출발은 세지 않는다.
     * 포함 매칭 중 「상호/지점」 표기(`하운드호텔/경주불국사점`)는 뺀다 — 이름만 빌린 가게가 그 관광지로 이어진 것이다.
     * name 의 문자셋을 적는 이유: 적지 않으면 접속 문자셋을 따라가 한글이 NULL 이 되고 LIKE 판정이 빠진다.
     */
    @Query(
        value = """
        SELECT t.aid, COUNT(DISTINCT r.id)
        FROM attraction_related r
        JOIN JSON_TABLE(r.targets, '$[*]' COLUMNS (
            aid BIGINT PATH '$.attractionId',
            name VARCHAR(200) CHARACTER SET utf8mb4 PATH '$.name',
            method VARCHAR(12) PATH '$.matchMethod'
        )) t
        WHERE t.aid IS NOT NULL
          AND (r.attraction_id IS NULL OR r.attraction_id <> t.aid)
          AND NOT (t.method = 'CONTAINS' AND t.name LIKE '%/%')
        GROUP BY t.aid
        """,
        nativeQuery = true,
    )
    fun countCoVisits(): List<Array<Any>>

    fun findByAttractionIdInAndMatchMethodIn(attractionIds: Collection<Long>, matchMethods: Collection<String>): List<AttractionRelatedJpaEntity>
}
