package com.kgd.game.infrastructure.favorite

import com.sun.net.httpserver.HttpServer
import io.kotest.assertions.throwables.shouldThrow
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import java.net.InetSocketAddress

class FavoriteCountsTest : BehaviorSpec({

    given("찜 수를 받아 두는 어댑터") {
        `when`("한 번도 받지 못했으면") {
            then("빈 지도를 준다 — 인기 점수는 찜 없이 매겨진다") {
                val adapter = FavoriteCountAdapter { throw IllegalStateException("down") }
                adapter.refresh()
                adapter.counts() shouldBe emptyMap()
            }
        }

        `when`("받은 뒤에 위시리스트가 응답하지 않으면") {
            then("앞서 받은 값을 그대로 준다") {
                var up = true
                val adapter = FavoriteCountAdapter { if (up) mapOf("arena" to 3L) else throw IllegalStateException("down") }
                adapter.refresh()
                adapter.counts() shouldBe mapOf("arena" to 3L)
                up = false
                adapter.refresh()
                adapter.counts() shouldBe mapOf("arena" to 3L)
            }
        }

        `when`("새로 받으면") {
            then("받은 값으로 통째로 바꾼다 — 찜이 0 이 된 게임은 지도에서 빠진다") {
                var next = mapOf("arena" to 3L, "snake" to 1L)
                val adapter = FavoriteCountAdapter { next }
                adapter.refresh()
                next = mapOf("arena" to 4L)
                adapter.refresh()
                adapter.counts() shouldBe mapOf("arena" to 4L)
            }
        }
    }

    given("위시리스트 내부 집계를 부르는 클라이언트") {
        // 실제 HTTP 로 응답을 읽는다 — 주소 · 질의 · 본문 읽기가 한 번에 맞아야 한다
        val requested = mutableListOf<String>()
        var body = """{"success":true,"data":[{"targetKey":"arena","count":3},{"targetKey":"marble-race","count":12}],"error":null}"""
        val server = HttpServer.create(InetSocketAddress("127.0.0.1", 0), 0).apply {
            createContext("/internal/wishlist/target-counts") { exchange ->
                requested += exchange.requestURI.toString()
                val bytes = body.toByteArray()
                exchange.responseHeaders.add("Content-Type", "application/json")
                exchange.sendResponseHeaders(200, bytes.size.toLong())
                exchange.responseBody.use { it.write(bytes) }
            }
            start()
        }
        afterSpec { server.stop(0) }
        val source = WishlistFavoriteCountSource("http://127.0.0.1:${server.address.port}")

        `when`("집계가 오면") {
            then("게임 종류로 한 건 이상인 대상을 묻고, 슬러그별 수로 읽는다") {
                source.fetch() shouldBe mapOf("arena" to 3L, "marble-race" to 12L)
                requested.last() shouldBe "/internal/wishlist/target-counts?type=GAME&min=1"
            }
        }

        `when`("응답에 목록이 없으면") {
            then("빈 값으로 넘기지 않고 실패한다 — 어댑터가 앞서 받은 값을 지키게") {
                body = """{"success":false,"data":null,"error":{"code":"X","message":"boom"}}"""
                shouldThrow<IllegalStateException> { source.fetch() }
            }
        }
    }
})
