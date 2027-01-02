package com.kgd.place.infrastructure.opensearch

import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import org.opensearch.client.json.JsonpDeserializer
import org.opensearch.client.opensearch.core.SearchResponse
import org.springframework.test.util.ReflectionTestUtils
import java.io.StringReader

class OpenSearchConfigTest : BehaviorSpec({
    Given("content 가 쓰는 검색 클라이언트") {
        val config = OpenSearchConfig().also { ReflectionTestUtils.setField(it, "opensearchUri", "http://localhost:9200") }
        val mapper = config.openSearchTransport().jsonpMapper()
        Then("문서가 들어 있는 검색 응답을 읽는다") {
            val json = """{"took":1,"timed_out":false,"_shards":{"total":1,"successful":1,"failed":0},"hits":{"hits":[
                {"_index":"poi","_id":"1","_source":{"id":"1","name":"카페","location":{"lat":37.5,"lon":127.0},"status":"ACTIVE"},"sort":["1"]}]}}"""
            val deserializer = SearchResponse.createSearchResponseDeserializer(JsonpDeserializer.of<PoiIndexDocument>(PoiIndexDocument::class.java))
            val response = mapper.jsonProvider().createParser(StringReader(json)).use { deserializer.deserialize(it, mapper) }
            response.hits().hits().single().source()!!.name shouldBe "카페"
        }
    }
})
