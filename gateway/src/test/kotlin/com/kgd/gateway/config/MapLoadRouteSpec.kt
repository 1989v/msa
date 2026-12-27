package com.kgd.gateway.config

import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.extensions.spring.SpringExtension
import io.kotest.matchers.shouldBe
import org.springframework.beans.factory.annotation.Autowired
import org.springframework.boot.test.context.SpringBootTest
import org.springframework.cloud.gateway.filter.GatewayFilterChain
import org.springframework.cloud.gateway.route.Route
import org.springframework.cloud.gateway.route.RouteLocator
import org.springframework.cloud.gateway.support.ServerWebExchangeUtils.GATEWAY_ROUTE_ATTR
import org.springframework.core.annotation.AnnotationAwareOrderComparator
import org.springframework.mock.http.server.reactive.MockServerHttpRequest
import org.springframework.mock.web.server.MockServerWebExchange
import reactor.core.publisher.Mono
import java.time.Duration

/**
 * 지도 띄우기 허가(`POST /api/v1/place/maps/loads`)는 로그인 없이 부르는 쓰기다. 판정 근거는 게이트웨이의 실제 라우트 표 —
 * 요청이 처음 맞는 라우트와, 그 라우트의 필터를 돌린 뒤 응답에 남는 리미터 헤더.
 */
@SpringBootTest(
    webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
    properties = ["spring.data.redis.host=localhost", "spring.data.redis.port=16379"],
)
class MapLoadRouteSpec(
    @Autowired private val routeLocator: RouteLocator,
) : BehaviorSpec({

    val routes: List<Route> = routeLocator.routes.collectList().block().orEmpty()

    fun exchange(path: String) = MockServerWebExchange.from(
        MockServerHttpRequest.post("https://place.1989v.com$path").header("X-User-Id", "spoofed").build(),
    )

    fun firstMatch(path: String): Route? {
        val ex = exchange(path)
        return routes.firstOrNull { Mono.from(it.predicate.apply(ex)).block() == true }
    }

    Given("비로그인 방문자가 지도를 띄우려 할 때") {
        val route = firstMatch("/api/v1/place/maps/loads")!!
        val ex = exchange("/api/v1/place/maps/loads").also { it.attributes[GATEWAY_ROUTE_ATTR] = route }
        var forwardedUserId: String? = "필터를 끝까지 통과하지 못함"
        val filters = route.filters.sortedWith(AnnotationAwareOrderComparator.INSTANCE)
        fun chainAt(i: Int): GatewayFilterChain = GatewayFilterChain { e ->
            if (i == filters.size) Mono.fromRunnable { forwardedUserId = e.request.headers.getFirst("X-User-Id") }
            else filters[i].filter(e, chainAt(i + 1))
        }
        chainAt(0).filter(ex).block(Duration.ofSeconds(20))

        Then("전용 라우트가 받아 초당 1회로 제한하고, 위조한 신원 헤더는 지워서 content 로 넘긴다") {
            route.id shouldBe "place-map-load"
            route.uri.host shouldBe "content"
            ex.response.headers.getFirst("X-RateLimit-Replenish-Rate") shouldBe "1"
            forwardedUserId shouldBe null
        }
        Then("다른 관광 쓰기는 그대로 어드민 라우트가 받는다") {
            firstMatch("/api/places/attractions/bulk")?.id shouldBe "place-service-write"
        }
    }
}) {
    override fun extensions() = listOf(SpringExtension)
}
