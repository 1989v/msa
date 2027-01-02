package com.kgd.content

import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.extensions.spring.SpringExtension
import io.kotest.matchers.shouldBe
import org.springframework.beans.factory.annotation.Autowired
import org.springframework.boot.test.context.SpringBootTest
import org.springframework.context.ApplicationContext
import org.springframework.core.env.Environment
import org.springframework.scheduling.config.ScheduledTaskHolder
import org.springframework.test.context.ActiveProfiles
import org.springframework.test.context.DynamicPropertyRegistry
import org.springframework.test.context.DynamicPropertySource

/**
 * ADR-0124 — 수집 파드 안에서 저장만 맡는 실행.
 *
 * 사용자 서버와 같은 이미지라, 정기 작업이 켜진 채로 뜨면 두 곳에서 두 번 돈다.
 * 자동 구성이 스케줄러를 켜는 경로가 따로 있어 설정 한 곳만 봐서는 알 수 없고, 실제로 등록된 작업을 센다.
 */
@SpringBootTest(
    classes = [ContentApplication::class],
    webEnvironment = SpringBootTest.WebEnvironment.NONE,
    properties = [
        "management.health.redis.enabled=false",
        "game.security.hmac-secret=test-key-for-context-load-only-32b",
    ],
)
@ActiveProfiles("ingest")
@org.junit.jupiter.api.condition.EnabledIf(
    value = "com.kgd.content.ContentContextLoadSpecKt#contentDockerAvailable",
    disabledReason = "Docker 미연결 — Testcontainers MySQL 사용 불가",
)
class ContentIngestProfileSpec(
    @Autowired private val ctx: ApplicationContext,
    @Autowired private val environment: Environment,
) : BehaviorSpec({
    Given("ingest 프로파일로 뜬 content") {
        Then("수집 데이터를 저장하는 주소를 파드 안쪽에만 연다") {
            ctx.getBeanNamesForType(com.kgd.ranking.presentation.controller.CafeStoreInternalController::class.java).size shouldBe 1
            environment.getProperty("server.address") shouldBe "127.0.0.1"
        }
        Then("정기 작업을 하나도 돌리지 않는다") {
            ctx.getBeansOfType(ScheduledTaskHolder::class.java).values.flatMap { it.scheduledTasks } shouldBe emptyList()
        }
    }
}) {
    override fun extensions() = listOf(SpringExtension)

    companion object {
        @JvmStatic
        @DynamicPropertySource
        fun props(registry: DynamicPropertyRegistry) = ContentContextLoadSpec.props(registry)
    }
}
