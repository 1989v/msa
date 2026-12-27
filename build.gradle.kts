plugins {
    alias(libs.plugins.kotlin.jvm) apply false
    alias(libs.plugins.kotlin.spring) apply false
    alias(libs.plugins.kotlin.jpa) apply false
    alias(libs.plugins.kotlin.kapt) apply false
    // #23 흡수: KMP sim-core — 루트에서 버전 1회 해소(apply false)해야 서브프로젝트가
    // "plugin already on classpath with unknown version" 없이 적용 가능.
    alias(libs.plugins.kotlin.multiplatform) apply false
    alias(libs.plugins.spring.boot) apply false
    alias(libs.plugins.spring.dependency.management) apply false
}

subprojects {
    // ADR-0058: nested submodule(:svc:domain / :svc:app) 의 leaf 이름이 전부 domain/app 으로
    // 동일 → 단일 group 이면 com.kgd:domain 좌표 충돌로 한 app 이 두 도메인을 동시에 의존할 때
    // (commerce 모듈러 모놀리스) Gradle 이 하나로 합쳐버린다. group 을 부모 경로로 고유화한다.
    // 이미지명은 jib-convention 이 Gradle 경로에서 파생하므로 group 변경의 영향 없음.
    group = if (parent == null || parent == rootProject) "com.kgd" else "com.kgd.${parent!!.name}"
    version = "0.0.1-SNAPSHOT"

    // ADR-0058: 중첩 feature/domain 모듈은 leaf 이름이 전부 feature/domain → archivesName 미설정 시
    // jar 가 동명(feature-*-plain.jar / domain-*-plain.jar). commerce:app(4 도메인 폴드)의 bootJar 가
    // BOOT-INF/lib 에 동명을 여럿 넣어 "duplicate" 로 실패한다. 부모 경로로 jar 이름을 고유화.
    // (jib 기본 exploded 경로는 project 모듈을 클래스로 적재해 영향 없음 — 이미지 빌드는 정상.)
    if (name == "feature" || name == "domain") {
        plugins.withType<org.gradle.api.plugins.BasePlugin> {
            extensions.configure<org.gradle.api.plugins.BasePluginExtension>("base") {
                archivesName.set("${parent!!.name}-$name")
            }
        }
    }

    repositories {
        mavenCentral()
    }

    // #23 흡수: KMP 모듈은 kotlin.multiplatform 을 자체 적용하며 일괄 kotlin.jvm 과 상호배타다.
    // group/version/repositories 는 공통으로 받고, 아래 JVM/Spring 전용 설정만 건너뛴다.
    if (path in setOf(":game:sim", ":game:web")) return@subprojects

    apply(plugin = "org.jetbrains.kotlin.jvm")
    apply(plugin = "io.spring.dependency-management")

    pluginManager.withPlugin("org.jetbrains.kotlin.jvm") {
        extensions.configure<org.gradle.api.plugins.JavaPluginExtension>("java") {
            toolchain {
                languageVersion.set(JavaLanguageVersion.of(25))
            }
        }
    }

    the<io.spring.gradle.dependencymanagement.dsl.DependencyManagementExtension>().apply {
        imports {
            mavenBom("org.springframework.boot:spring-boot-dependencies:${rootProject.libs.versions.springBoot.get()}")
            mavenBom("org.springframework.cloud:spring-cloud-dependencies:${rootProject.libs.versions.springCloud.get()}")
        }
        dependencies {
            // opensearch-java 3.8 transport 는 httpclient5 5.6 / httpcore5 5.4.x 기준으로 빌드됨.
            // Boot BOM 이 httpcore5 를 5.3.6 으로 다운그레이드하면 async H2 경로에서
            // NoSuchMethodError(ClientH2UpgradeHandler) — 로컬 E2E 에서 확인 (ADR-0055/0059).
            dependency("org.apache.httpcomponents.client5:httpclient5:${rootProject.libs.versions.httpclient5.get()}")
            dependency("org.apache.httpcomponents.core5:httpcore5:5.4.2")
            dependency("org.apache.httpcomponents.core5:httpcore5-h2:5.4.2")
        }
    }

    dependencies {
        "implementation"(rootProject.libs.kotlin.reflect)
        "testImplementation"(rootProject.libs.kotest.runner.junit5)
        "testImplementation"(rootProject.libs.kotest.assertions.core)
        "testImplementation"(rootProject.libs.mockk)
    }

    tasks.withType<org.jetbrains.kotlin.gradle.tasks.KotlinCompile> {
        compilerOptions {
            freeCompilerArgs.addAll("-Xjsr305=strict", "-Xannotation-default-target=param-property")
            jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_24)
        }
    }

    // Kotlin max JVM target is 24 while toolchain is 25; align Java bytecode to 24 to match.
    tasks.withType<JavaCompile> {
        options.release.set(24)
    }

    tasks.withType<Test> {
        useJUnitPlatform()
    }

    // Apply Jib convention to every Spring Boot app module (ADR-0019).
    // The convention sets base image, JVM flags, OCI labels, and image naming.
    // Per-service overrides (e.g. container.ports) belong in the module's own build.gradle.kts.
    pluginManager.withPlugin("org.springframework.boot") {
        apply(plugin = "commerce.jib-convention")
    }
}

/**
 * Flyway 마이그레이션이 실제로 실행되는지 검증한다.
 *
 * Spring Boot 4 부터 Flyway 자동설정이 `spring-boot-flyway` 모듈로 분리됐다.
 * `org.flywaydb:flyway-core` 만 선언하면 **아무 경고 없이 마이그레이션이 그냥 실행되지 않는다** —
 * 앱은 정상 기동하고 `ddl-auto` 가 스키마를 만들어버려 한참 뒤에야 드러난다.
 * 실제로 운영 스키마 15개 중 13개가 이 상태였다(2026-08-09 실측: flyway_schema_history 부재).
 *
 * 마이그레이션을 실행하는 길은 둘이고, 둘 중 하나는 있어야 한다:
 *   1. `spring-boot-flyway` 자동설정 — 단독 앱의 정상 경로
 *   2. `ScopedFlywayMigrator` 직접 등록 — 폴드된 앱(ADR-0058)의 경로.
 *      한 클래스패스에 도메인별 `V1__…` 이 공존해 자동설정으로는 버전이 충돌한다.
 *
 * ClickHouse 처럼 Flyway 가 지원하지 않는 대상은 `db/migration-clickhouse` 같은 별도 이름을
 * 쓰고 파일 상단에 적용 방법을 적어 둔다 — 이 검사는 `migration` 디렉터리의 .sql 만 본다.
 */
val flywayNotWiredYet = emptySet<String>()

val verifyFlywayWiring by tasks.registering {
    group = "verification"
    description = "마이그레이션을 가진 모듈이 Flyway 를 실제로 실행하는지 확인"
    doLast {
        val offenders = subprojects.filter { sp ->
            val res = sp.file("src/main/resources")
            val hasMigrations = res.walkTopDown()
                .any { it.isFile && it.extension == "sql" && it.parentFile.name == "migration" }
            if (!hasMigrations) return@filter false
            val autoConfigured = sp.configurations.findByName("runtimeClasspath")
                ?.allDependencies
                ?.any { it.group == "org.springframework.boot" && it.name == "spring-boot-flyway" } == true
            val explicitMigrator = sp.file("src/main/kotlin").walkTopDown()
                .any { it.isFile && it.extension == "kt" && it.readText().contains("ScopedFlywayMigrator") }
            !(autoConfigured || explicitMigrator) && sp.name !in flywayNotWiredYet
        }
        if (offenders.isNotEmpty()) {
            throw GradleException(
                offenders.joinToString(
                    prefix = "Flyway 마이그레이션이 실행되지 않는 모듈:\n  ",
                    separator = "\n  ",
                    postfix = "\n\n단독 앱이면 implementation(\"org.springframework.boot:spring-boot-flyway\") 를, " +
                        "폴드된 앱이면 ScopedFlywayMigrator 빈을 추가할 것.",
                ) { it.path },
            )
        }
    }
}

// 루트에는 check 태스크가 없다 — 서브프로젝트의 check 에 붙여 ./gradlew build 로 함께 돈다.
subprojects { plugins.withId("java") { tasks.named("check") { dependsOn(verifyFlywayWiring) } } }

/**
 * 외부 API 호출이 쿼터 게이트를 거치는지 검증한다 (ADR-0082 §6).
 *
 * 필터·인터셉터를 아무리 잘 만들어도 이 한 줄이면 무력화된다:
 *
 *   private val webClient = WebClient.builder().build()   // 공용 팩토리를 안 거친다
 *
 * 그래서 "외부 API 호스트를 직접 부르는 모듈은 provider 를 참조해야 한다"를 빌드가 강제한다.
 * 문서와 리뷰는 사람이 빠뜨리지만 빌드는 안 빠뜨린다 (verifyFlywayWiring 과 같은 패턴).
 *
 * 텍스트 스캔이라 정밀하지 않다 — 그래서 **호스트 문자열**이라는 좁고 구체적인 신호만 본다.
 * 오탐이 잦으면 사람들이 허용목록으로 통과시키고, 그 순간 검사는 없는 것이 된다.
 */
val externalApiHosts = listOf(
    "openapi.naver.com",        // 네이버 검색
    "googleapis.com",           // YouTube Data / Places / Directions
    "apis.data.go.kr",          // 공공데이터포털
    "challenges.cloudflare.com", // Turnstile 사람 확인
)

/**
 * 게이트를 정의하는 모듈 자신과, 호스트를 문서/설정으로만 다루는 모듈.
 * **항목마다 왜인지 남긴다** — 이유 없는 예외가 쌓이면 검사가 죽는다.
 */
val quotaGateExempt = setOf(
    "common",   // 게이트 구현체가 사는 곳
)

val verifyExternalApiQuota by tasks.registering {
    group = "verification"
    description = "외부 API 호스트를 직접 호출하는 모듈이 쿼터 게이트를 참조하는지 확인"
    doLast {
        val offenders = subprojects.filter { sp ->
            if (sp.name in quotaGateExempt) return@filter false
            val src = sp.file("src/main")
            if (!src.exists()) return@filter false

            var callsExternal = false
            var referencesGate = false
            src.walkTopDown()
                .filter { it.isFile && it.extension in setOf("kt", "java", "py") }
                .forEach { f ->
                    val text = f.readText()
                    if (externalApiHosts.any { host -> text.contains(host) }) callsExternal = true
                    if (text.contains("ExternalApiProvider")) referencesGate = true
                }
            callsExternal && !referencesGate
        }
        if (offenders.isNotEmpty()) {
            throw GradleException(
                offenders.joinToString(
                    prefix = "외부 API 를 부르면서 쿼터 게이트를 안 타는 모듈:\n  ",
                    separator = "\n  ",
                    postfix = "\n\nWebClient 면 ExternalApiQuotaGuards.filter(provider, ledger) 를 " +
                        "ExchangeFilterFunction 으로 걸고,\nRestClient 면 .interceptor(...) 를 붙일 것 " +
                        "(ADR-0082). 논블로킹에 AOP 를 쓰면 재시도를 못 센다.",
                ) { it.path },
            )
        }
    }
}

subprojects { plugins.withId("java") { tasks.named("check") { dependsOn(verifyExternalApiQuota) } } }

/**
 * 레이어 의존 규칙을 빌드에서 강제한다 (ADR-0083 §5).
 *
 * 문서(package-structure.md)와 리뷰만으로는 지켜지지 않았다 — 가장 최근에 만든 세 도메인이
 * 서비스에 JpaRepository 를 직접 주입한 채 리뷰를 통과했다. 규칙은 셋이고 전부 침묵하는 위반이다.
 *
 *   ① application 패키지가 infrastructure 를 import 하지 않는다
 *   ② :*:domain 모듈이 Spring/JPA 를 선언하지 않는다 (의존성 그래프 — 텍스트보다 정확)
 *   ③ 파일 경로에서 유도한 패키지 == package 선언
 *
 * 기존 위반은 모듈 단위 허용목록으로 통과시킨다. **항목마다 왜·어느 단계에서 비우는지 적는다**
 * (docs/plans/2026-08-26-layer-structure-alignment.md). 비운 항목은 다시 넣지 않는다 —
 * 허용목록이 "일단 통과" 창구가 되는 순간 이 검사는 없는 것이 된다.
 */
val layerGateOutside = setOf(
    ":gateway",          // 인프라 단일 모듈 — 레이어 없음
    ":common",           // 공유 라이브러리
    ":agent-viewer:api", // 개발 도구, 플랫폼 서비스 아님
    ":game:sim",         // KMP
    ":game:web",         // KMP
)

// ① 허용목록 — 비어 있어야 정상
val layerImportExempt = mapOf<String, String>(
    // 2026-08-26 P4 완료 — 비어 있어야 정상. 새 항목을 넣지 않는다
)

// ② 허용목록 — 영구 예외 하나뿐
val domainFrameworkExempt = mapOf(
    ":search:domain" to "Page/Pageable 포트 시그니처 — 문서화된 유일한 예외 (package-structure.md)",
)

// ③ 허용목록 — 비어 있어야 정상
// ④ 허용목록 — 비어 있어야 정상
val useCaseGateExempt = mapOf<String, String>(
    // 2026-08-26 P7·P9 완료 — 비어 있어야 정상. 새 항목을 넣지 않는다
)

/**
 * ⑦ 교차 서비스 import 의 **영구 예외** — 합성 루트(호스트 앱)만.
 *
 * ADR-0058 불변식 1 은 `{domain}:feature` 끼리의 결합을 막는 것이지, 호스트가 폴드된 도메인의
 * 인바운드 포트를 부르는 것까지 막지 않는다. 원장 정리(ADR-0077)는 blog·resume 을 함께 만져야 해서
 * 호스트 말고 있을 곳이 없다. 비워야 할 부채가 아니라 **의도된 배선**이다.
 *
 * 다만 여기 적힌 파일은 **재분리 시 같이 고쳐야 컴파일된다** — ADR-0058 재분리 체크리스트가
 * 문자 그대로는 이걸 안 적고 있어 함께 보강했다.
 *
 * **면제는 모듈이 아니라 파일 단위다.** ①~⑥의 모듈 면제는 "비우면 사라지는" 임시 상태라 괜찮지만
 * ⑦은 영구라 모듈째 열면 구멍도 영구가 된다 — 그러면 같은 모듈의 *도메인* 코드가 남의 도메인을
 * 불러도 게이트가 침묵한다(`code-dictionary` 는 호스트이면서 자기 도메인이기도 하다).
 * 파일 단위로 두면 **두 번째 교차 배선이 생기는 순간 빌드가 막고**, 재분리 체크리스트가 가리키는
 * "목록" 이 실제로 파일 목록이 된다.
 */
val crossServiceImportAllowed = mapOf(
    ":code-dictionary:app" to mapOf(
        "com/kgd/codedictionary/infrastructure/retention/RetentionRunner.kt" to
            "합성 루트: 폴드된 blog 의 PurgeBlogViewsUseCase 를 부른다 (ADR-0077 원장 정리)",
    ),
)

val dirPackageExempt = mapOf<String, String>(
    // 2026-08-26 P3 완료 — 변종 D 120+17 파일 git mv. 새 항목을 넣지 않는다
)

val verifyLayerDependencies by tasks.registering {
    group = "verification"
    description = "application→infrastructure import · domain 프레임워크 의존 · 디렉토리==패키지 를 확인 (ADR-0083)"
    doLast {
        val packageLine = Regex("""^package\s+([\w.]+)""", RegexOption.MULTILINE)
        // application 이 인프라에 닿는 경로는 둘이다 — 남의 infrastructure 패키지를 부르거나,
        // 자기 패키지 안에 JPA 를 직접 들이거나(`interface XRepo : JpaRepository<…>`).
        // 후자는 `com.kgd.*.infrastructure.` 가 한 번도 안 나와 첫 정규식만으로는 통과한다.
        // 마지막 패키지 세그먼트가 service 인 것만 — code-dictionary 에는 `service` 라는 **엔티티**가 있어
        // `application.service.dto.X` 를 레이어로 오인하면 안 된다. 뒤에 대문자(타입명)를 요구해 가른다.
        val ctorParams = Regex("""^class (\w+)\(([^)]*)\)""", setOf(RegexOption.MULTILINE, RegexOption.DOT_MATCHES_ALL))
        val injectedType = Regex(""":\s*([A-Z]\w*)""")
        // `import a.b.C` → (a.b, C). 별칭(`as D`)은 주입 타입으로 거의 안 쓰이므로 원 이름만 본다
        val importedType = Regex("""^import\s+([\w.]+)\.(\w+)$""", RegexOption.MULTILINE)
        // presentation 이 주입해도 되는 선언 위치: 인바운드 포트(usecase) · 프레젠테이션 로컬 · 설정값
        val presentationAllowedPkg = listOf(".usecase.", ".presentation.", ".config.")
        // com.kgd.* 최상위 선언 → 선언 패키지. 타입 이름만으로 '어느 레이어에서 온 것인지' 를 판정한다
        val kgdDeclarations: Map<String, String> = subprojects
            .mapNotNull { it.file("src/main/kotlin").takeIf(File::exists) }
            .flatMap { it.walkTopDown().filter { f -> f.isFile && f.extension == "kt" }.toList() }
            .fold(mutableMapOf()) { acc, f ->
                val text = f.readText()
                val pkg = Regex("""^package (com\.kgd\.[\w.]+)""", RegexOption.MULTILINE)
                    .find(text)?.groupValues?.get(1)
                if (pkg != null) {
                    Regex(
                        """^(?:@\w+(?:\([^)]*\))?\s*)*(?:data |enum |sealed |value |abstract |open )*(?:class|interface|object) (\w+)""",
                        RegexOption.MULTILINE,
                    ).findAll(text).forEach { m -> acc.putIfAbsent(m.groupValues[1], pkg) }
                }
                acc
            }
        val kgdImport = Regex("""^import\s+com\.kgd\.(\w+)\.""", RegexOption.MULTILINE)
        val presentationImport = Regex(
            """^import\s+com\.kgd\.\w+\.presentation\.""",
            RegexOption.MULTILINE,
        )
        val serviceImport = Regex(
            """^import\s+com\.kgd\.\w+\.application\.[\w.]*service\.[A-Z]""",
            RegexOption.MULTILINE,
        )
        // application 이 인프라에 닿는 경로는 셋이다.
        //   ㉠ 남의 infrastructure 패키지를 부른다
        //   ㉡ 자기 패키지 안에 JPA 를 직접 들인다 (`interface XRepo : JpaRepository<…>`)
        //   ㉢ 기술 클라이언트를 직접 손에 쥔다 (WebClient·OpenSearchClient·Redis·Kafka…)
        // ㉡㉢ 은 `com.kgd.*.infrastructure.` 가 한 번도 안 나와 첫 패턴만으로는 통과한다. ㉢ 은 실제로
        // quant `GlobalIndicesQuery` 가 그랬다 — UseCase 를 구현하고 있어 ④⑤에는 정상으로 보이는데
        // application 안에서 Yahoo URL 로 WebClient 를 세우고 있었다.
        //
        // **I/O 경계만 넣는다.** Caffeine 같은 인메모리 자료구조는 프로세스 밖으로 나가지 않으므로
        // 기술 누수가 아니다 — 넣으면 캐시 TTL 같은 application 정책까지 포트 뒤로 밀게 된다.
        val infraImport = Regex(
            """^import\s+(""" +
                """com\.kgd\.\w+\.infrastructure\.|""" +
                """org\.springframework\.data\.jpa\.|jakarta\.persistence\.|""" +
                """org\.springframework\.data\.redis\.|org\.springframework\.kafka\.|org\.apache\.kafka\.|""" +
                """org\.springframework\.web\.reactive\.function\.client\.|org\.springframework\.web\.client\.|""" +
                """org\.opensearch\.|org\.springframework\.jdbc\.|org\.hibernate\.|javax\.sql\.|com\.zaxxer\.hikari\.""" +
                """)""",
            RegexOption.MULTILINE,
        )
        val failures = mutableListOf<String>()

        subprojects.filter { it.path !in layerGateOutside }.forEach { sp ->
            val srcRoot = sp.file("src/main/kotlin")
            if (!srcRoot.exists()) return@forEach
            val ktFiles = srcRoot.walkTopDown().filter { it.isFile && it.extension == "kt" }.toList()

            // ① application → infrastructure
            if (sp.path !in layerImportExempt) {
                ktFiles.forEach { f ->
                    val text = f.readText()
                    val pkg = packageLine.find(text)?.groupValues?.get(1) ?: return@forEach
                    // presentation 도 같은 규칙 — 컨트롤러가 JpaRepository/어댑터를 직접 부르면
                    // application 을 통째로 건너뛴 것이라 변종 C 보다 나쁘다
                    val layer = when {
                        ".application." in "$pkg." -> "application"
                        ".presentation." in "$pkg." -> "presentation"
                        else -> null
                    }
                    if (layer != null && infraImport.containsMatchIn(text)) {
                        failures += "[① $layer→infrastructure] ${sp.path}: ${f.relativeTo(srcRoot)}"
                    }
                }
            }

            // ⑦ 교차 서비스 import 금지 (ADR-0058 불변식 1 을 코드로)
            //    "교차 import 가 컴파일 에러로 차단된다" 고 적혀 있지만, 실제로는 호스트가 폴드된
            //    도메인을 build.gradle 로 의존하는 순간 컴파일은 통과한다. 즉 그 불변식에는
            //    강제 장치가 없었다. 합성 루트만 예외로 두고 나머지는 여기서 막는다.
            val crossAllowedFiles = crossServiceImportAllowed[sp.path].orEmpty().keys
            val ownRoots = ktFiles.mapNotNull { packageLine.find(it.readText())?.groupValues?.get(1) }
                .mapNotNull { it.split(".").getOrNull(2) }
                .toSet() + "common"
            ktFiles.forEach { f ->
                val rel = f.relativeTo(srcRoot).path.replace(File.separatorChar, '/')
                if (rel in crossAllowedFiles) return@forEach
                kgdImport.findAll(f.readText()).forEach { m ->
                    if (m.groupValues[1] !in ownRoots) {
                        failures += "[⑦ 교차 서비스 import] ${sp.path}: $rel ← com.kgd.${m.groupValues[1]}"
                    }
                }
            }

            // ⑥ infrastructure → presentation 금지 (①의 대칭형)
            //    지금까지 규칙은 전부 '안쪽이 바깥을 부르는' 방향만 봤다. 반대 방향도 같은 사고를 낸다 —
            //    quant 어댑터가 프레젠테이션 DTO 를 그대로 직렬화해 DB 에 넣고 있었고, 그러면
            //    @JsonTypeInfo 판별자가 API 계약이자 이미 저장된 값이 되어 FE 와 맞추려 이름을 바꾸는
            //    순간 기존 행이 못 읽힌다. 저장 포맷은 infrastructure 가 따로 소유해야 한다.
            if (sp.path !in useCaseGateExempt) {
                ktFiles.forEach { f ->
                    val text = f.readText()
                    val pkg = packageLine.find(text)?.groupValues?.get(1) ?: return@forEach
                    if (".infrastructure." !in "$pkg.") return@forEach
                    if (presentationImport.containsMatchIn(text)) {
                        failures += "[⑥ infrastructure→presentation] ${sp.path}: ${f.relativeTo(srcRoot)}"
                    }
                }
            }

            // ② domain 모듈의 프레임워크 선언 (의존성 그래프)
            if (sp.name == "domain" && sp.path !in domainFrameworkExempt) {
                val leaked = sp.configurations.findByName("runtimeClasspath")
                    ?.allDependencies
                    ?.filter { d ->
                        val g = d.group ?: return@filter false
                        g.startsWith("org.springframework") || g == "jakarta.persistence"
                    }
                    .orEmpty()
                leaked.forEach { failures += "[② domain 프레임워크] ${sp.path}: ${it.group}:${it.name}" }
            }

            // ③ 디렉토리 == 패키지
            if (sp.path !in dirPackageExempt) {
                ktFiles.forEach { f ->
                    val declared = packageLine.find(f.readText())?.groupValues?.get(1) ?: return@forEach
                    val expected = f.parentFile.relativeTo(srcRoot).path.replace(File.separatorChar, '.')
                    if (declared != expected) {
                        failures += "[③ 디렉토리≠패키지] ${sp.path}: ${f.relativeTo(srcRoot)} 는 $declared"
                    }
                }
            }

            // ⑤ presentation 생성자에는 UseCase 인터페이스만 — 레이아웃과 무관하게 본다
            //    ④는 `service` 라는 패키지 이름에 기대므로, UseCase 와 구현이 같은 패키지에 사는
            //    레이아웃에서는 못 잡는다 (quant 가 그랬다). 이 규칙은 주입 '타입이 어디 선언됐는지' 를 본다.
            if (sp.path !in useCaseGateExempt) {
                ktFiles.forEach { f ->
                    val text = f.readText()
                    val pkg = packageLine.find(text)?.groupValues?.get(1) ?: return@forEach
                    if (".presentation." !in "$pkg.") return@forEach
                    // 타입 → 선언 패키지 해석은 **그 파일의 import 우선**. 전역 심플명 색인은 같은 이름이
                    // 두 패키지에 있으면(현재 46건) 파일시스템 순서로 승자가 갈려 로컬과 CI 의 판정이
                    // 달라진다. import 가 있으면 그것이 답이고, 없으면 같은 패키지다.
                    val localImports = importedType.findAll(text)
                        .associate { it.groupValues[2] to it.groupValues[1] }
                    ctorParams.findAll(text).forEach { ctor ->
                        injectedType.findAll(ctor.groupValues[2]).forEach { t ->
                            val name = t.groupValues[1]
                            val declared = localImports[name]
                                ?: pkg.takeIf { kgdDeclarations[name] == pkg }
                                ?: return@forEach            // 외부 라이브러리이거나 판정 불가
                            if (!declared.startsWith("com.kgd.")) return@forEach
                            val ok = presentationAllowedPkg.any { it in "$declared." }
                            if (!ok) {
                                failures += "[⑤ presentation 주입] ${sp.path}: ${f.relativeTo(srcRoot)} ← " +
                                    "$name ($declared)"
                            }
                        }
                    }
                }
            }

            // ④ presentation 은 application 의 service 구현이 아니라 usecase 인터페이스를 본다
            if (sp.path !in useCaseGateExempt) {
                ktFiles.forEach { f ->
                    val text = f.readText()
                    val pkg = packageLine.find(text)?.groupValues?.get(1) ?: return@forEach
                    if (".presentation." !in "$pkg." ) return@forEach
                    if (serviceImport.containsMatchIn(text)) {
                        failures += "[④ presentation→application.service] ${sp.path}: ${f.relativeTo(srcRoot)}"
                    }
                }
            }
        }

        if (failures.isNotEmpty()) {
            throw GradleException(
                failures.joinToString(
                    prefix = "레이어 규칙 위반 (ADR-0083):\n  ",
                    separator = "\n  ",
                    postfix = "\n\n① 서비스는 application/{entity}/port 의 Port 만 주입하고 Adapter 가 infrastructure 에서 구현한다.\n" +
                        "② domain 모듈의 build.gradle.kts 에서 Spring/JPA 의존을 뺀다.\n" +
                        "③ 파일을 package 선언과 같은 디렉토리로 git mv 한다 (package 은 그대로).\n" +
                        "④ 컨트롤러는 application/{entity}/usecase 의 UseCase 인터페이스를 주입한다. DTO 가 service 패키지에\n" +
                        "⑥ 저장 포맷을 프레젠테이션 DTO 로 쓰지 않는다 — infrastructure 가 자기 payload 타입을 갖는다.\n" +
                        "⑦ 컨텍스트 간 통신은 Kafka/HTTP 로 한다 (ADR-0058 불변식 1). 호스트 합성 루트만 예외.\n" +
                        "   있으면 dto 로 옮긴다 — 구현을 부르는 것과 타입을 쓰는 것은 다르지만 위치가 같으면 구분이 안 된다.\n" +
                        "기존 위반의 정리 순서: docs/plans/2026-08-26-layer-structure-alignment.md",
                ),
            )
        }
    }
}

subprojects { plugins.withId("java") { tasks.named("check") { dependsOn(verifyLayerDependencies) } } }

// ─────────────────────────────────────────────────────────────────────────────
// 검색 인덱스 계약 — 매핑 JSON 과 Kotlin 문서 클래스가 어긋나지 않는지 (ADR-0055/0065)
//
// 인덱스마다 쓰기(:batch·:consumer)와 읽기(:app) 문서 클래스가 따로 있다. 별개 배포 단위라
// 클래스를 합치지 않는 것이 맞지만, 그러면 26개 필드가 여러 파일에 흩어진 채 **아무것도 어긋남을
// 잡지 않는다.** 특히 읽기 쪽은 @JsonIgnoreProperties(ignoreUnknown = true) 라 필드를 빠뜨려도
// 컴파일 에러가 아니라 조용히 기본값(0/null)으로 읽힌다 — 검색 결과의 값이 비어야 알아챈다.
//
// 계약의 SSOT 는 Kotlin 클래스가 아니라 매핑 JSON 이고, 이 검사는 각 클래스가 그 투영인지 본다.
//   쓰기 클래스 == 매핑 키 (정확히 같아야 한다 — 매핑에 없는 필드를 색인하거나, 선언된 필드를 비운다)
//   읽기 클래스 ⊆ 매핑 키 (빠진 것은 아래 allowlist 에 "왜" 를 적는다)
val searchIndexContracts = listOf(
    Triple("regions", "search/batch/src/main/resources/opensearch/regions-index.json", listOf(
        "search/batch/src/main/kotlin/com/kgd/search/infrastructure/indexing/RegionIndexDocument.kt" to "write",
        "search/app/src/main/kotlin/com/kgd/search/infrastructure/opensearch/RegionSearchDocument.kt" to "read",
    )),
    Triple("attractions", "search/batch/src/main/resources/opensearch/attractions-index.json", listOf(
        "search/batch/src/main/kotlin/com/kgd/search/infrastructure/indexing/AttractionIndexDocument.kt" to "write",
        "search/app/src/main/kotlin/com/kgd/search/infrastructure/opensearch/AttractionSearchDocument.kt" to "read",
    )),
    Triple("unified", "search/batch/src/main/resources/opensearch/unified-index.json", listOf(
        "search/batch/src/main/kotlin/com/kgd/search/infrastructure/indexing/UnifiedIndexDocument.kt" to "write",
        "search/app/src/main/kotlin/com/kgd/search/infrastructure/opensearch/UnifiedSearchDocument.kt" to "read",
    )),
    Triple("products", "search/batch/src/main/resources/opensearch/products-index.json", listOf(
        "search/batch/src/main/kotlin/com/kgd/search/infrastructure/indexing/ProductIndexDocument.kt" to "write",
        "search/consumer/src/main/kotlin/com/kgd/search/infrastructure/indexing/ProductIndexDocument.kt" to "write",
        "search/app/src/main/kotlin/com/kgd/search/infrastructure/opensearch/ProductSearchDocument.kt" to "read",
    )),
)

// 읽기 클래스가 의도적으로 안 읽는 필드 — 항목마다 "왜" 를 적는다
val searchReadOmitted = mapOf(
    "unified" to mapOf(
        "body" to "검색 전용 평문 — 질의가 _source.excludes 로 빼므로 응답에 오지 않는다 (ADR-0090 D6)",
    ),
    "attractions" to mapOf(
        "idSort" to "정렬 전용 색인 필드 — 응답에 쓰지 않는다",
        "titleJamo" to "자모 분해 검색 전용 — 응답에 쓰지 않는다",
        "embedding" to "벡터 레그 전용(knn_vector) — 질의가 _source.excludes 로 빼므로 응답에 오지 않는다 (ADR-0090)",
        "embeddingModel" to "색인된 벡터의 스탬프 — 질의 경로가 설정과 견주는 값이지 응답 필드가 아니다 (ADR-0090)",
        "embeddingHash" to "임베딩 텍스트 해시 — 어느 텍스트로 만든 벡터인지 추적용, 검색·응답 모두 안 쓴다 (ADR-0090)",
        "lclsSystm1" to "원천 분류체계 — 필터 축이지 응답 필드가 아니다 (표시 이름은 place category-codes 가 갖는다)",
        "lclsSystm2" to "위와 같음 (중분류)",
        "lclsSystm3" to "위와 같음 (소분류)",
        "setting" to "실내·실외 — 질의 이해가 거는 필터 축이지 응답 필드가 아니다",
        "clickBoost" to "순위 계수 — 키워드 레그 점수 함수가 색인에서 곱하는 값이지 응답 필드가 아니다(원값은 uniqueClickers14d)",
        "contentUniqueness" to "순위 계수 — 같은 소개문을 쓰는 문서 수로 재색인이 계산해 두 레그 점수 함수가 곱하는 값이지 응답 필드가 아니다",
        "companions" to "동행 적합(KIDS) — 질의의 동반 표현이 점수 함수로 거는 축이지 응답 필드가 아니다",
    ),
)

// 읽기 클래스가 반드시 읽어야 하는 필드 — searchReadOmitted 에 사유를 적어도 통과시키지 않는다.
// 행사 유효 기간은 상세 상태 문구·만료 robots·행사 sitemap 이, 코스 구성은 상세 순서 목록이, 링크는 상세의
// 영상·블로그·딥링크 절이 읽는다(관광지 화면은 place DB 를 읽지 않으므로 색인 말고는 출처가 없다).
// 읽기에서 빠지면 값이 조용히 null 이 되어 진행 중 행사가 「날짜 없음」으로 보이고 코스·링크 절이 사라진다.
val searchReadRequired = mapOf(
    "attractions" to setOf(
        "eventStartEffective", "eventEndEffective", "courseStops", "links", "camping",
        // 무장애·웰니스 — 상세 절·서버 렌더·목록 칩이 읽는다. 관광지 화면은 place DB 를 읽지 않아 색인 말고는 출처가 없다
        "barrierFree", "barrierFreeDetail", "wellnessTheme", "wellnessThemeName",
        // 집중률 — 상세 「혼잡 예측」이 읽는다. 빠지면 절이 조용히 사라진다
        "congestion",
        // 연관 관광지 — 상세 「여기 온 사람들이 함께 간 곳」과 서버 렌더 본문이 읽는다
        "relatedPlaces",
        // 같은 장소의 다른 등록 — 상세 「복합공간」이 읽는다. 빠지면 표시가 조용히 사라진다
        "samePlace",
        // 출처·공공누리 유형·요금 평문·반려동물 원문 — 상세 방문 요약·확인 상태·JSON-LD license 가 읽는다
        "source", "copyrightDivCd", "feeText", "petAcmpyType",
        // 언어 대체 짝 — 상세 hreflang·sitemap 이, 본문 변경 시각 — 최근 갱신 순이 읽는다. 빠지면 hreflang·순서가 조용히 사라진다
        "alternateId", "contentUpdatedAt",
        // 찜 수·근거 기준일 — 상세 근거 줄과 「많이 찜한 곳」이 읽는다. 빠지면 근거 줄이 조용히 사라진다
        "savedCount", "signalsAsOf",
        // 함께 간 곳에 오른 횟수 — 검색·자동완성이 동명 관광지를 줄 세운다. 빠지면 순서가 조용히 옛 순서로 돌아간다
        "coVisitCount",
        // 가까운 역·정류장 — 상세 절과 서버 렌더 본문이 읽는다. 빠지면 절이 조용히 사라진다
        "access",
        // 시군구 이름 — 목록 카드 지역 라벨이 읽는다. 빠지면 라벨이 조용히 시도로 물러난다
        "sigunguName",
    ),
)

val verifySearchIndexContract by tasks.registering {
    group = "verification"
    description = "OpenSearch 매핑 JSON 과 문서 클래스 필드가 일치하는지 확인 (ADR-0055/0065)"
    doLast {
        val valLine = Regex("""^\s+(?:@\w+(?:\([^)]*\))?\s+)*val\s+(\w+)\s*:""", RegexOption.MULTILINE)
        val failures = mutableListOf<String>()

        searchIndexContracts.forEach { (index, mappingPath, classes) ->
            val mappingFile = rootProject.file(mappingPath)
            if (!mappingFile.exists()) {
                failures += "[매핑 없음] $index: $mappingPath"
                return@forEach
            }
            @Suppress("UNCHECKED_CAST")
            val parsed = groovy.json.JsonSlurper().parse(mappingFile) as Map<String, Any?>
            val mappings = parsed["mappings"] as? Map<String, Any?>
            val mappingKeys = (mappings?.get("properties") as? Map<String, Any?>)?.keys?.toSortedSet()
            if (mappingKeys == null) {
                failures += "[매핑 형식] $index: mappings.properties 를 못 읽었다"
                return@forEach
            }

            classes.forEach { (classPath, role) ->
                val f = rootProject.file(classPath)
                if (!f.exists()) {
                    failures += "[클래스 없음] $index($role): $classPath"
                    return@forEach
                }
                // data class 본문의 val 만 — 중첩 타입(GeoPoint 등)은 별도 파일이라 섞이지 않는다
                val body = f.readText().substringAfter("data class ").substringAfter("(").substringBefore("\n)")
                val fields = valLine.findAll(body).map { it.groupValues[1] }.toSortedSet()
                val name = f.name.removeSuffix(".kt")

                val extra = fields - mappingKeys
                if (extra.isNotEmpty()) {
                    failures += "[$index/$role] $name 에 매핑에 없는 필드: ${extra.joinToString(", ")}"
                }
                val missing = mappingKeys - fields
                when (role) {
                    "write" -> if (missing.isNotEmpty()) {
                        failures += "[$index/write] $name 이 매핑 필드를 안 채운다: ${missing.joinToString(", ")}"
                    }
                    "read" -> {
                        val required = searchReadRequired[index].orEmpty()
                        val forbiddenOmissions = required.intersect(searchReadOmitted[index].orEmpty().keys)
                        if (forbiddenOmissions.isNotEmpty()) {
                            failures += "[$index/read] searchReadOmitted 에 넣을 수 없는 필드(searchReadRequired): " +
                                forbiddenOmissions.joinToString(", ")
                        }
                        val requiredMissing = required.intersect(missing) + (required - mappingKeys)
                        if (requiredMissing.isNotEmpty()) {
                            failures += "[$index/read] $name 이 반드시 읽어야 할 필드를 안 읽는다: ${requiredMissing.joinToString(", ")}"
                        }
                        val allowed = searchReadOmitted[index].orEmpty().keys - required
                        val unexplained = missing - allowed
                        if (unexplained.isNotEmpty()) {
                            failures += "[$index/read] $name 이 매핑 필드를 안 읽는다(이유 미기재): ${unexplained.joinToString(", ")}"
                        }
                    }
                }
            }
        }

        if (failures.isNotEmpty()) {
            throw GradleException(
                failures.joinToString(
                    prefix = "검색 인덱스 계약 불일치:\n  ",
                    separator = "\n  ",
                    postfix = "\n\n매핑 JSON(search/batch/src/main/resources/opensearch/)이 SSOT 다. 클래스를 그것에 맞춘다.\n" +
                        "읽기 쪽이 일부러 안 읽는 필드라면 루트 build.gradle.kts 의 searchReadOmitted 에 이유를 적는다.\n" +
                        "읽기 클래스는 ignoreUnknown = true 라 빠뜨려도 컴파일이 통과하고 값만 조용히 빈다.",
                ),
            )
        }
    }
}

subprojects { plugins.withId("java") { tasks.named("check") { dependsOn(verifySearchIndexContract) } } }

/**
 * OpenSearch 인덱스 샤드·레플리카 선언 게이트.
 *
 * 운영 OpenSearch 는 노드가 하나다. 인덱스를 만들 때 선언하지 않으면 서버 기본값(레플리카 1)이 들어가
 * 복제본을 둘 곳이 없어 클러스터가 상시 yellow 가 된다 — 가용성 이득은 없고 진짜 장애 신호만 가린다.
 * 한 경로를 고친 뒤 다른 경로에서 재발했다(2026-09-17 search 정의 4종, 2026-09-25 code-dictionary 개념
 * 인덱스). 모듈 테스트는 각자 자기 경로만 지키므로, 새로 생기는 생성 경로는 여기서 잡는다.
 *
 * 인덱스를 만드는 길은 둘이고 둘 다 선언을 요구한다:
 *   1. 정의 JSON — `src/main/resources/opensearch/` 의 .json 중 settings·mappings 를 가진 것은
 *      settings.index.number_of_shards · number_of_replicas 를 적는다
 *   2. 코드에서 `indices().create` 를 부르는 파일 — 정의 JSON 을 읽어 넣거나(`IndexSettings._DESERIALIZER`,
 *      그 JSON 은 1 이 본다) 빌더에 numberOfShards · numberOfReplicas 를 직접 적는다
 * 값은 보지 않는다 — 노드가 늘면 레플리카를 올리는 것이 맞고, 여기서 막을 것은 「선언 없음」이다.
 */
val verifyIndexShardDeclaration by tasks.registering {
    group = "verification"
    description = "OpenSearch 인덱스를 만드는 모든 경로가 샤드·레플리카를 선언하는지 확인"
    doLast {
        val offenders = mutableListOf<String>()
        subprojects.forEach { sp ->
            sp.file("src/main/resources/opensearch").listFiles { f -> f.extension == "json" }.orEmpty().forEach { f ->
                @Suppress("UNCHECKED_CAST")
                val parsed = groovy.json.JsonSlurper().parse(f) as? Map<String, Any?> ?: return@forEach
                val settings = parsed["settings"] as? Map<String, Any?>
                if (settings == null || parsed["mappings"] == null) return@forEach
                val index = settings["index"] as? Map<String, Any?>
                val missing = listOf("number_of_shards", "number_of_replicas").filter { index?.get(it) == null }
                if (missing.isNotEmpty()) offenders += "${rootProject.relativePath(f)}: settings.index.${missing.joinToString("·")} 없음"
            }
            sp.file("src/main/kotlin").walkTopDown()
                .filter { it.isFile && it.extension == "kt" }
                .forEach { f ->
                    val text = f.readText()
                    if ("indices().create" !in text) return@forEach
                    val fromDefinition = "IndexSettings._DESERIALIZER" in text
                    val declared = "numberOfShards(" in text && "numberOfReplicas(" in text
                    if (!fromDefinition && !declared) {
                        offenders += "${rootProject.relativePath(f)}: indices().create 에 numberOfShards·numberOfReplicas 없음"
                    }
                }
        }
        if (offenders.isNotEmpty()) {
            throw GradleException(
                offenders.joinToString(
                    prefix = "샤드·레플리카를 선언하지 않고 인덱스를 만드는 경로:\n  ",
                    separator = "\n  ",
                    postfix = "\n\n선언이 없으면 레플리카 1 이 들어가 단일 노드 클러스터가 yellow 가 된다. " +
                        "정의 JSON 은 settings.index 에, 빌더는 .numberOfShards(1).numberOfReplicas(0) 로 적을 것.",
                ),
            )
        }
    }
}

subprojects { plugins.withId("java") { tasks.named("check") { dependsOn(verifyIndexShardDeclaration) } } }

/**
 * ADR-0093 파드 토폴로지 게이트.
 *
 * 새 도메인은 **기본적으로 새 파드를 만들지 않는다.** 성격 축으로 정한 상주 파드 중 하나에
 * `:{domain}:feature` 로 접히고, 새 파드를 만들려면 그것이 의식적인 결정이어야 한다.
 * ADR-0058 이 분류표를 적어 두고도 그 뒤 석 달 동안 도메인 다섯이 표를 거치지 않고
 * 파드를 하나씩 더 만들었다 — 문서만으로는 안 지켜진다는 증거다.
 *
 * 그래서 배포 단위를 빌드가 센다:
 *  1. `settings.gradle.kts` 의 `:{x}:app` 은 전부 [approvedPods] 에 있어야 한다.
 *     새 파드를 만들면 여기서 막히고, 통과시키려면 이 목록에 한 줄 더하며 ADR 을 고치게 된다.
 *  2. 그 파드는 jib 매핑·images.yml 의 ALL_JVM·k8s/base/<name>/deployment.yaml 셋을 다 가져야 한다.
 *     하나라도 빠지면 조용히 깨진다 — jib 은 SKIPPED 로 넘어가고 워크플로는 성공으로 끝나
 *     매니페스트 태그만 올라가 ErrImagePull 이 된다(2026-09-11 engagement 에서 실제로 겪음).
 */
val approvedPods: Set<String> = setOf(
    // 단독 유지 (ADR-0093 §2 에 근거 기재)
    "gateway", "auth", "search", "analytics",
    // 폴드 호스트
    "commerce", "account", "engagement", "sideapp", "content", "atlas",
    // 상주 아님(배치·보조) — 이미지는 있으나 Deployment 가 없거나 CronJob 이다
    "agent-viewer",
)

/** [approvedPods] 중 상주 Deployment 를 갖는 것. jib·ALL_JVM·k8s 매니페스트 셋을 다 요구한다. */
val residentPods: Set<String> = approvedPods - setOf("agent-viewer")

val verifyPodTopology by tasks.registering {
    group = "verification"
    description = "배포 단위(:*:app)가 승인된 파드 목록과 배포 배선을 벗어나지 않는지 확인"
    doLast {
        val failures = mutableListOf<String>()

        val settingsText = rootProject.file("settings.gradle.kts").readText()
        val declared = Regex("\"([a-z0-9-]+):app\"").findAll(settingsText).map { it.groupValues[1] }.toSortedSet()

        (declared - approvedPods).forEach {
            failures += "새 배포 단위 ':$it:app' — ADR-0093 의 파드 분류를 거치지 않았다. " +
                "다른 파드에 ':$it:feature' 로 접거나, 정말 새 파드라면 approvedPods 에 추가하고 ADR 을 고칠 것"
        }

        val gatewayYml = rootProject.file("gateway/src/main/resources/application.yml").readText()
        val adminHealthList = rootProject.file("admin/frontend/src/api/system.ts").readText()
            .substringAfter("const SERVICES = [").substringBefore("];")

        declared.filter { it in residentPods }.forEach { pod ->
            if (!rootProject.file("k8s/base/$pod/deployment.yaml").exists()) {
                failures += "k8s/base/$pod/deployment.yaml 이 없다 — 이미지는 나오는데 배포될 곳이 없다"
            }
            // 파드가 살아 있는지 **밖에서** 물을 수 있어야 한다. 게이트웨이 자신은 /actuator/health
            // 를 직접 노출하므로 프록시 라우트를 갖지 않는다.
            if (pod != "gateway" && !gatewayYml.contains("Path=/svc/$pod/actuator/health")) {
                failures += "gateway application.yml 에 /svc/$pod/actuator/health 라우트가 없다 — " +
                    "밖에서 이 파드의 health 를 물을 길이 없다"
            }
            if (!adminHealthList.contains("name: '$pod'")) {
                failures += "admin/frontend/src/api/system.ts 의 SERVICES 에 '$pod' 이 없다 — " +
                    "시스템 대시보드가 이 파드를 세지 않는다. 파드가 사라진 뒤에도 줄이 남아 " +
                    "계속 DOWN 으로 보이던 것이 같은 자리다 (code-dictionary → atlas)"
            }
        }

        // Argo sync wave — 게이트웨이는 **맨 마지막**이어야 한다.
        // 라우트는 목적지가 이미 있을 때만 유효한데, 게이트웨이가 백엔드보다 먼저 갱신되면
        // 새 경로를 아는 게이트웨이가 아직 옛 이미지인 백엔드를 가리키는 창이 매 배포마다 생긴다.
        // 웨이브가 아예 없으면 wave 0 — 인프라 StatefulSet 과 같이 떠서 CPU 예산을 넘긴다
        // (account 가 ADR-0093 ① 이후 계속 그 상태였다).
        val overlay = rootProject.file("k8s/overlays/oci-arm/kustomization.yaml").readText()
        val waveOf: Map<String, Int> = Regex(
            """target:\s*\{kind: Deployment, name: "\^\(([^)]+)\)\$"\}[\s\S]*?sync-wave: "(\d+)"""",
        ).findAll(overlay).flatMap { m ->
            val wave = m.groupValues[2].toInt()
            m.groupValues[1].split("|").map { it to wave }
        }.toMap()

        val backendWaves = residentPods.filter { it != "gateway" }.mapNotNull { pod ->
            val w = waveOf[pod]
            if (w == null) {
                failures += "$pod 에 argocd sync-wave 가 없다 — wave 0 으로 인프라 StatefulSet 과 " +
                    "같은 배치에 떠서 웨이브당 JVM 2개 예산 밖이 된다"
            }
            w
        }
        val gatewayWave = waveOf["gateway"]
        if (gatewayWave == null) {
            failures += "gateway 에 argocd sync-wave 가 없다 — 라우트가 백엔드보다 먼저 나간다"
        } else {
            val later = backendWaves.filter { it >= gatewayWave }
            if (later.isNotEmpty()) {
                failures += "gateway 의 sync-wave($gatewayWave)가 마지막이 아니다 — " +
                    "웨이브 ${later.distinct().sorted()} 의 백엔드가 게이트웨이보다 늦게 뜬다. " +
                    "새 라우트가 아직 옛 이미지인 백엔드를 가리키는 창이 생긴다"
            }
        }

        // 어느 도메인이 어느 파드에 있는지 — 호스트 앱의 scanBasePackages 가 단일 원본이다.
        // 아래 두 검사(CI 테스트 arm · NetworkPolicy 라벨)가 이 지도를 함께 쓴다.
        val hostOfDomain: Map<String, String> = residentPods.mapNotNull { pod ->
            rootProject.file("$pod/app/src/main/kotlin").takeIf(File::exists)?.let { root ->
                root.walkTopDown().filter { it.isFile && it.name.endsWith("Application.kt") }
                    .flatMap { Regex("\"com\\.kgd\\.(\\w+)\"").findAll(it.readText()).map { m -> m.groupValues[1] } }
                    .map { it to pod }.toList()
            }
        }.flatten().toMap()

        // 쓰기가 조용히 사라지는 도메인에는 호스트 컨텍스트에서 도는 검사가 있어야 한다.
        // @Modifying 은 호출부 트랜잭션에 얹히므로 한정자가 어긋나면 예외도 로그도 없이 실패한다.
        // 도메인 자기 테스트는 TM 이 하나뿐인 슬라이스라 그 상태에서도 통과한다 — 호스트 스펙이라야 잡는다.
        hostOfDomain.forEach { (pkg, pod) ->
            val module = rootProject.projectDir.listFiles()
                ?.filter { it.isDirectory && File(it, "feature/src/main").isDirectory }
                ?.map { it.name }
                ?.firstOrNull { it.replace("-", "") == pkg }
                ?: return@forEach
            val isPrimary = File(rootProject.projectDir, "$module/feature/src/main").walkTopDown()
                .filter { it.isFile && it.name.endsWith("DataSourceConfig.kt") }
                .any { Regex("^[ \\t]*@Primary", RegexOption.MULTILINE).containsMatchIn(it.readText()) }
            if (isPrimary) return@forEach

            val hasModifying = File(rootProject.projectDir, "$module/feature/src/main").walkTopDown()
                .any { it.isFile && it.extension == "kt" && it.readText().contains("@Modifying") }
            if (!hasModifying) return@forEach

            val hostSpec = File(rootProject.projectDir, "$pod/app/src/test").takeIf(File::exists)
                ?.walkTopDown()?.filter { it.isFile && it.name.endsWith("ContextLoadSpec.kt") }
                ?.joinToString("\n") { it.readText() }
                .orEmpty()
            // 진입점(UseCase·컨슈머) 참조를 본다. 컨트롤러 빈 단언은 presentation 만 쓰므로
            // 그것과 갈린다. 「값이 변했는지」까지는 기계로 못 가리므로 여기까지가 한계다.
            val entryPoints = listOf("com.kgd.$pkg.application.", "com.kgd.$pkg.infrastructure.consumer.")
            if (entryPoints.none { hostSpec.contains(it) }) {
                failures += "$pod 의 ContextLoadSpec 이 $module 의 진입점을 부르지 않는다 — " +
                    "$module 은 비-primary 인데 @Modifying 쓰기를 갖는다. 한정자가 어긋나면 " +
                    "예외 없이 사라지고, 도메인 자기 테스트는 TM 이 하나뿐이라 통과한다. " +
                    "UseCase 를 불러 값이 변했는지 보는 검사가 필요하다"
            }
        }

        // NetworkPolicy 가 폴드를 따라오는지. 정책이 `kgd.io/host-of: {domain}` 을 달면
        // 그 정책의 podSelector 이름들이 **그 도메인을 실제로 담은 파드**여야 한다.
        // 라벨이 안 따라간 정책은 에러 없이 무효가 되거나(열어야 할 것을 안 연다) 조용히 막는다 —
        // blog 가 content 로 옮겨 갔는데 셸 페치 정책은 atlas 를 가리킨 채라 모든 글이
        // SPA 없이 나갔다(로그에 warn 한 줄, 응답은 200).
        rootProject.file("k8s/base/network-policy").listFiles()
            ?.filter { it.isFile && it.extension == "yaml" }
            ?.sortedBy { it.name }
            ?.forEach { policy ->
                val text = policy.readText()
                val domain = Regex("kgd\\.io/host-of:\\s*(\\S+)").find(text)?.groupValues?.get(1) ?: return@forEach
                val expected = hostOfDomain[domain]
                if (expected == null) {
                    failures += "${policy.name}: kgd.io/host-of 가 가리키는 '$domain' 을 담은 호스트가 없다"
                    return@forEach
                }
                val names = Regex("app\\.kubernetes\\.io/name:\\s*(\\S+)").findAll(text)
                    .map { it.groupValues[1] }.toSet()
                if (expected !in names) {
                    failures += "${policy.name}: '$domain' 은 $expected 파드에 있는데 정책이 그것을 " +
                        "가리키지 않는다(${names.joinToString()}). NetworkPolicy 는 라벨이 어긋나도 " +
                        "에러를 내지 않고 조용히 무효가 된다"
                }
            }

        // 위 검사는 `kgd.io/host-of` 를 단 정책에만 걸린다 — 19개 중 1개만 달고 있다.
        // 주석을 손으로 붙이는 구조라 안 붙인 정책은 검사 밖이고, 그게 이 결함이 세 번
        // 재발한 이유다. 이쪽은 옵트인이 아니다: 정책이 고르는 이름은 **매니페스트가 실제로
        // 파드에 붙이는 라벨**이어야 한다. 사라진 파드를 가리키는 정책은 열어야 할 것을 안 연다.
        val labeledPodNames: Set<String> = listOf("k8s/base", "k8s/infra", "k8s/overlays")
            .map(rootProject::file)
            .filter(File::exists)
            .flatMap { base ->
                base.walkTopDown()
                    .filter { it.isFile && it.extension in setOf("yaml", "yml") }
                    .filterNot { it.path.contains("network-policy") }
                    .map { it.readText() }
                    .filter { Regex("kind:\\s*(Deployment|StatefulSet|CronJob|Job|DaemonSet)").containsMatchIn(it) }
                    .flatMap { text ->
                        Regex("app\\.kubernetes\\.io/name:\\s*(\\S+)").findAll(text).map { it.groupValues[1] }
                    }
                    .toList()
            }
            .toSet()

        rootProject.file("k8s/base/network-policy").listFiles()
            ?.filter { it.isFile && it.extension == "yaml" }
            ?.sortedBy { it.name }
            ?.forEach { policy ->
                val text = policy.readText()
                // 두 표기를 모두 본다. `matchExpressions` 의 values 목록은 폴드 때 이름을
                // 고쳐야 했던 자리인데(11-allow-egress-https-public 의 quant·gifticon → sideapp)
                // 앞의 정규식은 콜론을 요구해 그 목록을 지나쳤다.
                val direct = Regex("app\\.kubernetes\\.io/name:\\s*([^\\s,}]+)").findAll(text)
                    .map { it.groupValues[1] }
                val inList = Regex("key:\\s*app\\.kubernetes\\.io/name\\s*,[^\\n]*values:\\s*\\[([^\\]]*)\\]")
                    .findAll(text)
                    .flatMap { m -> m.groupValues[1].split(",").map { it.trim() }.filter { it.isNotEmpty() }.asSequence() }
                (direct + inList)
                    .toSet()
                    .filterNot { it in labeledPodNames }
                    .sorted()
                    .forEach { name ->
                        failures += "${policy.name}: '$name' 을 고르는데 그 이름을 파드에 붙이는 " +
                            "워크로드가 매니페스트에 없다 — NetworkPolicy 는 아무것도 고르지 못해도 " +
                            "에러를 내지 않는다(열어야 할 것을 조용히 안 연다)"
                    }
            }

        // 반대 방향 — 대시보드가 없는 파드를 세고 있으면 영원히 DOWN 이다.
        Regex("\\{ name: '([a-z0-9-]+)'").findAll(adminHealthList).map { it.groupValues[1] }
            .filterNot { it in residentPods }
            .forEach {
                failures += "admin/frontend/src/api/system.ts 의 SERVICES 에 상주 파드가 아닌 " +
                    "'$it' 이 있다 — 그 줄은 영원히 DOWN 으로 보인다"
            }

        if (failures.isNotEmpty()) {
            throw GradleException(
                failures.joinToString(
                    prefix = "파드 토폴로지 위반 (ADR-0093):\n  ",
                    separator = "\n  ",
                    postfix = "\n\n분류 기준은 docs/adr/ADR-0093-service-topology-regrouping.md §1 이다.",
                ),
            )
        }
    }
}

subprojects { plugins.withId("java") { tasks.named("check") { dependsOn(verifyPodTopology) } } }

/**
 * 폴드된 비-@Primary 도메인의 `@Transactional` 한정자 게이트.
 *
 * 한 JVM 에 여러 도메인을 올리면 한정자 없는 `@Transactional` 은 **호스트의 primary TM** 에 붙는다.
 * 그 트랜잭션에는 자기 도메인의 EntityManager 가 참여하지 않아 `@Modifying` 쓰기가 조용히 사라진다 —
 * 컴파일도 기동도 통과하고 예외도 없다. 실제로 deal 클릭 수가 운영에서 이 이유로 0 에 머물렀다.
 *
 * 판정은 소스에서 끌어낸다: `*DataSourceConfig.kt` 에 애너테이션 `@Primary` 가 있으면 그 도메인이
 * 호스트의 primary 라 면제고, 없으면 그 도메인의 모든 `@Transactional` 이 자기 TM 이름을 달아야 한다.
 * (KDoc 안의 "@Primary" 는 줄 앞이 `*` 라 걸리지 않는다.)
 */
val verifyTransactionQualifiers by tasks.registering {
    group = "verification"
    description = "폴드된 비-primary 도메인의 @Transactional 이 자기 TM 한정자를 갖는지 확인"
    doLast {
        val failures = mutableListOf<String>()
        val primaryAnnotation = Regex("^[ \\t]*@Primary\\b", RegexOption.MULTILINE)
        val tmBean = Regex("fun\\s+(\\w*[Tt]ransactionManager)\\s*\\(")
        val txAnnotation = Regex("^[ \\t]*@Transactional\\b.*$", RegexOption.MULTILINE)

        rootProject.projectDir.listFiles()
            ?.filter { it.isDirectory && File(it, "feature/src/main").isDirectory }
            ?.sortedBy { it.name }
            ?.forEach { domainDir ->
                val configs = domainDir.walkTopDown()
                    .filter { it.isFile && it.name.endsWith("DataSourceConfig.kt") }
                    .toList()
                if (configs.isEmpty()) return@forEach
                val text = configs.joinToString("\n") { it.readText() }
                if (primaryAnnotation.containsMatchIn(text)) return@forEach  // 이 호스트의 primary
                val tm = tmBean.find(text)?.groupValues?.get(1) ?: return@forEach

                // 클래스 레벨 `@Qualifier` 는 그 클래스의 모든 @Transactional 에 적용된다
                // (Spring 6.2+). 다만 **그 @Transactional 이 속한 클래스**에 붙어야 한다 —
                // 파일 어딘가에 있기만 하면 되는 게 아니다. 한 파일에 여러 top-level 선언이
                // 있을 때(서비스 + DTO data class), @Qualifier 가 엉뚱한 선언에 붙으면
                // @Transactional 은 여전히 primary TM 에 붙고 쓰기가 조용히 사라진다.
                // 그래서 파일을 top-level 타입 선언 단위로 쪼개 그 클래스 헤더만 본다.
                val topDecl = Regex(
                    """^(?:@[^\n]*\n)*(?:public |internal |private |abstract |open |sealed |data |value |final |enum )*(?:class|object|interface)\b""",
                    RegexOption.MULTILINE,
                )
                File(domainDir, "feature/src/main").walkTopDown()
                    .filter { it.isFile && it.extension == "kt" }
                    .forEach { src ->
                        val text = src.readText()
                        // 각 top-level 선언의 시작 오프셋 — 이 경계로 파일을 클래스별 세그먼트로 나눈다.
                        val starts = topDecl.findAll(text).map { it.range.first }.toList()
                        if (starts.isEmpty()) return@forEach
                        val bounds = starts + listOf(text.length)
                        for (i in starts.indices) {
                            val seg = text.substring(bounds[i], bounds[i + 1])
                            // 이 세그먼트(한 클래스)의 헤더 애너테이션에 클래스 레벨 @Qualifier 가 있나.
                            val header = seg.substringBefore("class ").substringBefore("object ").substringBefore("interface ")
                            if (Regex("@Qualifier\\(\"$tm\"\\)").containsMatchIn(header)) continue
                            txAnnotation.findAll(seg).forEach { m ->
                                if (!m.value.contains("\"$tm\"")) {
                                    val rel = src.relativeTo(rootProject.projectDir)
                                    failures += "$rel: ${m.value.trim()} — 한정자가 이 클래스에 없다. " +
                                        "호스트의 primary TM 에 붙어 이 도메인 쓰기가 조용히 사라진다. " +
                                        "그 @Transactional 이 속한 클래스에 @Qualifier(\"$tm\") 를 붙이거나 " +
                                        "@Transactional(\"$tm\", ...) 로 바꿀 것"
                                }
                            }
                        }
                    }
            }

        if (failures.isNotEmpty()) {
            throw GradleException(
                failures.joinToString(
                    prefix = "트랜잭션 한정자 위반 (ADR-0058/0093):\n  ",
                    separator = "\n  ",
                    postfix = "\n\n근거는 docs/conventions/transactional-usage.md 이다.",
                ),
            )
        }
    }
}

subprojects { plugins.withId("java") { tasks.named("check") { dependsOn(verifyTransactionQualifiers) } } }

/**
 * 설정 파일의 풀 키(maximum-pool-size · minimum-idle)가 실제 풀에 바인딩되는 경로에 있는지 검증한다.
 *
 * 풀 키가 들어가는 경로는 datasource 를 만드는 방식이 정한다:
 *   - `@ConfigurationProperties("P") fun x(): DataSource = DataSourceBuilder.create().build()` → `P.maximum-pool-size`
 *   - `@ConfigurationProperties("P.hikari") fun x(...): HikariDataSource = ...`              → `P.hikari.maximum-pool-size`
 *   - DataSource 빈이 하나도 없어 Boot 자동 구성이 만들 때                                    → `spring.datasource.hikari.*`
 * `DataSourceProperties` 만 바인딩한 풀은 풀 키를 받는 경로가 없다. 어느 경로에도 안 맞는 키는 오류 없이
 * 무시되고 풀은 기본값(최대 10 · 유휴 최소 10)으로 뜬다 — 2026-10-02 운영 MySQL 접속 204개 중
 * 180개가 이렇게 뜬 풀이었다. 판정 근거는 앱과 그 프로젝트 의존 모듈의 빈 선언이고, 런타임 값은
 * 각 호스트의 컨텍스트 로드 spec 이 따로 확인한다.
 */
val verifyDataSourcePoolKeys by tasks.registering {
    group = "verification"
    description = "풀 키가 런타임 HikariDataSource 에 바인딩되는 경로에 있는지 확인"
    doLast {
        val params = """\((?:[^()]|\([^()]*\))*\)"""
        val boundProps = Regex(
            """@ConfigurationProperties\(\s*(?:prefix\s*=\s*)?"([^"]+)"\s*\)\s*\n(?:\s*@[^\n]*\n)*\s*fun\s+\w+\s*$params\s*:\s*(\w+)\s*=\s*([^\n]*)""",
        )
        val dataSourceBean = Regex("""@Bean[^\n]*\n(?:\s*@[^\n]*\n)*\s*fun\s+\w+\s*$params\s*:\s*(?:Hikari)?DataSource\b""")
        val poolKeys = setOf("maximumpoolsize", "minimumidle")

        fun projectDeps(p: Project, seen: MutableSet<Project> = mutableSetOf()): Set<Project> {
            if (!seen.add(p)) return seen
            p.configurations.findByName("runtimeClasspath")?.allDependencies
                ?.withType(ProjectDependency::class.java)
                ?.forEach { projectDeps(project(it.path), seen) }
            return seen
        }

        /** 들여쓰기로 YAML 키를 펼친다 — 풀 키 판정에는 목록·흐름 표기가 필요 없다. */
        fun flatten(file: File): List<Pair<Int, String>> {
            val stack = ArrayList<Pair<Int, String>>()
            val out = ArrayList<Pair<Int, String>>()
            val keyLine = Regex("""^(\s*)([A-Za-z0-9_.\-]+):(?:\s|$)""")
            file.readLines().forEachIndexed { i, line ->
                if (line.isBlank() || line.trimStart().startsWith("#")) return@forEachIndexed
                if (line.trimStart().startsWith("---")) { stack.clear(); return@forEachIndexed }
                val m = keyLine.find(line) ?: return@forEachIndexed
                val indent = m.groupValues[1].length
                while (stack.isNotEmpty() && stack.last().first >= indent) stack.removeAt(stack.size - 1)
                stack += indent to m.groupValues[2]
                out += (i + 1) to stack.joinToString(".") { it.second }
            }
            return out
        }

        val failures = mutableListOf<String>()
        // 실행 JAR 을 만드는 모듈만 본다 — bootJar 를 끈 라이브러리의 application.yml 은 호스트의 것에 가려 읽히지 않는다.
        subprojects.filter { it.plugins.hasPlugin("org.springframework.boot") && it.tasks.findByName("bootJar")?.enabled == true }
            .sortedBy { it.path }.forEach { app ->
            val ymls = app.file("src/main/resources").listFiles { f -> f.name.matches(Regex("""application.*\.ya?ml""")) }
                ?.sortedBy { it.name }.orEmpty()
            if (ymls.isEmpty()) return@forEach

            val bound = mutableSetOf<String>()
            var customDataSource = false
            projectDeps(app).forEach { p ->
                p.file("src/main/kotlin").walkTopDown().filter { it.isFile && it.extension == "kt" }.forEach { src ->
                    val text = src.readText()
                    boundProps.findAll(text).forEach { m ->
                        val (prefix, returnType, body) = m.destructured
                        if (returnType == "HikariDataSource" || body.contains("DataSourceBuilder.create()")) bound += prefix
                    }
                    if (dataSourceBean.containsMatchIn(text)) customDataSource = true
                }
            }
            // DataSource 빈이 하나라도 있으면 자동 구성(@ConditionalOnMissingBean)이 물러나 이 경로는 죽는다.
            if (!customDataSource) bound += "spring.datasource.hikari"

            ymls.forEach { yml ->
                flatten(yml).forEach { (line, key) ->
                    val leaf = key.substringAfterLast('.')
                    if (leaf.replace("-", "").lowercase() !in poolKeys) return@forEach
                    val parent = key.substringBeforeLast('.')
                    if (parent !in bound) {
                        val domain = parent.split('.').take(3).joinToString(".")
                        val near = bound.filter { it == domain || it.startsWith("$domain.") }.sorted()
                        failures += "${yml.relativeTo(rootProject.projectDir)}:$line: $key — 바인딩되지 않는 경로. " +
                            if (near.isEmpty()) "이 앱에 $domain 아래 풀 키를 받는 빈이 없다(DataSourceProperties 만 바인딩했거나 쓰지 않는 블록)"
                            else "이 풀의 경로: ${near.joinToString(", ")}"
                    }
                }
            }
        }

        if (failures.isNotEmpty()) {
            throw GradleException(
                failures.joinToString(
                    prefix = "풀 키 위치 위반 — 키가 무시되고 풀이 기본값(최대 10 · 유휴 최소 10)으로 뜬다:\n  ",
                    separator = "\n  ",
                    postfix = "\n\nDataSourceBuilder 로 만든 풀은 키를 master/replica 바로 아래에, " +
                        "DataSourceProperties 로 만든 풀은 `{prefix}.hikari` 를 HikariDataSource 빈에 바인딩하고 그 아래에 둘 것.",
                ),
            )
        }
    }
}

/** 생성물이 놓이는 자리. 커밋되며, 게이트가 재생성해 커밋본과 대조한다. */
val topologyShell = "scripts/ci/topology.sh"
val topologyProps = "gradle/topology.properties"

fun renderTopologyShell(pods: List<Pod>): String {
    val jvm = pods.filter { it.name != "agent-viewer" }.map { it.name }.sorted()
    val lines = StringBuilder()
    lines.append("# 생성물 — 손으로 고치지 않는다. ./gradlew generateTopology 가 만든다.\n")
    lines.append("# 원본은 settings.gradle.kts 의 :{x}:app 과 호스트 앱의 scanBasePackages 다.\n\n")
    lines.append("TOPOLOGY_ALL_JVM=\"${jvm.joinToString(" ")}\"\n\n")

    lines.append("# 변경 경로 → 재빌드할 파드\n")
    lines.append("topology_pod_for_path() {\n  case \"\$1\" in\n")
    pods.sortedBy { it.name }.forEach { pod ->
        val owned = (pod.domains + pod.name).distinct().sorted()
        val pattern = owned.joinToString("|") { "$it/*" }
        lines.append("    $pattern) echo \"${pod.name}\" ;;\n")
    }
    lines.append("  esac\n}\n\n")

    lines.append("# 파드 → 돌려야 할 테스트 태스크\n")
    lines.append("topology_test_tasks() {\n  case \"\$1\" in\n")
    pods.sortedBy { it.name }.forEach { pod ->
        val tasks = StringBuilder(":${pod.name}:app:test")
        // 폴드 호스트가 아닌 파드(search·auth·analytics)는 자기 :domain 을 갖는다 — 빼면 CI 가 안 돌린다
        if (rootProject.file("${pod.name}/domain/build.gradle.kts").isFile) tasks.append(" :${pod.name}:domain:test")
        pod.domains.forEach { d ->
            if (rootProject.file("$d/domain").isDirectory) tasks.append(" :$d:domain:test")
            if (rootProject.file("$d/feature").isDirectory) tasks.append(" :$d:feature:test")
        }
        lines.append("    ${pod.name}) echo \"$tasks\" ;;\n")
    }
    lines.append("  esac\n}\n")
    return lines.toString()
}

fun renderTopologyProps(pods: List<Pod>): String = buildString {
    append("# 생성물 — 손으로 고치지 않는다. ./gradlew generateTopology 가 만든다.\n")
    pods.sortedBy { it.name }.forEach { append("pod.${it.name}.mainClass=${it.mainClass}\n") }
    pods.sortedBy { it.name }.forEach { append("pod.${it.name}.domains=${it.domains.joinToString(",")}\n") }
}

val generateTopology by tasks.registering {
    group = "build"
    description = "폴드 배치 파생물을 소스에서 다시 만든다 (CI 스크립트 · jib 매핑)"
    doLast {
        val pods = TopologyModel.read(rootProject.projectDir)
        rootProject.file(topologyShell).apply { parentFile.mkdirs() }.writeText(renderTopologyShell(pods))
        rootProject.file(topologyProps).apply { parentFile.mkdirs() }.writeText(renderTopologyProps(pods))
        logger.lifecycle("토폴로지 생성: 파드 ${pods.size} — $topologyShell, $topologyProps")
    }
}

val verifyTopologyGenerated by tasks.registering {
    group = "verification"
    description = "생성물이 커밋본과 같은지 (doc-index.lock 과 같은 방식)"
    doLast {
        val pods = TopologyModel.read(rootProject.projectDir)
        val mismatched = mapOf(
            topologyShell to renderTopologyShell(pods),
            topologyProps to renderTopologyProps(pods),
        ).filter { (path, expected) ->
            val f = rootProject.file(path)
            !f.exists() || f.readText() != expected
        }.keys

        if (mismatched.isNotEmpty()) {
            throw GradleException(
                mismatched.joinToString(
                    prefix = "토폴로지 생성물이 소스와 다르다:\n  ",
                    separator = "\n  ",
                    postfix = "\n\n./gradlew generateTopology 로 다시 만들고 커밋할 것. " +
                        "이 파일들은 손으로 고치지 않는다.",
                ),
            )
        }
    }
}

/**
 * 테스트 규칙(docs/standards/test-rules.md)을 import 로 판정한다. 전에는 hns:validate 가 샘플을
 * 읽어 판정했는데, 아무것도 검사하지 않는 StringSpec 네 개가 그 사이로 남아 있었다.
 */
val verifyTestConventions by tasks.registering {
    group = "verification"
    description = "Kotest BehaviorSpec 만 · Mockito/JUnit 금지 · domain 테스트 Mock 금지"
    doLast {
        val failures = mutableListOf<String>()
        val otherSpecStyle = Regex("""^import\s+io\.kotest\.core\.spec\.style\.(\w+Spec)\s*$""", RegexOption.MULTILINE)
        val mockito = Regex("""^import\s+org\.mockito\.""", RegexOption.MULTILINE)
        val junitTest = Regex("""^import\s+org\.junit\.(jupiter\.api\.)?Test\s*$""", RegexOption.MULTILINE)
        val mockk = Regex("""^import\s+io\.mockk\.""", RegexOption.MULTILINE)

        subprojects.forEach { p ->
            val testDir = p.file("src/test/kotlin").takeIf(File::isDirectory) ?: return@forEach
            val isDomain = p.name == "domain"
            testDir.walkTopDown().filter { it.isFile && it.extension == "kt" }.forEach { src ->
                val text = src.readText()
                val rel = src.relativeTo(rootProject.projectDir)
                otherSpecStyle.findAll(text).map { it.groupValues[1] }.filter { it != "BehaviorSpec" }
                    .forEach { failures += "$rel: $it — BehaviorSpec 으로 쓸 것" }
                if (mockito.containsMatchIn(text)) failures += "$rel: Mockito — MockK 로 쓸 것"
                if (junitTest.containsMatchIn(text)) failures += "$rel: JUnit @Test — Kotest BehaviorSpec 으로 쓸 것"
                if (isDomain && mockk.containsMatchIn(text)) failures += "$rel: domain 테스트에 MockK — 순수 단위 테스트로 쓸 것"
            }
        }

        if (failures.isNotEmpty()) {
            throw GradleException(
                failures.joinToString(
                    prefix = "테스트 규칙 위반:\n  ",
                    separator = "\n  ",
                    postfix = "\n\n근거는 docs/standards/test-rules.md 이다.",
                ),
            )
        }
    }
}

/**
 * 공개 API 경로 버전 게이트 — 새 HTTP 매핑은 `/api/v1` 아래에 둔다.
 *
 * 경로에 버전을 붙이는 일은 그 자체가 호환을 깨는 변경이라, 이미 버전 없이 나간 경로는 고치지 않고
 * [unversionedApiPaths] 에 그대로 남긴다. 호환을 깨야 할 일이 생기면 그때 그 자원만 `/api/v1` 으로
 * 새로 열어 옛 경로와 함께 운영한다. 목록은 **경로 문자열 그대로**라 같은 접두어 아래에
 * 새 매핑 경로를 더해도(`/api/places/weather` 처럼) 여기서 막힌다.
 * 버전 없는 새 경로를 정말 열어야 하면 이 목록에 한 줄 더하며 이유를 남긴다.
 */
val unversionedApiPaths: Set<String> = setOf(
    "/api",                                         // agent-viewer — 개발 도구, 게이트웨이 밖
    "/api/auth", "/api/auth/roles",
    "/api/members", "/api/members/stats",
    "/api/gifticons", "/api/gifticons/share-groups", "/api/gifticons/push",
    "/api/search", "/api/search/unified", "/api/search/attractions",
    "/api/inventories", "/api/warehouses", "/api/fulfillments",
    "/api/places", "/api/places/regions", "/api/places/administrative-regions", "/api/places/attractions",
    "/api/places/air", "/api/places/weather", "/api/places/attractions/category-codes",
    "/api/places/administrative-regions/{code}/visitors",
    "/api/places/administrative-regions/{sidoCode}/visitor-ranking",
)

val verifyApiVersionPrefix by tasks.registering {
    group = "verification"
    description = "새 /api 매핑이 /api/v1 아래에 있는지 확인"
    doLast {
        val mapping = Regex(
            """@(?:[\w.]+\.)?(?:Request|Get|Post|Put|Patch|Delete)Mapping\(\s*(?:value\s*=\s*|path\s*=\s*)?(?:\[|arrayOf\()?\s*"(/api(?:/[^"]*)?)"""",
        )
        val failures = mutableListOf<String>()
        subprojects.forEach { p ->
            val srcDir = p.file("src/main/kotlin").takeIf(File::isDirectory) ?: return@forEach
            srcDir.walkTopDown().filter { it.isFile && it.extension == "kt" }.forEach { src ->
                mapping.findAll(src.readText()).map { it.groupValues[1] }
                    .filterNot { it == "/api/v1" || it.startsWith("/api/v1/") || it in unversionedApiPaths }
                    .forEach { failures += "${src.relativeTo(rootProject.projectDir)}: \"$it\" — /api/v1 아래에 둘 것" }
            }
        }
        if (failures.isNotEmpty()) {
            throw GradleException(
                failures.joinToString(
                    prefix = "API 경로 버전 위반:\n  ",
                    separator = "\n  ",
                    postfix = "\n\n기존 무버전 경로는 build.gradle.kts 의 unversionedApiPaths 에 있다. " +
                        "근거는 docs/standards/new-domain-checklist.md 의 노출 항목이다.",
                ),
            )
        }
    }
}

subprojects { plugins.withId("java") { tasks.named("check") { dependsOn(verifyApiVersionPrefix) } } }

/**
 * 구조 게이트 묶음. pre-push 훅과 CI 는 **이 태스크 하나만** 부른다 —
 * 개별 이름을 부르면 게이트를 새로 만들 때 호출부에 추가하는 걸 잊고,
 * `check` 에만 달린 채 아무 데서도 안 도는 상태가 된다 (2026-08-26 실제로 그랬다).
 */
val verifyArchitecture by tasks.registering {
    group = "verification"
    description = "레이어·배선·쿼터·검색 인덱스 계약 게이트를 한 번에"
    dependsOn(
        verifyLayerDependencies,
        verifyFlywayWiring,
        verifyExternalApiQuota,
        verifySearchIndexContract,
        verifyIndexShardDeclaration,
        verifyPodTopology,
        verifyTransactionQualifiers,
        verifyDataSourcePoolKeys,
        verifyTopologyGenerated,
        verifyTestConventions,
        verifyApiVersionPrefix,
    )
}
