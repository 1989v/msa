package com.kgd.place.infrastructure.cache

import org.springframework.core.io.support.PathMatchingResourcePatternResolver
import org.springframework.data.redis.serializer.RedisSerializer
import java.io.ByteArrayOutputStream
import java.nio.ByteBuffer
import java.util.zip.CRC32
import java.util.zip.GZIPInputStream
import java.util.zip.GZIPOutputStream

/**
 * 시장 화면 본문을 압축해 담는다. 큰 시장은 본문이 2 MB 이고 압축하면 15분의 1이다.
 *
 * 앞 8바이트는 본문을 만든 코드의 [version] 이다. 다르면 없는 값으로 읽는다. 응답 모양이나 사전을 고쳐 배포했을 때
 * 앞서 담아 둔 본문이 만료될 때까지 계속 나가는 것을 막는다.
 */
internal class MarketPageSerializer(private val version: Long = codeVersion) : RedisSerializer<ByteArray> {
    override fun serialize(value: ByteArray?): ByteArray = ByteArrayOutputStream().also { out ->
        out.write(ByteBuffer.allocate(Long.SIZE_BYTES).putLong(version).array())
        GZIPOutputStream(out).use { it.write(requireNotNull(value)) }
    }.toByteArray()

    override fun deserialize(bytes: ByteArray?): ByteArray? {
        if (bytes == null || bytes.size <= Long.SIZE_BYTES || ByteBuffer.wrap(bytes).getLong() != version) return null
        return GZIPInputStream(bytes.inputStream(Long.SIZE_BYTES, bytes.size - Long.SIZE_BYTES)).use { it.readBytes() }
    }

    companion object {
        /** 시장 코드(도메인 · 조회 · 응답)와 사전 파일의 내용이 바뀌면 달라진다. */
        val codeVersion: Long by lazy {
            val resolver = PathMatchingResourcePatternResolver()
            val crc = CRC32()
            listOf("classpath*:com/kgd/place/**/market/**/*.class", "classpath*:market/*.csv")
                .flatMap { pattern -> resolver.getResources(pattern).toList().also { check(it.isNotEmpty()) { pattern } } }
                .sortedBy { it.url.path.substringAfterLast("com/kgd/") }
                .forEach { resource -> resource.inputStream.use { crc.update(it.readBytes()) } }
            crc.value
        }
    }
}
