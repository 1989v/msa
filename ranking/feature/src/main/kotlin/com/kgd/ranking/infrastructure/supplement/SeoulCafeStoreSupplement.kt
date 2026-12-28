package com.kgd.ranking.infrastructure.supplement

import com.kgd.ranking.application.cafe.dto.*
import com.kgd.ranking.application.cafe.port.CafeStoreSupplementPort
import io.github.oshai.kotlinlogging.KotlinLogging
import org.springframework.core.io.ClassPathResource
import org.springframework.stereotype.Component
import tools.jackson.databind.ObjectMapper
import java.io.ByteArrayInputStream
import java.security.MessageDigest
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneOffset
import java.time.temporal.ChronoUnit
import java.util.zip.GZIPInputStream
import kotlin.math.floor

/** Packed UTF-8 + primitive spatial index, with DTOs allocated only for the requested local cells. */
@Component
class SeoulCafeStoreSupplement(mapper: ObjectMapper) : CafeStoreSupplementPort {
    private val log = KotlinLogging.logger {}
    private val index: PackedSeoulCafeIndex? = sequenceOf(false, true).mapNotNull { previous ->
        val path = "ranking/cafe/seoul-licenses.jsonl${if (previous) ".previous" else ""}.gz"
        val resource = ClassPathResource(path)
        if (!resource.exists()) null else try {
            resource.inputStream.use { PackedSeoulCafeIndex.read(it.readNBytes(2 * 1024 * 1024 + 1), mapper, previous = previous) }
        } catch (_: Exception) {
            log.warn { "Seoul cafe supplement rejected; retaining validated fallback or SOHO baseline" }
            null
        }
    }.firstOrNull()
    override fun source() = index?.source()
    override fun candidates(minLat: Double, maxLat: Double, minLng: Double, maxLng: Double, limit: Int) = index?.candidates(minLat, maxLat, minLng, maxLng, limit).orEmpty()
}

class PackedSeoulCafeIndex private constructor(
    private val payload: ByteArray, private val offsets: IntArray,
    private val latitudes: DoubleArray, private val longitudes: DoubleArray,
    private val cells: Map<Int, IntArray>, private val metadata: CafeStoreSupplementSource,
    private val mapper: ObjectMapper,
) {
    val recordCount: Int get() = latitudes.size
    val cellCount: Int get() = cells.size
    /** Exact retained primitive payload, excluding the small cell-map/header object overhead. */
    val retainedPrimitiveBytes: Long get() = payload.size.toLong() + offsets.size * 4L + latitudes.size * 8L + longitudes.size * 8L + cells.values.sumOf { it.size * 4L }
    fun source(now: Instant = Instant.now()): CafeStoreSupplementSource = metadata.copy(state = when {
        ChronoUnit.DAYS.between(metadata.sourceAsOf, now.atZone(ZoneOffset.UTC).toLocalDate()) > 90 -> "EXPIRED"
        metadata.state == "PREVIOUS_VALID" -> "PREVIOUS_VALID"
        else -> "CURRENT"
    })
    fun candidates(minLat: Double, maxLat: Double, minLng: Double, maxLng: Double, limit: Int, now: Instant = Instant.now()): List<CafeStoreRecord> {
        if (limit <= 0 || minLat > 37.72 || maxLat < 37.4 || minLng > 127.2 || maxLng < 126.75) return emptyList()
        val result = ArrayList<CafeStoreRecord>()
        val provenance = source(now)
        if (provenance.state == "EXPIRED") return emptyList()
        for (latCell in cell(maxOf(minLat, 37.4))..cell(minOf(maxLat, 37.72))) for (lngCell in cell(maxOf(minLng, 126.75))..cell(minOf(maxLng, 127.2))) {
            val indices = cells[latCell * 100000 + lngCell] ?: continue
            for (index in indices) {
                if (latitudes[index] !in minLat..maxLat || longitudes[index] !in minLng..maxLng) continue
                val row = mapper.readTree(payload.copyOfRange(offsets[index], offsets[index + 1] - 1))
                val key = row.get(0).asText(); val brand = row.get(1).asText()
                result += CafeStoreRecord("SEOUL-FOOD-$key", brand, BRAND_NAMES.getValue(brand), row.get(2).asText(), null,
                    row.get(3).asText(), latitudes[index], longitudes[index], row.get(6).asText(), "CONFIRMED",
                    mapOf("licenseUpdatedAt" to row.get(7).asText()), supplementSource = provenance, sourceRecordKey = key)
                if (result.size >= limit) return result
            }
        }
        return result
    }
    companion object {
        private fun cell(value: Double) = floor(value / 0.01).toInt()
        private val BRAND_NAMES = mapOf("starbucks" to "스타벅스", "twosome" to "투썸플레이스", "ediya" to "이디야", "mega" to "메가MGC커피", "compose" to "컴포즈커피", "paik" to "빽다방", "theventi" to "더벤티", "dunkin" to "던킨", "parisbaguette" to "파리바게뜨", "gongcha" to "공차", "paulbassett" to "폴바셋", "hollys" to "할리스", "pascucci" to "파스쿠찌", "uzi" to "우지커피", "mammoth" to "매머드커피", "mammothexpress" to "매머드익스프레스", "coffeebean" to "커피빈", "dalkomm" to "달콤커피", "coffeebanhada" to "커피에반하다", "yogerpresso" to "요거프레소", "coffeebay" to "커피베이", "banapresso" to "바나프레소", "coffeenine" to "커피나인", "tenpercent" to "텐퍼센트커피", "tomntoms" to "탐앤탐스", "customcoffee" to "커스텀커피", "touslesjours" to "뚜레쥬르", "coffeeni" to "커피니", "baekeok" to "백억커피", "angelinus" to "엔제리너스", "hasamdong" to "하삼동커피", "theliter" to "더리터", "palgongtea" to "팔공티", "droptop" to "드롭탑", "blushaak" to "블루샥", "cafegate" to "카페게이트", "dessert39" to "디저트39", "caffetiamo" to "카페띠아모", "caffebene" to "카페베네")
        fun read(compressed: ByteArray, mapper: ObjectMapper, now: Instant = Instant.now(), previous: Boolean = false): PackedSeoulCafeIndex {
            require(compressed.size <= 2 * 1024 * 1024)
            val payload = GZIPInputStream(ByteArrayInputStream(compressed)).use { it.readNBytes(8 * 1024 * 1024 + 1) }
            require(payload.size <= 8 * 1024 * 1024 && payload.lastOrNull() == '\n'.code.toByte())
            val headerEnd = payload.indexOf('\n'.code.toByte()); require(headerEnd in 1..16384)
            val header = mapper.readTree(payload.copyOfRange(0, headerEnd))
            require(header.get("format").asText() == "seoul-cafe-license-v1" && header.get("complete").asBoolean())
            require(header.get("sourceId").asText() == "seoul-food-license" && header.get("sourceUrl").asText() == "https://data.seoul.go.kr/dataList/OA-23059/S/1/datasetView.do")
            val count = header.get("eligibleRecords").asInt(); require(count in 1..12000 && header.get("districts").asInt() == 25)
            val published = LocalDate.parse(header.get("sourceAsOf").asText()); val fetched = Instant.parse(header.get("fetchedAt").asText())
            require(published <= now.atZone(ZoneOffset.UTC).toLocalDate() && published <= fetched.atZone(ZoneOffset.UTC).toLocalDate() && fetched <= now.plusSeconds(300))
            require(header.get("sourceRows").asInt() >= count && header.get("sourceSha256").asText().matches(Regex("[a-f0-9]{64}")))
            val hash = MessageDigest.getInstance("SHA-256").apply { update(payload, headerEnd + 1, payload.size - headerEnd - 1) }.digest().joinToString("") { "%02x".format(it) }
            require(hash == header.get("recordsSha256").asText())
            val offsets = IntArray(count + 1); val lat = DoubleArray(count); val lng = DoubleArray(count)
            val grouped = mutableMapOf<Int, MutableList<Int>>(); val seen = HashSet<String>()
            var index = 0; var start = headerEnd + 1
            for (end in start until payload.size) if (payload[end] == '\n'.code.toByte()) {
                require(index < count)
                val row = mapper.readTree(payload.copyOfRange(start, end)); require(row.isArray && row.size() == 8)
                require(seen.add(row.get(0).asText()) && row.get(0).asText().length in 1..100 && row.get(1).asText() in BRAND_NAMES)
                require(row.get(2).asText().isNotBlank() && row.get(3).asText().startsWith("서울"))
                val latitude = row.get(4).asDouble(); val longitude = row.get(5).asDouble()
                require(latitude in 37.4..37.72 && longitude in 126.75..127.2 && row.get(6).asText().matches(Regex("11[0-9]{8}")))
                offsets[index] = start; lat[index] = latitude; lng[index] = longitude
                grouped.getOrPut(cell(latitude) * 100000 + cell(longitude)) { mutableListOf() }.add(index)
                index++; start = end + 1
            }
            require(index == count); offsets[count] = payload.size
            val metadata = CafeStoreSupplementSource("seoul-food-license", header.get("sourceLabel").asText(), header.get("sourceUrl").asText(), published, fetched, count, header.get("sourceRows").asInt(), 25, if (previous) "PREVIOUS_VALID" else "CURRENT")
            return PackedSeoulCafeIndex(payload, offsets, lat, lng, grouped.mapValues { it.value.toIntArray() }, metadata, mapper)
        }
    }
}
