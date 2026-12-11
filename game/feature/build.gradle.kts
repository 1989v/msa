// ADR-0059 — game:feature: 게임 플랫폼 라이브러리(비-bootable). code-dictionary:app 이 흡수.
// 전용 datasource(game_db)/EMF/TM/Flyway 는 GameDataSourceConfig 가 소유.
plugins {
    alias(libs.plugins.kotlin.spring)
    alias(libs.plugins.kotlin.jpa)
    alias(libs.plugins.kotlin.kapt)
    alias(libs.plugins.spring.boot)
}

dependencies {
    implementation(project(":game:domain"))
    implementation(project(":game:sim")) // #23 흡수: GameModule/SnakeGame — Tier B 검증
    implementation(project(":common"))
    implementation(libs.spring.boot.starter.web)
    implementation(libs.spring.boot.starter.data.jpa)
    implementation(libs.spring.boot.starter.validation)
    implementation(libs.spring.boot.starter.data.redis) // #23 흡수: 리더보드 ZSET/세션
    implementation(libs.spring.boot.starter.websocket) // 온라인 대전 릴레이 (/ws/games/{slug})
    implementation(libs.querydsl.jpa) { artifact { classifier = "jakarta" } }
    kapt(libs.querydsl.apt) { artifact { classifier = "jakarta" } }
    implementation(libs.spring.kafka)
    implementation(libs.kotlin.logging)
    // 파티 관측 (ADR-0092 SR-9). 호스트에 어댑터를 두면 교차 서비스 import 라
    // 레이어 게이트가 막는다 — 어댑터가 여기 있어야 해서 계측 의존도 여기 붙는다.
    implementation("io.micrometer:micrometer-core")
    implementation("org.flywaydb:flyway-core")
    runtimeOnly("org.flywaydb:flyway-mysql")
    runtimeOnly(libs.mysql.connector)
    implementation("tools.jackson.module:jackson-module-kotlin")

    testImplementation(libs.spring.boot.starter.test)
    testImplementation(libs.kotest.extensions.spring)
    testImplementation(libs.mockk)
    // ADR-0059: 실제 MySQL 로 Flyway 마이그레이션 + 엔티티 매핑(validate) + Querydsl SQL 검증
    testImplementation(libs.testcontainers.junit)
    testImplementation(libs.testcontainers.mysql)
}

tasks.named<org.springframework.boot.gradle.tasks.bundling.BootJar>("bootJar") { enabled = false }
tasks.named<Jar>("jar") { enabled = true }

// QueryDSL Q class generation path
kotlin.sourceSets.main { kotlin.srcDir("build/generated/source/kapt/main") }

// Opted-in static publication metadata is a packaging input, including local bootJar builds.
val publicGameResources = layout.buildDirectory.dir("generated/public-game-resources")
val generatePublicGameCatalog by tasks.registering(Exec::class) {
    val portal = rootProject.layout.projectDirectory.dir("portal-fe")
    inputs.files(rootProject.fileTree("portal-fe/public/games") { include("*/metadata.json", "*/index.html") })
    inputs.files(portal.file("scripts/game-publication.mjs"), portal.file("scripts/game-publication-legacy.json"), portal.file("scripts/game-publication-legacy-slugs.json"))
    outputs.dir(publicGameResources)
    workingDir(rootProject.projectDir)
    commandLine("node", portal.file("scripts/game-publication.mjs").asFile.absolutePath, "--metadata-only",
        "--sql-output", publicGameResources.get().file("gamedb/migration/R__public_game_manifests.sql").asFile.absolutePath)
}
sourceSets.main { resources.srcDir(publicGameResources) }
tasks.named("processResources") { dependsOn(generatePublicGameCatalog) }
