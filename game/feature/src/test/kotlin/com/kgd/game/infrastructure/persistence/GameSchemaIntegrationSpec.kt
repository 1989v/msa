package com.kgd.game.infrastructure.persistence

import com.kgd.game.infrastructure.persistence.catalog.adapter.GameRepositoryAdapter
import com.kgd.game.infrastructure.persistence.catalog.repository.GamePlatformReleaseJpaRepository
import com.kgd.game.infrastructure.persistence.catalog.entity.GamePlatformReleaseJpaEntity
import com.kgd.game.domain.catalog.model.PlatformReleaseStatus
import com.kgd.game.domain.catalog.model.PlatformAudience
import com.kgd.game.domain.catalog.model.GamePlatformRelease
import com.kgd.game.domain.catalog.model.GamePlatform
import com.kgd.game.application.catalog.port.GameSearchCriteria
import com.kgd.game.application.catalog.dto.GameSort
import com.kgd.game.domain.catalog.model.EngineType
import com.kgd.game.domain.catalog.model.GameStatus
import com.kgd.game.domain.catalog.model.Genre
import com.kgd.game.domain.catalog.model.GameStats
import com.kgd.game.domain.catalog.model.LoadType
import com.kgd.game.domain.catalog.model.Orientation
import com.kgd.game.infrastructure.config.GameDataSourceConfig
import com.kgd.game.infrastructure.persistence.catalog.entity.GameJpaEntity
import com.kgd.game.infrastructure.persistence.catalog.entity.GameStatsJpaEntity
import com.kgd.game.infrastructure.persistence.catalog.repository.GameStatsJpaRepository
import com.kgd.game.infrastructure.persistence.catalog.repository.GameJpaRepository
import com.kgd.game.infrastructure.persistence.catalog.repository.GameQueryRepository
import com.kgd.game.infrastructure.persistence.catalog.repository.GameTagMapJpaRepository
import com.kgd.game.domain.play.model.ScoreBoardKey
import com.kgd.game.domain.play.model.ScoreTrack
import com.kgd.game.infrastructure.persistence.play.adapter.GameScoreRepositoryAdapter
import com.kgd.game.infrastructure.persistence.play.entity.GameScoreDailyJpaEntity
import com.kgd.game.infrastructure.persistence.play.entity.GameScoreJpaEntity
import com.kgd.game.infrastructure.persistence.play.repository.GameScoreDailyJpaRepository
import com.kgd.game.infrastructure.persistence.play.repository.GameScoreJpaRepository
import com.kgd.game.domain.suggestion.model.GameSuggestion
import com.kgd.game.domain.suggestion.model.ReplyAuthorType
import com.kgd.game.domain.suggestion.model.SuggestionStatus
import com.kgd.game.infrastructure.persistence.suggestion.adapter.GameSuggestionRepositoryAdapter
import com.kgd.game.infrastructure.persistence.suggestion.adapter.SuggestionReplyRepositoryAdapter
import org.springframework.data.domain.Sort
import io.kotest.assertions.throwables.shouldThrow
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.extensions.spring.SpringExtension
import io.kotest.matchers.collections.shouldContain
import io.kotest.matchers.collections.shouldNotContain
import io.kotest.matchers.ints.shouldBeGreaterThan
import io.kotest.matchers.ints.shouldBeLessThan
import io.kotest.matchers.shouldBe
import org.springframework.beans.factory.annotation.Autowired
import org.springframework.beans.factory.annotation.Qualifier
import org.springframework.boot.autoconfigure.EnableAutoConfiguration
import org.springframework.boot.test.context.SpringBootTest
import org.springframework.context.annotation.Bean
import org.springframework.context.annotation.Import
import org.springframework.context.annotation.Primary
import org.springframework.dao.DataIntegrityViolationException
import org.springframework.data.domain.PageRequest
import org.springframework.test.context.DynamicPropertyRegistry
import org.springframework.test.context.DynamicPropertySource
import org.testcontainers.DockerClientFactory
import org.testcontainers.containers.MySQLContainer
import org.testcontainers.utility.DockerImageName
import java.time.LocalDate
import com.kgd.game.application.profile.port.GamePlayerOwner
import com.kgd.game.application.profile.service.GamePlayerProfileService
import com.kgd.game.infrastructure.persistence.profile.adapter.GamePlayerProfileAdapter
import com.kgd.game.infrastructure.persistence.profile.entity.GamePlayerProfileJpaEntity
import com.kgd.game.infrastructure.persistence.profile.repository.GamePlayerProfileJpaRepository
import com.kgd.game.infrastructure.persistence.play.adapter.MemberGameRecordAdapter
import com.kgd.game.infrastructure.persistence.play.adapter.RecentPlayAdapter
import com.kgd.game.infrastructure.persistence.play.entity.GamePlaySessionJpaEntity
import com.kgd.game.application.play.port.RecentPlayCount
import com.kgd.game.domain.play.model.DeviceType
import com.kgd.game.infrastructure.persistence.play.repository.GamePlaySessionJpaRepository
import com.kgd.game.infrastructure.persistence.play.repository.GameSaveDataJpaRepository
import com.kgd.game.infrastructure.persistence.play.repository.GamePlayerScoreJpaRepository
import com.kgd.game.infrastructure.persistence.play.repository.GamePlayerScoreDailyJpaRepository
import com.kgd.game.infrastructure.persistence.play.entity.GamePlayerScoreJpaEntity
import com.kgd.game.infrastructure.persistence.play.entity.GamePlayerScoreDailyJpaEntity
import com.kgd.common.exception.BusinessException
import com.kgd.common.exception.ErrorCode
import org.springframework.transaction.PlatformTransactionManager
import org.springframework.transaction.support.TransactionTemplate
import java.util.UUID
import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import javax.sql.DataSource

/**
 * ADR-0059 — game 슬라이스의 배포 전 스키마/쿼리 검증.
 *
 * 실제 MySQL 컨테이너에서 확증하는 것:
 *  1) 전용 Flyway(`classpath:gamedb/migration`)가 V1 스키마 + V2 시드를 적용한다.
 *  2) `ddl-auto=validate` 로 JPA 엔티티 매핑이 마이그레이션 스키마와 정확히 일치한다.
 *  3) Querydsl 리스트(정렬 3종·태그 필터)와 태그 교집합 유사게임 SQL 이 MySQL 에서 실행된다.
 *
 * Docker 부재 시 skip.
 */
private val dockerAvailable: Boolean =
    runCatching { DockerClientFactory.instance().isDockerAvailable }.getOrDefault(false)

@Suppress("unused")
fun isGameDockerAvailable(): Boolean = dockerAvailable

private const val DRAFT_SLUG = "zz-admin-draft-fixture"

/** 시드는 전부 PUBLISHED 라 상태 무관 조회를 확증하려면 비공개 상태 행을 직접 하나 심어야 한다 */
private fun draftFixture() = GameJpaEntity(
    slug = DRAFT_SLUG,
    title = "어드민 초안 픽스처",
    description = "상태 무관 조회 검증용",
    titleEn = "Admin Draft Fixture",
    descriptionEn = null,
    thumbnailUrl = "/thumbs/draft.png",
    coverUrl = null,
    engineType = EngineType.HTML5,
    loadType = LoadType.IFRAME,
    entryUrl = "/games/$DRAFT_SLUG/index.html",
    orientation = Orientation.BOTH,
    supportsMobile = true,
    developerName = "kgd",
    sdkIntegrated = false,
    status = GameStatus.DRAFT,
    genre = Genre.STRATEGY,
    releasedAt = null,
    contentUpdatedAt = null,
)

private fun publicCriteria(tag: String? = null, sort: GameSort = GameSort.TRENDING) =
    GameSearchCriteria(tag = tag, statuses = setOf(GameStatus.PUBLISHED), sort = sort)

@SpringBootTest(
    classes = [GameSchemaIntegrationSpec.Ctx::class],
    properties = [
        "spring.main.web-application-type=none",
        // 호스트(Boot) Flyway 는 끄고, game 전용 Flyway 만 돌려 분리를 검증
        "spring.flyway.enabled=false",
        "game.flyway.enabled=true",
        "spring.jpa.hibernate.ddl-auto=validate",
    ],
)
@org.junit.jupiter.api.condition.EnabledIf(
    value = "com.kgd.game.infrastructure.persistence.GameSchemaIntegrationSpecKt#isGameDockerAvailable",
    disabledReason = "Docker 미연결 — Testcontainers MySQL 사용 불가",
)
class GameSchemaIntegrationSpec(
    @Autowired private val platformReleases: GamePlatformReleaseJpaRepository,
    @Autowired private val gameRepository: GameJpaRepository,
    @Autowired private val queryRepository: GameQueryRepository,
    @Autowired private val tagMapRepository: GameTagMapJpaRepository,
    @Autowired private val scoreRepository: GameScoreJpaRepository,
    @Autowired private val statsRepository: GameStatsJpaRepository,
    @Autowired private val dailyScoreRepository: GameScoreDailyJpaRepository,
    @Autowired private val suggestionAdapter: GameSuggestionRepositoryAdapter,
    @Autowired private val replyAdapter: SuggestionReplyRepositoryAdapter,
    @Autowired @Qualifier("gameDataSource") private val gameDataSource: DataSource,
    @Autowired private val profiles: GamePlayerProfileJpaRepository,
    @Autowired private val playerScores: GamePlayerScoreJpaRepository,
    @Autowired private val playerDaily: GamePlayerScoreDailyJpaRepository,
    @Autowired private val profileService: GamePlayerProfileService,
    @Autowired private val sessions: GamePlaySessionJpaRepository,
    @Autowired private val saves: GameSaveDataJpaRepository,
    @Autowired @Qualifier("gameTransactionManager") private val transactionManager: PlatformTransactionManager,
) : BehaviorSpec({

    val pageable = PageRequest.of(0, 10)

    Given("platform edition persistence") {
        Then("round-trips string Place IDs, enforces uniqueness and permits clearing a draft")
            .config(enabledIf = { dockerAvailable }) {
                val gameId = requireNotNull(gameRepository.findBySlug("snake")?.id)
                val release = GamePlatformRelease(gameId,
                    GamePlatform.ROBLOX, "12345678901234567890",
                    PlatformReleaseStatus.BETA,
                    PlatformAudience.PUBLIC)
                val saved = platformReleases.saveAndFlush(GamePlatformReleaseJpaEntity.fromDomain(release))
                try {
                    val loaded = platformReleases.findByGameIdIn(listOf(gameId)).single()
                    loaded.toDomain().platformRef shouldBe "12345678901234567890"
                    loaded.toDomain().isPublic() shouldBe true
                    shouldThrow<DataIntegrityViolationException> {
                        platformReleases.saveAndFlush(GamePlatformReleaseJpaEntity.fromDomain(release))
                    }
                    loaded.replace(release.copy(platformRef = null, releaseStatus = PlatformReleaseStatus.DRAFT))
                    platformReleases.saveAndFlush(loaded)
                    platformReleases.findByGameIdIn(listOf(gameId)).single().toDomain().platformRef shouldBe null
                } finally { platformReleases.deleteById(requireNotNull(saved.id)) }
            }
    }


    Given("Bankshot metadata publication resource") {
        Then("resolves its playable entry in all public sorts and preserves retirement on an upload retry")
            .config(enabledIf = { dockerAvailable }) {
                val bankshot = requireNotNull(gameRepository.findBySlug("bankshot"))
                bankshot.status shouldBe GameStatus.BETA
                bankshot.tags shouldBe listOf("multiplayer", "physics", "beta")
                bankshot.entryUrl shouldBe "/games/bankshot-poc/index.html"
                bankshot.thumbnailUrl shouldBe "/games/bankshot-poc/cover.png"
                bankshot.toDomain().isPlayable() shouldBe true
                (bankshot.releasedAt != null) shouldBe true
                val visible = setOf(GameStatus.BETA, GameStatus.PUBLISHED)
                listOf(GameSort.NEW, GameSort.POPULAR, GameSort.TOP, GameSort.TRENDING).forEach { sort ->
                    val page = queryRepository.search(GameSearchCriteria(statuses = visible, sort = sort), PageRequest.of(0, 200))
                    page.content.map { it.slug } shouldContain "bankshot"
                }
                val originalRelease = bankshot.releasedAt
                gameDataSource.connection.use { connection ->
                    try {
                        connection.createStatement().use { it.executeUpdate("UPDATE game SET status='SUSPENDED' WHERE slug='bankshot'") }
                        repeat(2) {
                            org.springframework.jdbc.datasource.init.ScriptUtils.executeSqlScript(
                                connection, org.springframework.core.io.ClassPathResource("gamedb/migration/R__public_game_manifests.sql"),
                            )
                        }
                        val updated = requireNotNull(gameRepository.findBySlug("bankshot"))
                        updated.releasedAt shouldBe originalRelease
                        updated.status shouldBe GameStatus.SUSPENDED
                        val page = queryRepository.search(GameSearchCriteria(statuses = visible, sort = GameSort.NEW), PageRequest.of(0, 200))
                        page.content.map { it.slug } shouldNotContain "bankshot"
                        connection.createStatement().use { statement ->
                            statement.executeQuery("SELECT COUNT(*) FROM game WHERE slug='bankshot'").use { rows ->
                                rows.next(); rows.getInt(1) shouldBe 1
                            }
                            statement.executeQuery("SELECT COUNT(*) FROM game_stats WHERE game_id=${bankshot.id}").use { rows ->
                                rows.next(); rows.getInt(1) shouldBe 1
                            }
                        }
                    } finally {
                        connection.createStatement().use { it.executeUpdate("UPDATE game SET status='BETA' WHERE slug='bankshot'") }
                    }
                }
            }
    }

    Given("New uploads generated by the normal resource packaging task") {
        Then("inserts new releases, safely updates copy, and keeps original dates and rating counters")
            .config(enabledIf = { dockerAvailable }) {
                fun literal(value: String) = "CONVERT(X'" + value.toByteArray(Charsets.UTF_8)
                    .joinToString("") { "%02x".format(it.toInt() and 0xff) } + "' USING utf8mb4)"
                val generated = org.springframework.core.io.ClassPathResource("gamedb/migration/R__public_game_manifests.sql")
                    .getContentAsString(Charsets.UTF_8)
                val fixtureSlug = "publication-fixture"
                val nextSlug = "publication-next"
                val specialTitle = "Player's \\ goal"
                val initial = generated.replace(literal("bankshot"), literal(fixtureSlug))
                    .replace(literal("뱅크샷"), literal(specialTitle))
                    .replace(literal("[\"multiplayer\",\"physics\",\"beta\"]"), literal("[]"))
                gameDataSource.connection.use { connection ->
                    fun execute(sql: String) = org.springframework.jdbc.datasource.init.ScriptUtils.executeSqlScript(
                        connection, org.springframework.core.io.ByteArrayResource(sql.toByteArray(Charsets.UTF_8)),
                    )
                    try {
                        execute(initial)
                        val first = requireNotNull(gameRepository.findBySlug(fixtureSlug))
                        first.title shouldBe specialTitle
                        first.tags.isEmpty() shouldBe true
                        connection.createStatement().use {
                            it.executeUpdate("UPDATE game SET released_at='2026-01-01 00:00:00', content_updated_at='2026-01-02 00:00:00' WHERE slug='$fixtureSlug'")
                            it.executeUpdate("UPDATE game_stats SET play_count=17, rating_sum=16, rating_count=2 WHERE game_id=${first.id}")
                        }
                        execute(initial)
                        val unchanged = requireNotNull(gameRepository.findBySlug(fixtureSlug))
                        unchanged.releasedAt shouldBe java.time.Instant.parse("2026-01-01T00:00:00Z")
                        unchanged.contentUpdatedAt shouldBe java.time.Instant.parse("2026-01-02T00:00:00Z")
                        execute(initial.replace(literal(specialTitle), literal("Updated")))
                        requireNotNull(gameRepository.findBySlug(fixtureSlug)).title shouldBe "Updated"
                        requireNotNull(gameRepository.findBySlug(fixtureSlug)).releasedAt shouldBe unchanged.releasedAt
                        connection.createStatement().use { it.executeUpdate("UPDATE game SET status='DRAFT' WHERE slug='$fixtureSlug'") }
                        execute(initial)
                        requireNotNull(gameRepository.findBySlug(fixtureSlug)).status shouldBe GameStatus.DRAFT
                        execute(initial.replace(literal(fixtureSlug), literal(nextSlug)))
                        val page = queryRepository.search(GameSearchCriteria(statuses=setOf(GameStatus.BETA, GameStatus.PUBLISHED), sort=GameSort.NEW), PageRequest.of(0, 200))
                        page.content.first().slug shouldBe nextSlug
                        connection.createStatement().use { statement ->
                            statement.executeQuery("SELECT play_count,rating_sum,rating_count FROM game_stats WHERE game_id=${first.id}").use { rows ->
                                rows.next(); rows.getLong(1) shouldBe 17L; rows.getLong(2) shouldBe 16L; rows.getInt(3) shouldBe 2
                            }
                        }
                    } finally {
                        connection.createStatement().use { statement ->
                            statement.executeUpdate("DELETE FROM game_tag_map WHERE game_id IN (SELECT id FROM game WHERE slug IN ('$fixtureSlug','$nextSlug'))")
                            statement.executeUpdate("DELETE FROM game_stats WHERE game_id IN (SELECT id FROM game WHERE slug IN ('$fixtureSlug','$nextSlug'))")
                            statement.executeUpdate("DELETE FROM game WHERE slug IN ('$fixtureSlug','$nextSlug')")
                        }
                    }
                }
            }
    }

    Given("Sheath Watch collection and raid catalog (V122–V124)") {
        Then("registers the approved action game with ordinary public discovery and no SDK leaderboard")
            .config(enabledIf = { dockerAvailable }) {
                val sheath = requireNotNull(gameRepository.findBySlug("sheath-watch"))
                sheath.title shouldBe "이게 왜 칼집에서 나와?"
                sheath.titleEn shouldBe "Sheath Watch"
                sheath.status shouldBe GameStatus.PUBLISHED
                // Public detail and play resolve through GameQueryService.findVisibleGame/isPlayable.
                sheath.toDomain().isPlayable() shouldBe true
                sheath.genre shouldBe Genre.ACTION
                sheath.orientation shouldBe Orientation.BOTH
                sheath.loadType shouldBe LoadType.IFRAME
                sheath.entryUrl shouldBe "/games/sheath-watch/index.html"
                sheath.supportsMobile shouldBe true
                sheath.startFullscreen shouldBe true
                sheath.sdkIntegrated shouldBe false
                sheath.scoreBoards.isEmpty() shouldBe true
                sheath.tags shouldBe listOf("singleplayer", "beta")
                val descriptionEn = requireNotNull(sheath.descriptionEn)
                listOf("32종", "숙련 동전", "특수 효과 동전", "약점", "가드", "브라우저", "420", "장마다", "일반 라운드 두 번", "보스 연전", "강화 공방", "특수 효과 강화", "6초", "16–33마리", "가로·세로 방패", "대각선 착지", "두 박자 룬", "번호 순서 봉인과 매듭", "분노 패턴").forEach {
                    (it in sheath.description) shouldBe true
                }
                listOf("32 weapons", "mastery coins", "effect coins", "weak spot", "fresh slash", "this browser", "once per chapter", "two regular rounds", "Boss Rush", "six-second cooldown", "16–33 creatures", "directional shields", "diagonal landings", "two rune beats", "numbered seals and knots", "mixed chain").forEach {
                    (it in descriptionEn) shouldBe true
                }
                GameRepositoryAdapter(gameRepository, queryRepository, tagMapRepository)
                    .search(null, null, GameSort.NEW, PageRequest.of(0, 200))
                    .content.map { it.slug } shouldContain "sheath-watch"
                gameDataSource.connection.use { conn ->
                    conn.prepareStatement("SELECT COUNT(*) FROM game_stats WHERE game_id = ?").use { statement ->
                        statement.setLong(1, requireNotNull(sheath.id))
                        statement.executeQuery().use { rs -> rs.next(); rs.getInt(1) shouldBe 1 }
                    }
                    conn.prepareStatement("SELECT tag_slug FROM game_tag_map WHERE game_id = ? ORDER BY tag_slug").use { statement ->
                        statement.setLong(1, requireNotNull(sheath.id))
                        statement.executeQuery().use { rs ->
                            generateSequence { if (rs.next()) rs.getString(1) else null }.toList() shouldBe listOf("beta")
                        }
                    }
                }
            }
    }

    Given("game 전용 Flyway 가 적용된 game_db") {
        When("마이그레이션이 끝나면") {
            Then("초기 시드(V3 아케이드 2종 + V7 신규 2종)와 태그 매핑이 적재된다")
                .config(enabledIf = { dockerAvailable }) {
                    // 시드는 마이그레이션마다 늘어난다 — 최초 시드 8종을 하한으로 검증
                    (gameRepository.count() >= 8) shouldBe true
                    // V25 에서 태그를 플레이 속성 축으로 정리하고(genre 중복 제거) V27 이 역정규화된
                    // game.tags 를 map 과 다시 맞춘다 — 이 단언이 그 동기화까지 검증한다.
                    gameRepository.findBySlug("snake")?.tags shouldBe listOf("leaderboard")
                    // #23 흡수분은 정적 자산을 iframe 으로 임베드한다
                    gameRepository.findBySlug("snake")?.entryUrl shouldBe "/games/snake/index.html"
                    gameRepository.findBySlug("overworld-quest")?.loadType shouldBe LoadType.IFRAME
                    tagMapRepository.count().toInt() shouldBeGreaterThan 0
                }
        }

        When("광고 표를 찾으면 (V94)") {
            // 광고는 ads 서비스로 옮겨 갔다 — game 스키마에 옛 광고 표가 남아 있으면 안 된다
            Then("ad_placement·ad_policy·reward_grant 가 없다")
                .config(enabledIf = { dockerAvailable }) {
                    val remaining = gameDataSource.connection.use { conn ->
                        conn.prepareStatement(
                            "SELECT table_name FROM information_schema.tables " +
                                "WHERE table_schema = DATABASE() AND table_name IN ('ad_placement', 'ad_policy', 'reward_grant')",
                        ).executeQuery().use { rs -> generateSequence { if (rs.next()) rs.getString(1) else null }.toList() }
                    }
                    remaining shouldBe emptyList()
                }
        }

        When("정렬별 공개 리스트를 조회하면") {
            Then("공개/어드민 정렬 쿼리가 모두 MySQL 에서 실행된다")
                .config(enabledIf = { dockerAvailable }) {
                    GameSort.entries.forEach { sort ->
                        (queryRepository.search(publicCriteria(sort = sort), pageable).totalElements >= 8) shouldBe true
                    }
                }
        }

        When("태그로 필터링하면") {
            Then("해당 태그를 가진 게임만 반환된다")
                .config(enabledIf = { dockerAvailable }) {
                    // V25 에서 태그를 플레이 속성 축으로 정리 — 'memory' 같은 파편 태그는 제거됐다.
                    queryRepository.search(publicCriteria(tag = "open-world"), pageable)
                        .content.map { it.slug } shouldBe listOf("drift-continent")
                    // 정확 개수 대신 하한 — 시드 팩이 늘 때마다 깨지는 단언을 피한다
                    (queryRepository.search(publicCriteria(tag = "roguelike"), pageable)
                        .totalElements >= 4) shouldBe true
                }
        }

        When("어드민이 상태 무관으로 조회하면") {
            Then("공개 목록에 없는 DRAFT 도 보이고, 공개 목록은 그대로 PUBLISHED 만 남는다")
                .config(enabledIf = { dockerAvailable }) {
                    val draft = gameRepository.save(draftFixture())
                    try {
                        val adminSlugs = queryRepository
                            .search(GameSearchCriteria(sort = GameSort.UPDATED), PageRequest.of(0, 200))
                            .content.map { it.slug }
                        adminSlugs shouldContain DRAFT_SLUG

                        val publicSlugs = queryRepository
                            .search(publicCriteria(sort = GameSort.UPDATED), PageRequest.of(0, 200))
                            .content.map { it.slug }
                        publicSlugs shouldNotContain DRAFT_SLUG
                    } finally {
                        gameRepository.delete(draft)
                    }
                }

            Then("검색어·상태·장르 필터와 페이징·정렬이 각각 동작한다")
                .config(enabledIf = { dockerAvailable }) {
                    val draft = gameRepository.save(draftFixture())
                    try {
                        // 검색어 — 슬러그/제목 부분일치
                        queryRepository.search(GameSearchCriteria(q = "admin-draft"), pageable)
                            .content.map { it.slug } shouldBe listOf(DRAFT_SLUG)
                        queryRepository.search(GameSearchCriteria(q = "픽스처"), pageable)
                            .content.map { it.slug } shouldBe listOf(DRAFT_SLUG)

                        // 상태 필터 — **포함**을 본다. 시드에도 DRAFT 가 있을 수 있으므로
                        // (V60 네온 드리프터가 그렇다) "픽스처 하나뿐" 을 기대하면 시드가 늘 때마다 깨진다.
                        // 여기서 지키려는 것은 "DRAFT 로 거르면 DRAFT 만 나온다" 이다.
                        val drafts = queryRepository
                            .search(GameSearchCriteria(statuses = setOf(GameStatus.DRAFT)), PageRequest.of(0, 200))
                            .content
                        drafts.map { it.slug } shouldContain DRAFT_SLUG
                        drafts.map { it.status }.toSet() shouldBe setOf(GameStatus.DRAFT)

                        // 장르 필터
                        val strategy = queryRepository
                            .search(GameSearchCriteria(genre = Genre.STRATEGY), PageRequest.of(0, 200)).content
                        strategy.map { it.genre }.toSet() shouldBe setOf(Genre.STRATEGY)
                        strategy.map { it.slug } shouldContain DRAFT_SLUG

                        // 페이징 — 같은 정렬에서 1페이지와 2페이지가 겹치지 않는다
                        val first = queryRepository.search(GameSearchCriteria(sort = GameSort.TITLE), PageRequest.of(0, 5))
                        val second = queryRepository.search(GameSearchCriteria(sort = GameSort.TITLE), PageRequest.of(1, 5))
                        first.content.size shouldBe 5
                        first.content.map { it.slug }.intersect(second.content.map { it.slug }.toSet()) shouldBe emptySet()

                        // 정렬 — created/updated 는 내림차순 (제목 정렬은 DB collation 소관이라 실행만 확인)
                        val created = queryRepository
                            .search(GameSearchCriteria(sort = GameSort.CREATED), PageRequest.of(0, 200)).content
                            .map { it.createdAt }
                        created shouldBe created.sortedDescending()
                        val updated = queryRepository
                            .search(GameSearchCriteria(sort = GameSort.UPDATED), PageRequest.of(0, 200)).content
                            .map { it.updatedAt }
                        updated shouldBe updated.sortedDescending()
                    } finally {
                        gameRepository.delete(draft)
                    }
                }
        }

        When("기록이 있는 보드를 집계하면") {
            Then("(게임, 트랙, 보드) 로 묶여 최근 갱신순으로 나온다")
                .config(enabledIf = { dockerAvailable }) {
                    val a = gameRepository.findBySlug("snake")!!.id!!
                    val b = gameRepository.findBySlug("overworld-quest")!!.id!!
                    val rows = listOf(
                        GameScoreJpaEntity(gameId = a, nickname = "가", track = ScoreTrack.BASE, score = 10, detail = null),
                        GameScoreJpaEntity(gameId = a, nickname = "나", track = ScoreTrack.BASE, score = 20, detail = null),
                        GameScoreJpaEntity(gameId = a, nickname = "다", track = ScoreTrack.MODDED, score = 30, detail = null),
                        // 같은 게임·같은 트랙인데 모드가 다르다 — 합쳐지면 안 된다 (V59)
                        GameScoreJpaEntity(
                            gameId = a, nickname = "마", track = ScoreTrack.BASE, board = "rockfall",
                            score = 50, detail = null,
                        ),
                        GameScoreJpaEntity(gameId = b, nickname = "라", track = ScoreTrack.BASE, score = 40, detail = null),
                    ).map { scoreRepository.save(it) }
                    try {
                        // 집계 쿼리는 MySQL 의 ONLY_FULL_GROUP_BY 아래에서도 돌아야 한다
                        val boards = scoreRepository.findActiveBoards(PageRequest.of(0, 10))

                        // 닉네임 5개가 보드 4개로 접힌다 — 같은 (게임, 트랙, 보드) 만 한 줄
                        boards.map { Triple(it.gameId, it.track, it.board) }.toSet() shouldBe setOf(
                            Triple(a, ScoreTrack.BASE, ""),
                            Triple(a, ScoreTrack.MODDED, ""),
                            Triple(a, ScoreTrack.BASE, "rockfall"),
                            Triple(b, ScoreTrack.BASE, ""),
                        )
                        val lastAts = boards.map { it.lastAt }
                        lastAts shouldBe lastAts.sortedDescending()
                    } finally {
                        scoreRepository.deleteAll(rows)
                    }
                }
        }

        When("같은 사람이 하루에 여러 번 기록을 올리면") {
            Then("역대 보드와 무관하게 그날의 최고 하나만 남는다")
                .config(enabledIf = { dockerAvailable }) {
                    val gameId = gameRepository.findBySlug("snake")!!.id!!
                    val day = LocalDate.of(2026, 8, 23)
                    val adapter = GameScoreRepositoryAdapter(scoreRepository, dailyScoreRepository, playerScores, playerDaily, profiles)
                    val first = profileService.save(GamePlayerOwner(memberId = 60001), "하루")
                    val other = profileService.save(GamePlayerOwner(memberId = 60002), "이웃")
                    try {
                        // 역대 최고를 먼저 높게 세워 둔다 — 이후 런은 역대 보드를 건드리지 못한다
                        val base = ScoreBoardKey.DEFAULT
                        adapter.submit(gameId, ScoreTrack.BASE, base, "하루", 5_000, null, day, playerId = first.playerId)
                        adapter.submit(gameId, ScoreTrack.BASE, base, "하루", 900, null, day, playerId = first.playerId)
                        adapter.submit(gameId, ScoreTrack.BASE, base, "하루", 2_000, null, day, playerId = first.playerId)
                        adapter.submit(gameId, ScoreTrack.BASE, base, "이웃", 1_500, null, day, playerId = other.playerId)

                        // 유니크 키 (game_id, track, board, play_date, nickname) — 세 번 올려도 한 행
                        val mine = playerDaily
                            .findByGameIdAndTrackAndBoardAndPlayDateAndPlayerId(
                                gameId, ScoreTrack.BASE, "", day, first.playerId,
                            )!!
                        mine.score shouldBe 5_000

                        val board = adapter.topDaily(gameId, ScoreTrack.BASE, base, day, 10)
                        board.map { it.nickname } shouldBe listOf("하루", "이웃")
                        board.map { it.rank } shouldBe listOf(1, 2)

                        // 다른 날은 같은 닉네임이어도 별개 행이다
                        adapter.submit(gameId, ScoreTrack.BASE, base, "하루", 100, null, day.plusDays(1), playerId = first.playerId)
                        adapter.topDaily(gameId, ScoreTrack.BASE, base, day.plusDays(1), 10)
                            .map { it.score } shouldBe listOf(100L)
                        adapter.topDaily(gameId, ScoreTrack.BASE, base, day, 10).map { it.score } shouldBe
                            listOf(5_000L, 1_500L)
                    } finally {
                        playerDaily.deleteAll(playerDaily.findAll().filter { it.gameId == gameId })
                        playerScores.deleteAll(playerScores.findAll().filter { it.gameId == gameId })
                        profiles.deleteAllById(listOf(first.playerId, other.playerId))
                    }
                }

            Then("유니크 키가 같은 날 같은 닉네임의 둘째 행을 거부한다")
                .config(enabledIf = { dockerAvailable }) {
                    val gameId = gameRepository.findBySlug("snake")!!.id!!
                    val day = LocalDate.of(2026, 8, 24)
                    val first = dailyScoreRepository.save(
                        GameScoreDailyJpaEntity(
                            gameId = gameId, track = ScoreTrack.BASE, board = "", playDate = day,
                            nickname = "중복", score = 10, detail = null,
                        ),
                    )
                    try {
                        shouldThrow<DataIntegrityViolationException> {
                            dailyScoreRepository.saveAndFlush(
                                GameScoreDailyJpaEntity(
                                    gameId = gameId, track = ScoreTrack.BASE, board = "", playDate = day,
                                    nickname = "중복", score = 20, detail = null,
                                ),
                            )
                        }
                    } finally {
                        dailyScoreRepository.delete(first)
                    }
                }
        }

        When("유사 게임을 조회하면") {
            Then("태그를 공유하는 다른 게임만 반환된다 (자기 자신 제외)")
                .config(enabledIf = { dockerAvailable }) {
                    val target = gameRepository.findBySlug("snake")!!
                    val similar = queryRepository.findSimilar(target.id!!, limit = 8)

                    similar.size shouldBeGreaterThan 0
                    similar.map { it.slug } shouldNotContain "snake"
                }
        }

        When("개선 제안을 저장했다가 본문을 고치면 (V71)") {
            /**
             * 어댑터가 도메인 객체를 그대로 엔티티로 바꿔 저장하면 `created_at` 이 지금으로
             * 덮여 「언제 올라온 제안인가」가 사라진다. 실제 MySQL 로 왕복해야만 드러나는
             * 종류의 버그라 단위 테스트가 아니라 여기서 잡는다.
             */
            Then("접수 시각과 작성자는 그대로 남고 본문·상태만 바뀐다")
                .config(enabledIf = { dockerAvailable }) {
                    val gameId = gameRepository.findBySlug("snake")!!.id!!
                    val saved = suggestionAdapter.save(
                        GameSuggestion.open(gameId, memberId = 4242L, nickname = "활잡이", body = "보스 속도를 낮춰주세요"),
                    )
                    val id = saved.id!!
                    // 저장된 값끼리 비교한다 — MySQL DATETIME 은 초 단위라 메모리 값과는 애초에 다르다
                    val storedCreatedAt = suggestionAdapter.findById(id)!!.createdAt
                    val edited = suggestionAdapter.save(
                        suggestionAdapter.findById(id)!!
                            .editBy(4242L, "3스테이지도 같습니다")
                            .changeStatus(SuggestionStatus.APPLIED),
                    )

                    edited.id shouldBe id
                    edited.createdAt shouldBe storedCreatedAt
                    edited.memberId shouldBe 4242L
                    edited.nickname shouldBe "활잡이"
                    edited.body shouldBe "3스테이지도 같습니다"
                    edited.status shouldBe SuggestionStatus.APPLIED

                    // 답글은 시간순 한 줄기로 돌아온다 — 화면이 정렬을 다시 하지 않는다
                    replyAdapter.save(saved.reply(memberId = 4242L, isOperator = false, body = "2-3 진입 직후요"))
                    replyAdapter.save(saved.reply(memberId = 99L, isOperator = true, body = "1.2 에서 낮췄습니다"))
                    val replies = replyAdapter.findBySuggestionIds(listOf(id))
                    replies.map { it.authorType } shouldBe
                        listOf(ReplyAuthorType.AUTHOR, ReplyAuthorType.OPERATOR)
                    replies.last().authorName shouldBe GameSuggestion.OPERATOR_NAME

                    // 게임을 지정한 조회에 이 제안이 잡힌다
                    val page = suggestionAdapter.search(
                        gameId, SuggestionStatus.APPLIED,
                        // 서비스가 만드는 것과 **같은 정렬**을 쓴다 — 여기서만 다른 정렬을 쓰면
                        // 잘못된 속성명이 운영에서야 터진다
                        PageRequest.of(0, 10, Sort.by(Sort.Direction.DESC, "createdAt", "id")),
                    )
                    page.content.map { it.id } shouldContain id
                    // 수정이 행을 새로 만들지 않았다 — 같은 사람의 제안은 여전히 하나다
                    suggestionAdapter.search(gameId, null, PageRequest.of(0, 50))
                        .content.count { it.memberId == 4242L } shouldBe 1
                }
        }
    }

    /**
     * 인기 정렬은 「연 횟수 + 실제로 논 판 × 무게」다.
     *
     * **판정 근거는 MySQL 이 돌려준 순서**다 — 검사 안에서 점수를 다시 계산해 비교하면
     * 공식의 사본을 재게 되어, SQL 이 열을 아예 안 읽어도 초록불이 난다.
     */
    Given("두 게임의 이번 주 집계가 다를 때") {
        fun setStats(gameId: Long, opened: Long, engaged: Long) {
            val stats = GameStats.restore(gameId, 0, 0, 0, opened, engaged)
            statsRepository.save(GameStatsJpaEntity.fromDomain(stats))
        }

        fun trendingOrder(): List<String> =
            queryRepository.search(publicCriteria(sort = GameSort.TRENDING), PageRequest.of(0, 5))
                .content.map { it.slug }

        When("논 판이 적은 쪽이 연 횟수만 훨씬 많으면") {
            Then("실제로 논 쪽이 앞선다 — 열기만 한 것으로는 못 이긴다")
                .config(enabledIf = { dockerAvailable }) {
                    val skimmed = gameRepository.findBySlug("snake")!!.id!!
                    val played = gameRepository.findBySlug("overworld-quest")!!.id!!
                    setStats(skimmed, opened = 10, engaged = 0) // 점수 10
                    setStats(played, opened = 1, engaged = 5) // 점수 1 + 2×5 = 11

                    val order = trendingOrder()

                    order.indexOf("overworld-quest") shouldBeLessThan order.indexOf("snake")
                }
        }

        When("반대로 뒤집으면") {
            Then("순서도 뒤집힌다 — 정렬이 이 열을 실제로 읽는다")
                .config(enabledIf = { dockerAvailable }) {
                    val a = gameRepository.findBySlug("snake")!!.id!!
                    val b = gameRepository.findBySlug("overworld-quest")!!.id!!
                    setStats(a, opened = 1, engaged = 5) // 11
                    setStats(b, opened = 10, engaged = 0) // 10

                    val order = trendingOrder()

                    order.indexOf("snake") shouldBeLessThan order.indexOf("overworld-quest")
                }
        }
    }
    Given("ADR-0102 account-owned profiles and scores") {
        Then("GET never claims; explicit PUT keeps playerId and rollback preserves guest ownership").config(enabledIf = { dockerAvailable }) {
            val guest = GamePlayerOwner(guestTokenHash = "a".repeat(64))
            val original = profileService.save(guest, "게스트원본")
            val member = GamePlayerOwner(memberId = 70001, guestTokenHash = guest.guestTokenHash)
            profileService.get(member) shouldBe null
            val occupied = profileService.save(GamePlayerOwner(memberId = 70002), "이미사용중")
            shouldThrow<BusinessException> { profileService.save(member, "이미사용중") }.errorCode shouldBe ErrorCode.DUPLICATE_RESOURCE
            profileService.get(guest)?.playerId shouldBe original.playerId
            profiles.findById(original.playerId).orElseThrow().memberId shouldBe null
            val claimed = profileService.save(member, "새회원이름")
            claimed.playerId shouldBe original.playerId
            profileService.get(guest) shouldBe null
            profileService.get(GamePlayerOwner(memberId = 70001))?.nickname shouldBe "새회원이름"
            val another = profileService.save(GamePlayerOwner(guestTokenHash = "b".repeat(64)), "다른게스트")
            profileService.save(GamePlayerOwner(memberId = 70002, guestTokenHash = "b".repeat(64)), "회원우선").playerId shouldBe occupied.playerId
            profileService.get(GamePlayerOwner(guestTokenHash = "b".repeat(64)))?.playerId shouldBe another.playerId
        }
        Then("simultaneous normalized nickname creation has one winner").config(enabledIf = { dockerAvailable }) {
            val executor = Executors.newFixedThreadPool(2)
            val ready = CountDownLatch(2)
            val start = CountDownLatch(1)
            try {
                val attempts = listOf(71001L to "ＮｉｃｋＲａｃｅ", 71002L to "nickrace").map { (id, nick) ->
                    executor.submit<Boolean> {
                        ready.countDown(); start.await(10, TimeUnit.SECONDS)
                        try { profileService.save(GamePlayerOwner(memberId = id), nick); true }
                        catch (e: BusinessException) { e.errorCode shouldBe ErrorCode.DUPLICATE_RESOURCE; false }
                    }
                }
                ready.await(10, TimeUnit.SECONDS) shouldBe true
                start.countDown()
                attempts.map { it.get(20, TimeUnit.SECONDS) }.count { it } shouldBe 1
            } finally { executor.shutdownNow() }
        }
        Then("최근 플레이 집계는 기간 안의 세션만 세고, 20초 이상 머문 판을 따로 센다").config(enabledIf = { dockerAvailable }) {
            val gameId = gameRepository.findBySlug("snake")!!.id!!
            val adapter = RecentPlayAdapter(sessions)
            val now = java.time.Instant.now()
            val since = now.minus(90, java.time.temporal.ChronoUnit.DAYS)
            val base = adapter.countSince(since)[gameId] ?: RecentPlayCount(plays = 0, engaged = 0)
            fun session(key: String, startedAt: java.time.Instant, durationSec: Long?) = sessions.saveAndFlush(
                GamePlaySessionJpaEntity(sessionKey = key, gameId = gameId, memberId = null, deviceType = DeviceType.MOBILE,
                    startedAt = startedAt, endedAt = durationSec?.let { startedAt.plusSeconds(it) }, durationSec = durationSec))
            val rows = listOf(
                session("popular-open", now.minusSeconds(3600), null),      // 열어만 봤다
                session("popular-short", now.minusSeconds(7200), 5),        // 머문 시간 미달
                session("popular-edge", now.minusSeconds(10800), 20),       // 딱 기준
                session("popular-long", now.minusSeconds(14400), 600),
                session("popular-old", now.minus(120, java.time.temporal.ChronoUnit.DAYS), 600), // 기간 밖
            )
            try {
                adapter.countSince(since)[gameId] shouldBe RecentPlayCount(plays = base.plays + 4, engaged = base.engaged + 2)
            } finally { sessions.deleteAll(rows) }
        }
        Then("parallel score updates serialize on profile; legacy remains separate and rename projects current name").config(enabledIf = { dockerAvailable }) {
            val gameId = gameRepository.findBySlug("snake")!!.id!!
            val owner = GamePlayerOwner(memberId = 72001)
            val profile = profileService.save(owner, "같은표시이름")
            val legacy = scoreRepository.saveAndFlush(GameScoreJpaEntity(gameId = gameId, nickname = profile.nickname,
                memberId = 72001, board = "profile-test", score = 150, detail = "legacy"))
            val adapter = GameScoreRepositoryAdapter(scoreRepository, dailyScoreRepository, playerScores, playerDaily, profiles)
            val records = MemberGameRecordAdapter(sessions, scoreRepository, saves, playerScores, profiles)
            records.summarize(gameId, 72001).bestScore shouldBe null
            val profileAdapter = GamePlayerProfileAdapter(profiles)
            val executor = Executors.newFixedThreadPool(3)
            val tx = TransactionTemplate(transactionManager).apply { isolationLevel = org.springframework.transaction.TransactionDefinition.ISOLATION_READ_COMMITTED }
            val board = ScoreBoardKey.from("profile-test")
            val day = LocalDate.of(2026, 9, 27)
            try {
                val results = listOf(100L, 300L, 200L).map { score -> executor.submit {
                    tx.executeWithoutResult {
                        val locked = profileAdapter.findForUpdate(owner)!!
                        adapter.submit(gameId, ScoreTrack.BASE, board, "forged", score, null, day, playerId = locked.playerId)
                    }
                } }
                results.forEach { it.get(20, TimeUnit.SECONDS) }
                playerScores.findByGameIdAndTrackAndBoardAndPlayerId(gameId, ScoreTrack.BASE, board.value, profile.playerId)?.score shouldBe 300L
                playerDaily.findByGameIdAndTrackAndBoardAndPlayDateAndPlayerId(gameId, ScoreTrack.BASE, board.value, day, profile.playerId)?.score shouldBe 300L
                tx.execute { adapter.submit(gameId, ScoreTrack.BASE, board, "forged", 100, null, day, playerId = profile.playerId) } shouldBe (false to 1)
                profileService.save(owner, "새이름랭킹")
                val rows = adapter.top(gameId, ScoreTrack.BASE, board, 10)
                rows.map { it.nickname } shouldBe listOf("새이름랭킹", "같은표시이름")
                rows.map { it.playerId } shouldBe listOf(profile.playerId, null)
                rows.map { it.legacy } shouldBe listOf(false, true)
                scoreRepository.findById(legacy.id!!).orElseThrow().score shouldBe 150L
                records.summarize(gameId, 72001).bestScore shouldBe 300L
                val leader = scoreRepository.saveAndFlush(GameScoreJpaEntity(gameId = gameId, nickname = "과거1등",
                    board = board.value, score = 500, detail = null))
                try {
                    tx.execute { adapter.submit(gameId, ScoreTrack.BASE, board, "forged", 250, null, day, playerId = profile.playerId) } shouldBe (false to 2)
                    adapter.top(gameId, ScoreTrack.BASE, board, 10).map { it.rank } shouldBe listOf(1, 2, 3)
                    records.summarize(gameId, 72001).bestRank shouldBe 2
                } finally { scoreRepository.deleteById(leader.id!!) }
                shouldThrow<DataIntegrityViolationException> {
                    playerScores.saveAndFlush(GamePlayerScoreJpaEntity(gameId = gameId, track = ScoreTrack.BASE, board = board.value,
                        playerId = profile.playerId, score = 999, detail = null))
                }
                shouldThrow<DataIntegrityViolationException> {
                    playerDaily.saveAndFlush(GamePlayerScoreDailyJpaEntity(gameId = gameId, track = ScoreTrack.BASE, board = board.value,
                        playDate = day, playerId = profile.playerId, score = 999, detail = null))
                }
            } finally { executor.shutdownNow(); scoreRepository.deleteById(legacy.id!!) }
        }
        Then("profile owner XOR is enforced by MySQL").config(enabledIf = { dockerAvailable }) {
            shouldThrow<DataIntegrityViolationException> {
                profiles.saveAndFlush(GamePlayerProfileJpaEntity(UUID.randomUUID().toString(), null, null, "주인없음", "주인없음"))
            }
            shouldThrow<DataIntegrityViolationException> {
                profiles.saveAndFlush(GamePlayerProfileJpaEntity(UUID.randomUUID().toString(), 73001, "c".repeat(64), "둘다있음", "둘다있음"))
            }
        }
    }

}) {

    override fun extensions() = listOf(SpringExtension)

    /**
     * game 슬라이스만 좁게 로드. 호스트(code-dictionary:app)가 제공하는 `@Primary` DataSource 를
     * 테스트에서 대신 제공해 Boot 의 EntityManagerFactoryBuilder 를 구성한다.
     */
    @EnableAutoConfiguration
    @Import(
        GameDataSourceConfig::class,
        GameQueryRepository::class,
        // 컴포넌트 스캔이 없는 좁은 슬라이스라 어댑터는 이름으로 들여온다
        GameSuggestionRepositoryAdapter::class,
        SuggestionReplyRepositoryAdapter::class,
        GamePlayerProfileAdapter::class,
        GamePlayerProfileService::class,
    )
    open class Ctx {
        @Bean
        @Primary
        open fun primaryDataSource(@Qualifier("gameDataSource") gameDataSource: DataSource): DataSource =
            gameDataSource
    }

    companion object {
        @JvmStatic
        private val mysql: MySQLContainer<*>? = if (dockerAvailable) {
            MySQLContainer(DockerImageName.parse("mysql:8.0.33"))
                .withDatabaseName("game_db")
                .withUsername("root")
                .withPassword("test")
                .also { it.start() }
        } else {
            null
        }

        @JvmStatic
        @DynamicPropertySource
        fun props(registry: DynamicPropertyRegistry) {
            val container = mysql ?: return
            for (role in listOf("master", "replica")) {
                registry.add("spring.datasource.game.$role.jdbc-url") { container.jdbcUrl }
                registry.add("spring.datasource.game.$role.username") { container.username }
                registry.add("spring.datasource.game.$role.password") { container.password }
                registry.add("spring.datasource.game.$role.driver-class-name") { "com.mysql.cj.jdbc.Driver" }
            }
        }
    }
}
