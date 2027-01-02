package com.kgd.ranking.infrastructure.persistence

import com.kgd.ranking.infrastructure.config.RankingDataSourceConfig
import com.kgd.ranking.infrastructure.config.CafeQueryConfig
import com.kgd.ranking.infrastructure.persistence.adapter.RankingAdminAdapter
import com.kgd.ranking.infrastructure.persistence.adapter.CafeDrinkRepositoryAdapter
import com.kgd.ranking.infrastructure.persistence.adapter.CafeStoreRepositoryAdapter
import com.kgd.ranking.application.cafe.port.CafeStoreRepositoryPort
import com.kgd.ranking.application.cafe.service.CafeStoreSyncService
import com.kgd.ranking.application.cafe.port.CafeStoreIndexPort
import com.kgd.ranking.application.cafe.port.CafeStoreLookupPort
import com.kgd.ranking.application.cafe.usecase.SyncCafeStoresUseCase
import com.kgd.ranking.application.admin.service.RankingAdminService
import com.kgd.ranking.application.admin.port.RankingAdminPort
import com.kgd.ranking.application.admin.dto.*
import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.domain.cafe.model.*
import io.kotest.assertions.throwables.shouldThrow
import java.time.Instant
import java.time.LocalDate
import java.util.UUID
import com.kgd.ranking.infrastructure.persistence.repository.RankingBoardJpaRepository
import com.kgd.ranking.infrastructure.persistence.repository.RankingSnapshotJpaRepository
import com.kgd.ranking.infrastructure.persistence.repository.RankingEntryJpaRepository
import com.kgd.ranking.infrastructure.persistence.repository.GasStationJpaRepository
import com.kgd.ranking.infrastructure.persistence.repository.GasStationPriceJpaRepository
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.extensions.spring.SpringExtension
import io.kotest.matchers.shouldBe
import org.springframework.beans.factory.annotation.Autowired
import org.springframework.beans.factory.annotation.Qualifier
import org.springframework.boot.autoconfigure.EnableAutoConfiguration
import org.springframework.boot.test.context.SpringBootTest
import org.springframework.context.annotation.Bean
import org.springframework.context.annotation.Import
import org.springframework.context.annotation.Primary
import org.springframework.test.context.DynamicPropertyRegistry
import org.springframework.test.context.DynamicPropertySource
import org.testcontainers.DockerClientFactory
import org.testcontainers.containers.MySQLContainer
import org.testcontainers.utility.DockerImageName
import javax.sql.DataSource

/**
 * ADR-0093 ②b — ranking 전용 스키마(`ranking_db`)와 JPA 엔티티가 일치하는지.
 *
 * 이 스키마는 이번에 새로 만든 것이라 운영 데이터가 아직 없다(오피넷 키 대기). 데이터가
 * 들어오고 나서 타입이 어긋난 걸 알면 늦다 — 비어 있는 지금이 맞춰 둘 때다.
 *
 * 컨텍스트가 뜬다 = Flyway 가 `rankingdb/migration` 을 적용했고 `validate` 가 통과했다는 뜻이다.
 * Docker 부재 시 skip.
 */
private val dockerAvailable: Boolean =
    runCatching { DockerClientFactory.instance().isDockerAvailable }.getOrDefault(false)

@Suppress("unused")
fun isRankingDockerAvailable(): Boolean = dockerAvailable

@SpringBootTest(
    classes = [RankingSchemaIntegrationSpec.Ctx::class],
    properties = [
        "spring.main.web-application-type=none",
        "spring.flyway.enabled=false",
        "ranking.flyway.enabled=true",
        "spring.jpa.hibernate.ddl-auto=validate",
    ],
)
@io.kotest.core.annotation.EnabledIf(RankingDockerCondition::class)
class RankingSchemaIntegrationSpec(
    @Autowired private val r0: RankingBoardJpaRepository,
    @Autowired private val r1: RankingSnapshotJpaRepository,
    @Autowired private val r2: RankingEntryJpaRepository,
    @Autowired private val r3: GasStationJpaRepository,
    @Autowired private val r4: GasStationPriceJpaRepository,
    @Autowired private val admin: RankingAdminService,
    @Autowired private val adminStore: RankingAdminPort,
    @Autowired private val publicQuery: com.kgd.ranking.infrastructure.persistence.repository.CafeDrinkQueryRepository,
    @Autowired private val cafeStores: CafeStoreRepositoryPort,
    @Autowired private val syncStores: SyncCafeStoresUseCase,
    @Autowired @Qualifier("rankingDataSource") private val rankingDs: DataSource,
) : BehaviorSpec({

    Given("MySQL 실제 column collation과 자연키 문자열이 다를 때") {
        Then("대소문자와 Unicode 동등 alias는 삭제 전에 거절해 원천/투영/교정/세대가 유지된다") {
            val row = CafeDrinkUpsertItem("collation-brand", "Brand", "Café", caffeineStatus = CaffeineStatus.DISCLOSED, rawNutrition = mapOf("원문" to "보존"), sourceUrl = "https://official.example/menu", checkedAt = LocalDate.of(2026, 10, 20))
            admin.sync(CafeDrinkBulkRequest(listOf(row)))
            val key = CafeDrinkKey.of(row.toDomain())
            val generation = adminStore.brands().single { it.brandSlug == row.brandSlug }.generation
            admin.correct(key, CorrectionRequest(UUID.randomUUID().toString(), 0, generation, mapOf("drinkGroup" to FieldChange("SET", "티")), "대조", row.sourceUrl, row.checkedAt), 27)
            publicQuery.find(CafeDrinkKey.of(row.copy(menuName = "Cafe").toDomain())) shouldBe null
            publicQuery.find(key)!!.drinkGroup shouldBe "티"
            val sourceBefore = adminStore.sourceDrinks(); val correctionBefore = adminStore.corrections(); val brandsBefore = adminStore.brands()
            listOf(row.copy(brandSlug = "COLLATION-BRAND"), row.copy(menuName = "Cafe"), row.copy(menuName = "Cafe\u0301")).forEach { alias ->
                shouldThrow<IllegalArgumentException> { admin.sync(CafeDrinkBulkRequest(listOf(alias))) }
                adminStore.sourceDrinks() shouldBe sourceBefore
                adminStore.corrections() shouldBe correctionBefore
                adminStore.brands() shouldBe brandsBefore
            }
            shouldThrow<IllegalArgumentException> { admin.sync(CafeDrinkBulkRequest(listOf(row.copy(brandSlug = "new"), row.copy(brandSlug = "new", menuName = "Cafe")))) }
            admin.read("cafe/drinks/$key", emptyMap()).let { it as Map<*, *> }["effective"].let { it as CafeDrinkResponse }.drinkGroup shouldBe "티"
            // No live Café remains; its retained full natural key still reserves its spelling.
            admin.sync(CafeDrinkBulkRequest(listOf(row.copy(menuName = "Replacement"))))
            val orphanSource = adminStore.sourceDrinks(); val orphanCorrections = adminStore.corrections(); val orphanBrands = adminStore.brands()
            listOf(row.copy(menuName = "Cafe"), row.copy(menuName = "Cafe\u0301", temperature = "", sizeLabel = "")).forEach { alias ->
                shouldThrow<IllegalArgumentException> { admin.sync(CafeDrinkBulkRequest(listOf(alias))) }
                adminStore.sourceDrinks() shouldBe orphanSource
                adminStore.corrections() shouldBe orphanCorrections
                adminStore.brands() shouldBe orphanBrands
                publicQuery.find(key) shouldBe null
            }
            admin.sync(CafeDrinkBulkRequest(listOf(row.copy(temperature = "", sizeLabel = ""))))
            publicQuery.find(key)!!.menuName shouldBe row.menuName
            adminStore.corrections().single { it.drinkKey == key }.fields.getValue("drinkGroup").reason shouldBe "KEY_REAPPEARED"
        }
    }
    Given("전국 카페 매장 전체 교체") {
        fun store(key: String, name: String = "스타벅스") = CafeStoreRecord(key, "starbucks", "스타벅스", name, null, "서울", 37.5, 127.0, "1168000000", "CONFIRMED", mapOf("sourceExtra" to "unchanged"))
        fun snapshot(version: String, keys: List<String>, seconds: Long, name: String = "스타벅스", sourceAsOf: LocalDate? = null) = CafeStoreSnapshot(version, true, sourceAsOf, Instant.parse("2026-10-20T00:00:00Z").plusSeconds(seconds), "v1", keys.map { store(it, name) }, sourceTotal = 100, receivedTotal = 100)
        fun <T> read(sql: String, map: (java.sql.ResultSet) -> T): List<T> = rankingDs.connection.use { c -> c.createStatement().use { s -> s.executeQuery(sql).use { rs -> buildList { while (rs.next()) add(map(rs)) } } } }
        fun missing(key: String) = read("select missing_rounds from cafe_store where store_key = '$key'") { it.getInt(1) }.single()
        // 쓰기를 나누는 단위(1,000건)를 넘겨 여러 묶음에 걸친 저장을 본다.
        val keys = (1..2300).map { "k%05d".format(it) }
        val gone = keys.last()

        Then("빠진 매장은 한 번까지 남고 두 번째에 숨으며, 같은 판을 다시 보내도 횟수가 늘지 않는다") {
            syncStores.sync(snapshot("one", keys, 0)) shouldBe keys.size
            syncStores.sync(snapshot("two", keys - gone, 60, name = "이름 바뀜"))
            missing(gone) shouldBe 1
            read("select count(*) from cafe_store where store_name = '이름 바뀜' and missing_rounds = 0") { it.getInt(1) }.single() shouldBe keys.size - 1
            syncStores.sync(snapshot("two", keys - gone, 60)) shouldBe 0
            missing(gone) shouldBe 1
            cafeStores.storeCounts() shouldBe mapOf("starbucks" to keys.size.toLong())
            syncStores.sync(snapshot("three", keys - gone, 120, sourceAsOf = LocalDate.parse("2026-10-01")))
            missing(gone) shouldBe 2
            cafeStores.metadata()!!.sourceAsOf shouldBe LocalDate.parse("2026-10-01")
            read("select json_unquote(json_extract(raw_json, '$.sourceExtra')) from cafe_store limit 1") { it.getString(1) }.single() shouldBe "unchanged"
        }
        Then("색인에 올릴 매장을 나눠 읽으면 숨은 매장만 빼고 겹침 없이 모두 나온다") {
            val pages = generateSequence(cafeStores.visibleAfter("", 700)) { cafeStores.visibleAfter(it.last().storeKey, 700) }.takeWhile { it.isNotEmpty() }.toList()
            pages.map { it.size } shouldBe listOf(700, 700, 700, 199)
            pages.flatten().map { it.storeKey } shouldBe keys - gone
        }
        Then("급격히 줄거나 늘거나 더 오래된 판은 거절하고 아무것도 쓰지 않는다") {
            val before = read("select count(*), sum(missing_rounds) from cafe_store") { it.getInt(1) to it.getInt(2) }
            listOf(snapshot("shrunk", keys.take(10), 180), snapshot("old", keys, -60), snapshot("exploded", keys + (1..2000).map { "x$it" }, 180)).forEach {
                shouldThrow<IllegalArgumentException> { syncStores.sync(it) }
            }
            read("select count(*), sum(missing_rounds) from cafe_store") { it.getInt(1) to it.getInt(2) } shouldBe before
            cafeStores.metadata()!!.version shouldBe "three"
        }
        Then("다시 나타난 매장은 누락 횟수가 0으로 돌아간다") {
            syncStores.sync(snapshot("four", keys, 240))
            missing(gone) shouldBe 0
        }
    }
    Given("ranking 전용 Flyway 가 적용된 ranking_db") {
        Then("엔티티 매핑이 마이그레이션 스키마와 일치하고 쿼리가 실행된다")
            .config(enabledIf = { dockerAvailable }) {
                // count() 는 엔티티마다 실제 SQL 을 MySQL 로 보낸다 — 컬럼이 어긋나면
                // validate 에서 컨텍스트가 아예 안 뜨고, 뜬 뒤에도 매핑이 틀리면 여기서 터진다.
                listOf(r0, r1, r2, r3, r4).map { it.count() }.size shouldBe 5
            }
    }
}) {

    override fun extensions() = listOf(SpringExtension)

    @EnableAutoConfiguration
    @Import(RankingDataSourceConfig::class, CafeQueryConfig::class, com.kgd.ranking.infrastructure.persistence.repository.CafeDrinkQueryRepository::class, CafeStoreRepositoryAdapter::class, CafeStoreSyncService::class, RankingAdminAdapter::class, CafeDrinkRepositoryAdapter::class, RankingAdminService::class)
    open class Ctx {
        @Bean
        @Primary
        open fun primaryDataSource(@Qualifier("rankingDataSource") ds: DataSource): DataSource = ds
        // 이 검사는 MySQL 저장만 본다. 색인과 캐시는 부르지 않는다.
        @Bean
        open fun cafeStoreIndex(): CafeStoreIndexPort = io.mockk.mockk()
        @Bean
        open fun cafeStoreLookup(): CafeStoreLookupPort = io.mockk.mockk()
    }

    companion object {
        @JvmStatic
        private val mysql: MySQLContainer<*>? = if (dockerAvailable) {
            MySQLContainer(DockerImageName.parse("mysql:8.0.33"))
                .withDatabaseName("ranking_db")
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
            registry.add("spring.datasource.ranking.url") { container.jdbcUrl }
            registry.add("spring.datasource.ranking.username") { container.username }
            registry.add("spring.datasource.ranking.password") { container.password }
            registry.add("spring.datasource.ranking.driver-class-name") { "com.mysql.cj.jdbc.Driver" }
        }
    }
}

/** Kotest must skip before Spring bootstraps; JUnit conditions do not gate BehaviorSpec. */
class RankingDockerCondition : io.kotest.core.annotation.EnabledCondition {
    override fun enabled(kclass: kotlin.reflect.KClass<out io.kotest.core.spec.Spec>): Boolean = dockerAvailable
}
