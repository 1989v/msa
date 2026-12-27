package com.kgd.place.infrastructure.client.turnstile

import com.fasterxml.jackson.annotation.JsonProperty
import com.kgd.common.quota.ExternalApiProvider
import com.kgd.common.quota.ExternalApiQuotaExceededException
import com.kgd.common.quota.ExternalApiQuotaGuards
import com.kgd.common.quota.ExternalApiQuotaLedger
import com.kgd.place.application.map.port.VisitorCheckPort
import io.github.oshai.kotlinlogging.KotlinLogging
import org.springframework.beans.factory.annotation.Autowired
import org.springframework.beans.factory.annotation.Value
import org.springframework.http.MediaType
import org.springframework.http.client.SimpleClientHttpRequestFactory
import org.springframework.stereotype.Component
import org.springframework.util.LinkedMultiValueMap
import org.springframework.web.client.RestClient
import java.time.Duration

/**
 * Cloudflare Turnstile 로 사람인지 확인한다. 통과 · 실패만 오고 점수는 없다.
 *
 * 확인하지 못하면 사람이 아닌 것으로 답한다 — 화면은 무료 지도를 띄운다.
 * 비밀 키가 없으면 확인을 켜지 않은 것이라 모두 통과시킨다. 그때도 월 상한(PaidMapProvider)은 그대로 걸린다.
 */
@Component
class TurnstileVisitorCheckAdapter(
    private val secret: String,
    verifyUrl: String,
    quotaLedger: ExternalApiQuotaLedger,
) : VisitorCheckPort {

    @Autowired
    constructor(@Value("\${place.turnstile.secret:}") secret: String, quotaLedger: ExternalApiQuotaLedger) :
        this(secret.trim(), VERIFY_URL, quotaLedger)

    private val log = KotlinLogging.logger {}
    private val client = RestClient.builder()
        .baseUrl(verifyUrl)
        .requestFactory(
            SimpleClientHttpRequestFactory().apply {
                setConnectTimeout(Duration.ofSeconds(1))
                setReadTimeout(Duration.ofSeconds(2))
            },
        )
        .requestInterceptor(ExternalApiQuotaGuards.interceptor(ExternalApiProvider.TURNSTILE, quotaLedger))
        .build()

    init {
        if (secret.isEmpty()) log.warn { "Turnstile 비밀 키가 없어 지도 요청이 사람인지 확인하지 않는다" }
    }

    override fun isPerson(token: String?): Boolean {
        if (secret.isEmpty()) return true
        if (token.isNullOrBlank() || token.length > TOKEN_MAX_LENGTH) return false
        return try {
            verify(token)
        } catch (_: ExternalApiQuotaExceededException) {
            // 막지 않고 확인을 건너뛴다. 막으면 가짜 값으로 하루 상한을 채워 모두의 유료 지도를 끌 수 있다
            true
        } catch (e: Exception) {
            log.warn(e) { "Turnstile 확인 실패 — 무료 지도로 답한다" }
            false
        }
    }

    /** 비밀 키가 틀리면 400 이라 예외로 나가고, 확인 값이 틀리면 200 에 이유가 실려 온다. */
    private fun verify(token: String): Boolean {
        val answer = client.post()
            .contentType(MediaType.APPLICATION_FORM_URLENCODED)
            .body(LinkedMultiValueMap(mapOf("secret" to listOf(secret), "response" to listOf(token))))
            .retrieve()
            .body(SiteverifyResponse::class.java)
        if (answer?.success == true) return true
        log.info { "사람으로 확인되지 않았다 — ${answer?.errorCodes}" }
        return false
    }

    private data class SiteverifyResponse(
        val success: Boolean = false,
        @param:JsonProperty("error-codes") val errorCodes: List<String> = emptyList(),
    )

    private companion object {
        const val VERIFY_URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"
        const val TOKEN_MAX_LENGTH = 2048
    }
}
