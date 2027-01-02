package com.kgd.ranking.infrastructure.opensearch

import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.application.cafe.port.CafeStoreLookupPort
import com.kgd.ranking.application.cafe.port.CafeStoreRepositoryPort
import io.github.oshai.kotlinlogging.KotlinLogging
import org.opensearch.client.opensearch.OpenSearchClient
import org.opensearch.client.opensearch._types.SortOrder
import org.springframework.data.redis.core.StringRedisTemplate
import org.springframework.stereotype.Component
import tools.jackson.core.type.TypeReference
import tools.jackson.databind.ObjectMapper
import java.time.Duration

/**
 * 매장 위치는 검색 색인에서, 나머지는 Redis 에서 읽는다. Redis 에 없으면 저장소에서 읽어 채운다.
 * 수집 배치가 색인을 바꾼 뒤 [refresh] 로 비우므로 만료 시간은 비우기를 놓쳤을 때의 상한이다.
 */
@Component
class CafeStoreLookupAdapter(
    private val stores: CafeStoreRepositoryPort,
    private val client: OpenSearchClient,
    private val redis: StringRedisTemplate,
    private val mapper: ObjectMapper,
) : CafeStoreLookupPort {
    private val log = KotlinLogging.logger {}

    override fun metadata(): CafeSnapshotMeta? = cached(META, object : TypeReference<CafeSnapshotMeta>() {}) { stores.metadata() }
    override fun areas(parent: String?) = allAreas().filter { it.parentCode == parent }.sortedBy { it.code }
    override fun area(code: String) = allAreas().firstOrNull { it.code == code }
    override fun storeCounts(): Map<String, Long> =
        cached(COUNTS, object : TypeReference<Map<String, Long>>() {}) { stores.storeCounts().ifEmpty { null } }.orEmpty()

    override fun candidates(minLat: Double, maxLat: Double, minLng: Double, maxLng: Double, limit: Int): List<CafeStoreRecord> =
        client.search({ request ->
            request.index(CafeStoreIndexAdapter.ALIAS).size(limit)
                .query { q ->
                    q.geoBoundingBox { box ->
                        box.field("location").boundingBox { b ->
                            b.coords { it.top(maxLat).bottom(minLat).left(minLng).right(maxLng) }
                        }
                    }
                }
                .sort { s -> s.field { it.field("storeKey").order(SortOrder.Asc) } }
        }, CafeStoreDocument::class.java).hits().hits().mapNotNull { it.source()?.toRecord() }

    override fun refresh() {
        redis.delete(listOf(META, AREAS, COUNTS))
    }

    private fun allAreas(): List<CafeArea> =
        cached(AREAS, object : TypeReference<List<CafeArea>>() {}) { stores.areas().ifEmpty { null } }.orEmpty()

    /** Redis 가 답하지 않아도 조회는 저장소로 내려가 계속된다. 빈 값은 담지 않아 첫 수집 직후 바로 보인다. */
    private fun <T : Any> cached(key: String, type: TypeReference<T>, load: () -> T?): T? {
        runCatching { redis.opsForValue().get(key)?.let { mapper.readValue(it, type) } }
            .onFailure { log.warn(it) { "카페 매장 캐시 읽기 실패: $key" } }
            .getOrNull()?.let { return it }
        return load()?.also { value ->
            runCatching { redis.opsForValue().set(key, mapper.writeValueAsString(value), TTL) }
                .onFailure { log.warn(it) { "카페 매장 캐시 쓰기 실패: $key" } }
        }
    }

    private companion object {
        const val META = "ranking:cafe-stores:v1:meta"
        const val AREAS = "ranking:cafe-stores:v1:areas"
        const val COUNTS = "ranking:cafe-stores:v1:counts"
        val TTL: Duration = Duration.ofDays(1)
    }
}
