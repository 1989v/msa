// ADR-0081 — ranking:feature: 랭킹 리더보드 라이브러리(비-bootable). code-dictionary:app 이 흡수.
//
// deal:feature 와 같은 형태로 **전용 datasource 를 만들지 않는다** — 스키마·마이그레이션은
// 호스트(code-dictionary)가 소유하고 이 모듈은 코드만 소유한다. 두 번째 HikariCP 풀은
// 실제로 강제하지도 않을 경계를 위해 free-tier 메모리를 쓰는 일이다.
plugins {
    alias(libs.plugins.kotlin.spring)
    alias(libs.plugins.kotlin.jpa)
    alias(libs.plugins.spring.boot)
}

dependencies {
    implementation(project(":ranking:domain"))
    implementation("com.querydsl:querydsl-jpa:5.1.0:jakarta")
    implementation(project(":common"))
    // Kotlin 데이터 클래스 역직렬화 (ADR-0067). 없으면 Kotlin 기본값이 무시되고
    // 요청에 빠진 non-null 필드에서 역직렬화가 실패한다.
    implementation("tools.jackson.module:jackson-module-kotlin")
    implementation(libs.spring.boot.starter.web)
    implementation(libs.spring.boot.starter.data.jpa)
    implementation(libs.spring.boot.starter.data.redis)
    implementation(libs.spring.boot.starter.validation)
    // 카페 매장 주변 찾기 색인. 클라이언트 빈은 호스트(content)가 만든다.
    implementation(libs.opensearch.java)
    implementation(libs.kotlin.logging)
    // ADR-0093 ②b — 전용 스키마(ranking_db). ScopedFlywayMigrator 가 돌린다.
    implementation("org.flywaydb:flyway-core")
    runtimeOnly("org.flywaydb:flyway-mysql")
    runtimeOnly(libs.mysql.connector)
    runtimeOnly(libs.mysql.connector)
    testImplementation(libs.spring.boot.starter.test)
    testImplementation(libs.h2)
    testImplementation(libs.kotest.extensions.spring)
    // 스키마 검증 — Flyway 적용 + ddl-auto=validate 로 엔티티/마이그레이션 일치를 확인한다.
    // 운영은 ddl-auto=none 이라 불일치가 거기서는 절대 안 드러난다.
    testImplementation(libs.testcontainers.junit)
    testImplementation(libs.testcontainers.mysql)
}

// 라이브러리 — 실행 가능 JAR 아님.
tasks.named<org.springframework.boot.gradle.tasks.bundling.BootJar>("bootJar") { enabled = false }
tasks.named<Jar>("jar") { enabled = true }
