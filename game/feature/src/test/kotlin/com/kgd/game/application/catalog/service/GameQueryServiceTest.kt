package com.kgd.game.application.catalog.service

import com.kgd.game.domain.catalog.model.PlatformReleaseStatus
import com.kgd.game.domain.catalog.model.PlatformAudience
import com.kgd.game.domain.catalog.model.GamePlatformRelease
import com.kgd.game.domain.catalog.model.GamePlatform
import com.kgd.game.application.catalog.usecase.ListGamesUseCase
import com.kgd.game.application.catalog.port.GamePlatformReleasePort
import com.kgd.common.shortlink.ShortCode
import com.kgd.common.shortlink.ShortLinkProperties
import com.kgd.common.shortlink.ShortLinks
import com.kgd.game.application.catalog.dto.GameSort
import com.kgd.game.application.catalog.port.FavoriteCountPort
import com.kgd.game.application.catalog.port.GameCollectionRepositoryPort
import com.kgd.game.application.catalog.port.GameRepositoryPort
import com.kgd.game.application.catalog.port.GameStatsRepositoryPort
import com.kgd.game.application.catalog.usecase.GetGameDetailUseCase
import com.kgd.game.application.play.port.RecentPlayCount
import com.kgd.game.application.play.port.RecentPlayPort
import com.kgd.game.domain.catalog.exception.GameNotFoundException
import com.kgd.game.domain.catalog.model.CollectionType
import com.kgd.game.domain.catalog.model.EngineType
import com.kgd.game.domain.catalog.model.Game
import com.kgd.game.domain.catalog.model.GameCollection
import com.kgd.game.domain.catalog.model.GamePopularity
import com.kgd.game.domain.catalog.model.GameStats
import com.kgd.game.domain.catalog.model.GameStatus
import com.kgd.game.domain.catalog.model.Genre
import com.kgd.game.domain.catalog.model.LoadType
import com.kgd.game.domain.catalog.model.Orientation
import io.kotest.assertions.throwables.shouldThrow
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.nulls.shouldBeNull
import io.kotest.matchers.shouldBe
import io.kotest.matchers.string.shouldStartWith
import io.mockk.every
import io.mockk.mockk
import io.mockk.slot
import java.time.Duration
import java.time.Instant
import org.springframework.data.domain.PageImpl
import org.springframework.data.domain.PageRequest

class GameQueryServiceTest : BehaviorSpec({

    val shortLinks = ShortLinks(ShortLinkProperties())

    fun gameWith(id: Long, slug: String, status: GameStatus): Game = Game.restore(
        id = id,
        slug = slug,
        title = slug,
        description = "",
        thumbnailUrl = "/t.png",
        coverUrl = null,
        engineType = EngineType.HTML5,
        loadType = LoadType.IFRAME,
        entryUrl = "/game-assets/$slug/",
        orientation = Orientation.BOTH,
        supportsMobile = true,
        developerName = "kgd",
        sdkIntegrated = false,
        status = status,
        genre = Genre.CASUAL,
        tags = listOf("puzzle"),
        releasedAt = Instant.parse("2026-07-01T00:00:00Z"),
        contentUpdatedAt = null,
    )

    given("게임 상세 조회 시") {
        `when`("PUBLISHED 게임이면") {
            then("통계와 함께 반환되어야 한다") {
                val gameRepository = mockk<GameRepositoryPort>()
                val statsRepository = mockk<GameStatsRepositoryPort>()
                val service = GameQueryService(gameRepository, statsRepository, mockk(), mockk(relaxed = true), shortLinks, mockk(relaxed = true), mockk(relaxed = true), mockk(relaxed = true))

                every { gameRepository.findBySlug("alpha") } returns gameWith(1L, "alpha", GameStatus.PUBLISHED)
                every { statsRepository.findByGameId(1L) } returns
                    GameStats.restore(gameId = 1L, playCount = 120, ratingSum = 91, ratingCount = 10, weeklyPlayCount = 12)

                val detail = service.execute(GetGameDetailUseCase.Query("alpha"))

                detail.slug shouldBe "alpha"
                detail.playCount shouldBe 120
                detail.ratingAvg shouldBe 9.1
            }
        }

        `when`("단축 주소 노출이 켜져 있으면") {
            then("shortUrl 이 apex /g/ 로 시작하고, 코드를 디코딩하면 그 게임 id 다") {
                val gameRepository = mockk<GameRepositoryPort>()
                val statsRepository = mockk<GameStatsRepositoryPort>()
                val exposed = ShortLinks(ShortLinkProperties(expose = true))
                val service = GameQueryService(gameRepository, statsRepository, mockk(), mockk(relaxed = true), exposed, mockk(relaxed = true), mockk(relaxed = true), mockk(relaxed = true))
                every { gameRepository.findBySlug("alpha") } returns gameWith(4242L, "alpha", GameStatus.BETA)
                every { statsRepository.findByGameId(4242L) } returns null

                val shortUrl = requireNotNull(service.execute(GetGameDetailUseCase.Query("alpha")).shortUrl)

                shortUrl shouldStartWith "https://1989v.com/g/"
                ShortCode.decode(shortUrl.removePrefix("https://1989v.com/g/")) shouldBe 4242L
            }
        }

        `when`("단축 주소 노출이 꺼져 있으면") {
            then("shortUrl 을 싣지 않는다 — 해석 경로를 배포·실측하기 전에 주소가 퍼지지 않게") {
                val gameRepository = mockk<GameRepositoryPort>()
                val statsRepository = mockk<GameStatsRepositoryPort>()
                val service = GameQueryService(gameRepository, statsRepository, mockk(), mockk(relaxed = true), shortLinks, mockk(relaxed = true), mockk(relaxed = true), mockk(relaxed = true))
                every { gameRepository.findBySlug("alpha") } returns gameWith(1L, "alpha", GameStatus.PUBLISHED)
                every { statsRepository.findByGameId(1L) } returns null

                service.execute(GetGameDetailUseCase.Query("alpha")).shortUrl.shouldBeNull()
            }
        }

        `when`("DRAFT 게임이면") {
            then("존재를 숨기고 GameNotFoundException 이어야 한다") {
                val gameRepository = mockk<GameRepositoryPort>()
                val service = GameQueryService(gameRepository, mockk(), mockk(), mockk(relaxed = true), shortLinks, mockk(relaxed = true), mockk(relaxed = true), mockk(relaxed = true))
                every { gameRepository.findBySlug("hidden") } returns gameWith(2L, "hidden", GameStatus.DRAFT)

                shouldThrow<GameNotFoundException> { service.execute(GetGameDetailUseCase.Query("hidden")) }
            }
        }

        `when`("SUSPENDED 게임이면") {
            then("마찬가지로 GameNotFoundException 이어야 한다") {
                val gameRepository = mockk<GameRepositoryPort>()
                val service = GameQueryService(gameRepository, mockk(), mockk(), mockk(relaxed = true), shortLinks, mockk(relaxed = true), mockk(relaxed = true), mockk(relaxed = true))
                every { gameRepository.findBySlug("stopped") } returns gameWith(3L, "stopped", GameStatus.SUSPENDED)

                shouldThrow<GameNotFoundException> { service.execute(GetGameDetailUseCase.Query("stopped")) }
            }
        }
    }

    given("홈 큐레이션 조회 시") {
        `when`("MANUAL 컬렉션이면") {
            then("지정한 순서대로 게임이 채워져야 한다") {
                val gameRepository = mockk<GameRepositoryPort>()
                val statsRepository = mockk<GameStatsRepositoryPort>()
                val collectionRepository = mockk<GameCollectionRepositoryPort>()
                val service = GameQueryService(gameRepository, statsRepository, collectionRepository, mockk(relaxed = true), shortLinks, mockk(relaxed = true), mockk(relaxed = true), mockk(relaxed = true))

                every { collectionRepository.findActive() } returns listOf(
                    GameCollection.restore(
                        id = 1L,
                        slug = "editors-pick",
                        title = "Editor's Pick",
                        type = CollectionType.MANUAL,
                        tagSlug = null,
                        displayOrder = 1,
                        active = true,
                        gameIds = listOf(2L, 1L),
                    )
                )
                every { gameRepository.findByIds(listOf(2L, 1L)) } returns listOf(
                    gameWith(1L, "alpha", GameStatus.PUBLISHED),
                    gameWith(2L, "beta", GameStatus.PUBLISHED),
                )
                every { statsRepository.findByGameIds(listOf(2L, 1L)) } returns emptyList()

                val collections = service.execute()

                collections.size shouldBe 1
                collections[0].games.map { it.slug } shouldBe listOf("beta", "alpha")
                collections[0].games[0].ratingAvg shouldBe 0.0
            }
        }

        `when`("MANUAL 컬렉션에 공개 불가 상태 게임이 섞여 있으면") {
            then("공개 목록에서 빠진다 — findByIds 는 상태를 거르지 않는다") {
                val gameRepository = mockk<GameRepositoryPort>()
                val statsRepository = mockk<GameStatsRepositoryPort>()
                val collectionRepository = mockk<GameCollectionRepositoryPort>()
                val service = GameQueryService(gameRepository, statsRepository, collectionRepository, mockk(relaxed = true), shortLinks, mockk(relaxed = true), mockk(relaxed = true), mockk(relaxed = true))

                every { collectionRepository.findActive() } returns listOf(
                    GameCollection.restore(
                        id = 1L, slug = "editors-pick", title = "Editor's Pick",
                        type = CollectionType.MANUAL, tagSlug = null, displayOrder = 1,
                        active = true, gameIds = listOf(1L, 2L),
                    )
                )
                every { gameRepository.findByIds(listOf(1L, 2L)) } returns listOf(
                    gameWith(1L, "alpha", GameStatus.PUBLISHED),
                    gameWith(2L, "hidden", GameStatus.DRAFT),
                )
                every { statsRepository.findByGameIds(listOf(1L)) } returns emptyList()

                service.execute()[0].games.map { it.slug } shouldBe listOf("alpha")
            }
        }

        `when`("자동 산출 컬렉션(TRENDING)에 gameIds 가 있으면") {
            then("그 게임들이 맨 앞에 고정되고 나머지는 산출 순서대로 이어진다") {
                val gameRepository = mockk<GameRepositoryPort>()
                val statsRepository = mockk<GameStatsRepositoryPort>()
                val collectionRepository = mockk<GameCollectionRepositoryPort>()
                val service = GameQueryService(gameRepository, statsRepository, collectionRepository, mockk(relaxed = true), shortLinks, mockk(relaxed = true), mockk(relaxed = true), mockk(relaxed = true))

                every { collectionRepository.findActive() } returns listOf(
                    GameCollection.restore(
                        id = 2L, slug = "trending", title = "지금 인기",
                        type = CollectionType.TRENDING, tagSlug = null, displayOrder = 2,
                        active = true, gameIds = listOf(3L),
                    )
                )
                every { gameRepository.findByIds(listOf(3L)) } returns
                    listOf(gameWith(3L, "pinned", GameStatus.PUBLISHED))
                every { gameRepository.search(null, null, GameSort.TRENDING, any()) } returns
                    PageImpl(
                        listOf(
                            gameWith(1L, "top", GameStatus.PUBLISHED),
                            // 고정된 게임이 산출 목록에도 있으면 중복되지 않아야 한다
                            gameWith(3L, "pinned", GameStatus.PUBLISHED),
                        )
                    )
                every { statsRepository.findByGameIds(any()) } returns emptyList()

                service.execute()[0].games.map { it.slug } shouldBe listOf("pinned", "top")
            }
        }
    }

    given("큐레이션 행 간 중복 제거 시") {
        fun collectionOf(
            id: Long,
            slug: String,
            type: CollectionType,
            displayOrder: Int,
            tagSlug: String? = null,
            gameIds: List<Long> = emptyList(),
        ) = GameCollection.restore(
            id = id, slug = slug, title = slug, type = type,
            tagSlug = tagSlug, displayOrder = displayOrder, active = true, gameIds = gameIds,
        )

        `when`("같은 게임이 신작·인기 산출에 모두 오르면") {
            then("TRENDING 은 중복 제거 없이 인기 순서 그대로 싣는다 — 노출 순서는 display_order 그대로") {
                val gameRepository = mockk<GameRepositoryPort>()
                val statsRepository = mockk<GameStatsRepositoryPort>()
                val collectionRepository = mockk<GameCollectionRepositoryPort>()
                val service = GameQueryService(gameRepository, statsRepository, collectionRepository, mockk(relaxed = true), shortLinks, mockk(relaxed = true), mockk(relaxed = true), mockk(relaxed = true))

                every { collectionRepository.findActive() } returns listOf(
                    collectionOf(1L, "trending", CollectionType.TRENDING, displayOrder = 1),
                    collectionOf(2L, "new-games", CollectionType.NEW, displayOrder = 2),
                )
                val fresh = gameWith(1L, "fresh", GameStatus.PUBLISHED)
                val backfill = gameWith(2L, "backfill", GameStatus.PUBLISHED)
                every { gameRepository.search(null, null, GameSort.NEW, any()) } returns PageImpl(listOf(fresh))
                every { gameRepository.search(null, null, GameSort.TRENDING, any()) } returns
                    PageImpl(listOf(fresh, backfill))
                every { statsRepository.findByGameIds(any()) } returns emptyList()

                val collections = service.execute()

                collections.map { it.slug } shouldBe listOf("trending", "new-games")
                collections[0].games.map { it.slug } shouldBe listOf("fresh", "backfill")
                collections[1].games.map { it.slug } shouldBe listOf("fresh")
            }
        }

        `when`("운영자가 놓은 게임이 다른 행과 겹치면") {
            then("MANUAL 행과 자동 행의 상단 고정은 걷어내지 않는다") {
                val gameRepository = mockk<GameRepositoryPort>()
                val statsRepository = mockk<GameStatsRepositoryPort>()
                val collectionRepository = mockk<GameCollectionRepositoryPort>()
                val service = GameQueryService(gameRepository, statsRepository, collectionRepository, mockk(relaxed = true), shortLinks, mockk(relaxed = true), mockk(relaxed = true), mockk(relaxed = true))

                val alpha = gameWith(1L, "alpha", GameStatus.PUBLISHED)
                every { collectionRepository.findActive() } returns listOf(
                    collectionOf(1L, "editors-pick", CollectionType.MANUAL, displayOrder = 1, gameIds = listOf(1L)),
                    collectionOf(2L, "new-games", CollectionType.NEW, displayOrder = 2),
                    collectionOf(3L, "trending", CollectionType.TRENDING, displayOrder = 3, gameIds = listOf(1L)),
                )
                every { gameRepository.findByIds(listOf(1L)) } returns listOf(alpha)
                // alpha 는 MANUAL 이 이미 가져갔지만 신작 산출에도 올라 있다
                every { gameRepository.search(null, null, GameSort.NEW, any()) } returns
                    PageImpl(listOf(alpha, gameWith(2L, "nova", GameStatus.PUBLISHED)))
                every { gameRepository.search(null, null, GameSort.TRENDING, any()) } returns
                    PageImpl(listOf(gameWith(3L, "hit", GameStatus.PUBLISHED)))
                every { statsRepository.findByGameIds(any()) } returns emptyList()

                val collections = service.execute()

                collections[0].games.map { it.slug } shouldBe listOf("alpha")
                collections[1].games.map { it.slug } shouldBe listOf("nova")
                // 상단 고정은 다른 행에 이미 실렸어도 남는다 — 운영자 배치가 중복 제거보다 세다
                collections[2].games.map { it.slug } shouldBe listOf("alpha", "hit")
            }
        }

        `when`("산출 목록이 정원을 넘으면") {
            then("여유분 20개를 받아 걷어낸 뒤 10개로 자른다") {
                val gameRepository = mockk<GameRepositoryPort>()
                val statsRepository = mockk<GameStatsRepositoryPort>()
                val collectionRepository = mockk<GameCollectionRepositoryPort>()
                val service = GameQueryService(gameRepository, statsRepository, collectionRepository, mockk(relaxed = true), shortLinks, mockk(relaxed = true), mockk(relaxed = true), mockk(relaxed = true))

                every { collectionRepository.findActive() } returns listOf(
                    collectionOf(1L, "trending", CollectionType.TRENDING, displayOrder = 1),
                )
                // 페이지 크기까지 정확히 매칭 — 여유분을 안 받으면 이 스텁에 안 걸려 실패한다
                every { gameRepository.search(null, null, GameSort.TRENDING, PageRequest.of(0, 20)) } returns
                    PageImpl((1L..12L).map { gameWith(it, "game-$it", GameStatus.PUBLISHED) })
                every { statsRepository.findByGameIds(any()) } returns emptyList()

                service.execute()[0].games.size shouldBe 10
            }
        }

        `when`("행을 채울 게임이 하나도 없으면") {
            then("빈 행은 응답에서 뺀다") {
                val gameRepository = mockk<GameRepositoryPort>()
                val statsRepository = mockk<GameStatsRepositoryPort>()
                val collectionRepository = mockk<GameCollectionRepositoryPort>()
                val service = GameQueryService(gameRepository, statsRepository, collectionRepository, mockk(relaxed = true), shortLinks, mockk(relaxed = true), mockk(relaxed = true), mockk(relaxed = true))

                every { collectionRepository.findActive() } returns listOf(
                    collectionOf(1L, "retro", CollectionType.TAG_BASED, displayOrder = 1, tagSlug = "retro"),
                    collectionOf(2L, "new-games", CollectionType.NEW, displayOrder = 2),
                )
                every { gameRepository.search("retro", null, GameSort.TRENDING, any()) } returns
                    PageImpl(emptyList())
                every { gameRepository.search(null, null, GameSort.NEW, any()) } returns
                    PageImpl(listOf(gameWith(1L, "fresh", GameStatus.PUBLISHED)))
                every { statsRepository.findByGameIds(any()) } returns emptyList()

                service.execute().map { it.slug } shouldBe listOf("new-games")
            }
        }
    }

    given("public platform releases") {
        then("batches a listing and exposes only public launched releases for each game") {
            val games = mockk<GameRepositoryPort>()
            val releases = mockk<GamePlatformReleasePort>()
            val stats = mockk<GameStatsRepositoryPort>(relaxed = true)
            val list = listOf(gameWith(1, "alpha", GameStatus.PUBLISHED), gameWith(2, "beta", GameStatus.BETA))
            every { games.search(null, null, GameSort.TRENDING, any()) } returns PageImpl(list)
            every { releases.findByGameIds(listOf(1, 2)) } returns listOf(
                GamePlatformRelease(1, GamePlatform.ROBLOX, "123",
                    PlatformReleaseStatus.BETA, PlatformAudience.PUBLIC),
                GamePlatformRelease(2, GamePlatform.ROBLOX, "456",
                    PlatformReleaseStatus.RELEASED, PlatformAudience.INVITE_ONLY),
            )
            val service = GameQueryService(games, stats, mockk(), mockk(relaxed = true), shortLinks, releases, mockk(relaxed = true), mockk(relaxed = true))
            val result = service.execute(ListGamesUseCase.Query(null, null, GameSort.TRENDING, 0, 24))
            result.content[0].availablePlatforms shouldBe listOf(GamePlatform.ROBLOX)
            result.content[1].availablePlatforms shouldBe emptyList()
            io.mockk.verify(exactly = 1) { releases.findByGameIds(any()) }
        }
        then("returns canonical detail links while keeping the web entry URL") {
            val games = mockk<GameRepositoryPort>()
            val releases = mockk<GamePlatformReleasePort>()
            every { games.findBySlug("alpha") } returns gameWith(1, "alpha", GameStatus.PUBLISHED)
            every { releases.findByGameIds(listOf(1)) } returns listOf(
                GamePlatformRelease(1, GamePlatform.ROBLOX, "123",
                    PlatformReleaseStatus.RELEASED, PlatformAudience.PUBLIC))
            val service = GameQueryService(games, mockk(relaxed = true), mockk(), mockk(relaxed = true), shortLinks, releases, mockk(relaxed = true), mockk(relaxed = true))
            val detail = service.execute(GetGameDetailUseCase.Query("alpha"))
            detail.platformLinks.single().url shouldBe "https://www.roblox.com/games/123"
            detail.entryUrl shouldBe "/game-assets/alpha/"
        }
    }

    given("인기순 목록을 조회할 때") {
        `when`("최근 세 달의 플레이와 찜 수, 평점이 주어지면") {
            then("점수 순으로 줄 세우고, 점수가 같으면 새로 나온 순으로 두며, 쪽을 잘라 준다") {
                val gameRepository = mockk<GameRepositoryPort>()
                val statsRepository = mockk<GameStatsRepositoryPort>()
                val recentPlays = mockk<RecentPlayPort>()
                val favoriteCounts = mockk<FavoriteCountPort>()
                val service = GameQueryService(gameRepository, statsRepository, mockk(), mockk(relaxed = true), shortLinks, mockk(relaxed = true), recentPlays, favoriteCounts)

                // 저장소는 새로 나온 순으로 준다
                val newestFirst = listOf(
                    gameWith(1L, "quiet", GameStatus.PUBLISHED),
                    gameWith(2L, "busy", GameStatus.PUBLISHED),
                    gameWith(3L, "loved", GameStatus.PUBLISHED),
                    gameWith(4L, "older", GameStatus.PUBLISHED),
                )
                every { gameRepository.search(null, Genre.CASUAL, GameSort.NEW, any()) } returns PageImpl(newestFirst)
                every { statsRepository.findByGameIds(any()) } returns listOf(
                    GameStats.restore(gameId = 3L, playCount = 0, ratingSum = 100, ratingCount = 10, weeklyPlayCount = 0),
                )
                val since = slot<Instant>()
                every { recentPlays.countSince(capture(since)) } returns mapOf(
                    2L to RecentPlayCount(plays = 30, engaged = 10), // (30 + 2×10) × 1.7 = 85
                    3L to RecentPlayCount(plays = 30, engaged = 5),  // (30 + 2×5) × 1.9 = 76
                )
                // 찜은 슬러그로 온다 — 한 판도 안 열린 게임도 찜이 많으면 앞선다: 3×20 × 1.7 = 102
                every { favoriteCounts.counts() } returns mapOf("older" to 20L)

                val before = Instant.now()
                val first = service.execute(ListGamesUseCase.Query(null, Genre.CASUAL, GameSort.POPULAR, 0, 2))
                val second = service.execute(ListGamesUseCase.Query(null, Genre.CASUAL, GameSort.POPULAR, 1, 2))

                first.content.map { it.slug } shouldBe listOf("older", "busy")
                second.content.map { it.slug } shouldBe listOf("loved", "quiet")
                first.totalElements shouldBe 4
                first.totalPages shouldBe 2
                // 세는 기간은 부른 시점에서 90일 전부터다
                val window = Duration.ofDays(GamePopularity.WINDOW_DAYS)
                val after = Instant.now()
                (since.captured >= before.minus(window) && since.captured <= after.minus(window)) shouldBe true
            }
        }

        `when`("정렬 값이 popular 이면") {
            then("인기순으로 읽는다 — 모르는 값은 이번 주 인기다") {
                GameSort.parse("popular") shouldBe GameSort.POPULAR
                GameSort.parse("POPULAR") shouldBe GameSort.POPULAR
                GameSort.parse("unknown") shouldBe GameSort.TRENDING
            }
        }
    }

    given("platform release batch lookup across collections and similar games") {
        then("queries all distinct collection IDs once instead of one query per card or collection") {
            val games = mockk<GameRepositoryPort>()
            val collections = mockk<GameCollectionRepositoryPort>()
            val releases = mockk<GamePlatformReleasePort>(relaxed = true)
            every { collections.findActive() } returns listOf(
                GameCollection.create("first", "First", CollectionType.MANUAL, gameIds = listOf(1)),
                GameCollection.create("second", "Second", CollectionType.MANUAL, gameIds = listOf(2)),
            )
            every { games.findByIds(listOf(1)) } returns listOf(gameWith(1, "alpha", GameStatus.PUBLISHED))
            every { games.findByIds(listOf(2)) } returns listOf(gameWith(2, "beta", GameStatus.PUBLISHED))
            val service = GameQueryService(games, mockk(relaxed = true), collections, mockk(relaxed = true), shortLinks, releases, mockk(relaxed = true), mockk(relaxed = true))
            service.execute().size shouldBe 2
            io.mockk.verify(exactly = 1) { releases.findByGameIds(listOf(1, 2)) }
            io.mockk.verify(exactly = 1) { releases.findByGameIds(any()) }
        }
        then("batches similar-game IDs once and keeps platform-free games empty") {
            val games = mockk<GameRepositoryPort>()
            val releases = mockk<GamePlatformReleasePort>(relaxed = true)
            every { games.findBySlug("alpha") } returns gameWith(1, "alpha", GameStatus.PUBLISHED)
            every { games.findSimilar(1, any()) } returns listOf(gameWith(2, "beta", GameStatus.PUBLISHED), gameWith(3, "gamma", GameStatus.BETA))
            val service = GameQueryService(games, mockk(relaxed = true), mockk(), mockk(relaxed = true), shortLinks, releases, mockk(relaxed = true), mockk(relaxed = true))
            val similar = service.execute(com.kgd.game.application.catalog.usecase.GetSimilarGamesUseCase.Query("alpha"))
            similar.all { it.availablePlatforms.isEmpty() } shouldBe true
            io.mockk.verify(exactly = 1) { releases.findByGameIds(listOf(2, 3)) }
            io.mockk.verify(exactly = 1) { releases.findByGameIds(any()) }
        }
    }
})
