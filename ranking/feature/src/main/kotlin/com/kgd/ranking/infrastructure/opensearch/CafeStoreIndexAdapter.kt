package com.kgd.ranking.infrastructure.opensearch

import com.kgd.ranking.application.cafe.dto.CafeStoreRecord
import com.kgd.ranking.application.cafe.port.CafeStoreIndexPort
import io.github.oshai.kotlinlogging.KotlinLogging
import org.opensearch.client.opensearch.OpenSearchClient
import org.opensearch.client.opensearch._types.OpenSearchException
import org.opensearch.client.opensearch.core.bulk.BulkOperation
import org.opensearch.client.opensearch.generic.Requests
import org.springframework.stereotype.Component
import java.time.LocalDateTime
import java.time.format.DateTimeFormatter

@Component
class CafeStoreIndexAdapter(private val client: OpenSearchClient) : CafeStoreIndexPort {
    private val log = KotlinLogging.logger {}

    override fun rebuild(pages: Sequence<List<CafeStoreRecord>>): Int {
        val newIndex = "${ALIAS}_${LocalDateTime.now().format(TIMESTAMP)}"
        create(newIndex)
        val sent = try {
            pages.sumOf { page -> write(newIndex, page) }.also { verify(newIndex, it) }
        } catch (e: Exception) {
            runCatching { client.indices().delete { it.index(newIndex) } }
                .onFailure { log.warn(it) { "만들다 만 카페 매장 색인을 지우지 못함: $newIndex" } }
            throw e
        }
        switchTo(newIndex)
        log.info { "카페 매장 색인 교체: $newIndex, $sent 건" }
        return sent
    }

    /** 정의를 원문 그대로 보낸다. 타입 객체로 바꿔 보내면 클라이언트가 모르는 설정이 말없이 빠진다. */
    private fun create(index: String) {
        val definition = requireNotNull(javaClass.getResourceAsStream(DEFINITION)) { "색인 정의 없음: $DEFINITION" }
            .use { it.readBytes().toString(Charsets.UTF_8) }
        client.generic().execute(Requests.builder().method("PUT").endpoint("/$index").json(definition).build()).use { response ->
            check(response.status in 200..299) { "카페 매장 색인 생성 실패: $index, ${response.status}" }
        }
    }

    private fun write(index: String, page: List<CafeStoreRecord>): Int {
        val operations = page.map { store ->
            BulkOperation.of { op -> op.index { it.index(index).id(store.storeKey).document(CafeStoreDocument.of(store)) } }
        }
        val response = client.bulk { it.operations(operations) }
        check(!response.errors()) {
            val failed = response.items().mapNotNull { it.error() }
            "카페 매장 색인 쓰기 실패 ${failed.size}/${page.size}건: ${failed.firstOrNull()?.reason()}"
        }
        return page.size
    }

    private fun verify(index: String, sent: Int) {
        client.indices().refresh { it.index(index) }
        val stored = client.count { it.index(index) }.count()
        check(sent > 0 && stored == sent.toLong()) { "카페 매장 색인 건수가 다름: 보낸 것 $sent, 담긴 것 $stored" }
    }

    private fun switchTo(newIndex: String) {
        val current = aliased()
        client.indices().updateAliases { request ->
            current.forEach { old -> request.actions { a -> a.remove { it.index(old).alias(ALIAS) } } }
            request.actions { a -> a.add { it.index(newIndex).alias(ALIAS) } }
        }
        // 바로 앞 색인 하나는 되돌릴 때를 위해 남긴다.
        client.indices().get { it.index("${ALIAS}_*") }.result().keys
            .filter { it < newIndex }.sortedDescending().drop(1)
            .forEach { old -> client.indices().delete { it.index(old) } }
    }

    private fun aliased(): Set<String> = try {
        client.indices().getAlias { it.name(ALIAS) }.result().keys
    } catch (e: OpenSearchException) {
        if (e.status() == 404) emptySet() else throw e
    }

    companion object {
        const val ALIAS = "cafe-stores"
        private const val DEFINITION = "/opensearch/cafe-stores-index.json"
        private val TIMESTAMP = DateTimeFormatter.ofPattern("yyyyMMddHHmmss")
    }
}
