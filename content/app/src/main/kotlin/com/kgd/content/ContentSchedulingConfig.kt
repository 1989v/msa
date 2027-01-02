package com.kgd.content

import org.springframework.context.annotation.Configuration
import org.springframework.context.annotation.Profile
import org.springframework.scheduling.annotation.EnableScheduling

/** game 주간 트렌딩 리셋 등 경량 스케줄. 수집 파드에서는 켜지 않는다 — 사용자 서버와 두 번 돌게 된다. */
@Configuration
@Profile("!ingest")
@EnableScheduling
class ContentSchedulingConfig
