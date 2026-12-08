package com.kgd.game.infrastructure.favorite

import com.kgd.game.application.catalog.port.FavoriteCountPort
import io.github.oshai.kotlinlogging.KotlinLogging
import org.springframework.beans.factory.annotation.Value
import org.springframework.core.ParameterizedTypeReference
import org.springframework.http.client.SimpleClientHttpRequestFactory
import org.springframework.scheduling.annotation.Scheduled
import org.springframework.stereotype.Component
import org.springframework.web.client.RestClient
import java.time.Duration

private val log = KotlinLogging.logger {}

/** 게임별 찜 수를 한 번 받아 온다 — 키는 게임 슬러그 */
fun interface FavoriteCountSource {
    fun fetch(): Map<String, Long>
}

/**
 * wishlist(account 파드)의 내부 집계 — 찜이 한 건이라도 있는 게임만 온다.
 * 게이트웨이를 거치지 않고 클러스터 안 주소로 부른다(`/internal` 은 게이트웨이가 라우팅하지 않는다).
 */
@Component
class WishlistFavoriteCountSource(
    @Value("\${game.wishlist.url:http://localhost:8093}") baseUrl: String,
) : FavoriteCountSource {
    private val client: RestClient = RestClient.builder()
        .baseUrl(baseUrl)
        .requestFactory(
            SimpleClientHttpRequestFactory().apply {
                setConnectTimeout(Duration.ofSeconds(2))
                setReadTimeout(Duration.ofSeconds(5))
            },
        )
        .build()

    override fun fetch(): Map<String, Long> {
        val body = client.get()
            .uri("/internal/wishlist/target-counts?type=GAME&min=1")
            .retrieve()
            .body(object : ParameterizedTypeReference<Map<String, Any?>>() {})
        val items = body?.get("data") as? List<*> ?: throw IllegalStateException("찜 집계 응답에 data 목록이 없다")
        return items.filterIsInstance<Map<*, *>>().associate { (it["targetKey"] as String) to (it["count"] as Number).toLong() }
    }
}

/**
 * 인기 점수가 읽는 찜 수 — 주기적으로 받아 메모리에 둔다.
 *
 * 목록 요청은 받아 둔 값만 읽고 위시리스트를 부르지 않는다. 그쪽이 느리거나 죽어도 목록은 그대로 나가고,
 * 받지 못한 동안에는 앞서 받은 값을 쓴다. 한 번도 받지 못했으면 찜 없이 점수를 매긴다.
 */
@Component
class FavoriteCountAdapter(
    private val source: FavoriteCountSource,
) : FavoriteCountPort {
    @Volatile
    private var snapshot: Map<String, Long> = emptyMap()

    override fun counts(): Map<String, Long> = snapshot

    @Scheduled(initialDelayString = "\${game.wishlist.initial-delay:PT30S}", fixedDelayString = "\${game.wishlist.refresh:PT10M}")
    fun refresh() {
        try {
            snapshot = source.fetch()
        } catch (e: Exception) {
            log.warn(e) { "찜 집계를 받지 못했다 — 앞서 받은 ${snapshot.size}건을 그대로 쓴다" }
        }
    }
}
