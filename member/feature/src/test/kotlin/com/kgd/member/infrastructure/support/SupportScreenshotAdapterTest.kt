package com.kgd.member.infrastructure.support

import io.kotest.assertions.throwables.shouldThrow
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe
import java.awt.image.BufferedImage
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.util.Base64
import javax.imageio.ImageIO

class SupportScreenshotAdapterTest : BehaviorSpec({
    val sanitizer = SupportScreenshotAdapter()
    fun encoded(format: String, width: Int = 2): ByteArray = ByteArrayOutputStream().also {
        ImageIO.write(BufferedImage(width, 2, BufferedImage.TYPE_INT_RGB), format, it)
    }.toByteArray()
    fun base64(bytes: ByteArray) = Base64.getEncoder().encodeToString(bytes)
    Given("an explicitly allowed screenshot") {
        Then("PNG and JPEG become readable metadata free RGB JPEGs") {
            for (extension in listOf("png", "jpg", "jpeg")) {
                val clean = sanitizer.sanitize(base64(encoded(if (extension == "png") "png" else "jpeg")), extension)
                clean.take(2) shouldBe listOf(255.toByte(), 216.toByte())
                ImageIO.read(ByteArrayInputStream(clean)).width shouldBe 2
            }
        }
        Then("invalid encodings, extensions, mismatches, excessive dimensions and bytes fail") {
            listOf("data:image/png;base64,AA==", "%%%", "YQ", "").forEach {
                shouldThrow<IllegalArgumentException> { sanitizer.sanitize(it, "png") }
            }
            shouldThrow<IllegalArgumentException> { sanitizer.sanitize(base64(encoded("png")), "jpg") }
            shouldThrow<IllegalArgumentException> { sanitizer.sanitize(base64(encoded("jpeg")), "png") }
            shouldThrow<IllegalArgumentException> { sanitizer.sanitize(base64(encoded("png")), "svg") }
            shouldThrow<IllegalArgumentException> { sanitizer.sanitize(base64(encoded("png", 2049)), "png") }
            shouldThrow<IllegalArgumentException> { sanitizer.sanitize(base64(ByteArray(640 * 1024 + 1)), "png") }
        }
        Then("PNG metadata is stripped and animation or unknown critical chunks are rejected") {
            fun chunk(kind: String, data: ByteArray): ByteArray {
                val body = kind.toByteArray() + data
                val crc = java.util.zip.CRC32().apply { update(body) }.value.toInt()
                return java.nio.ByteBuffer.allocate(data.size + 12).putInt(data.size).put(body).putInt(crc).array()
            }
            val png = encoded("png")
            fun inserted(kind: String, data: ByteArray) = png.copyOfRange(0, 33) + chunk(kind, data) + png.copyOfRange(33, png.size)
            val metadata = "private caption".toByteArray()
            val clean = sanitizer.sanitize(base64(inserted("zTXt", metadata)), "png")
            String(clean, Charsets.ISO_8859_1).contains("private caption") shouldBe false
            for (kind in listOf("acTL", "fcTL", "fdAT", "ABCD", "IHDR")) {
                shouldThrow<IllegalArgumentException> { sanitizer.sanitize(base64(inserted(kind, ByteArray(13))), "png") }
            }
            val jpeg = encoded("jpeg")
            val segment = byteArrayOf(255.toByte(), 254.toByte(), 0, (metadata.size + 2).toByte()) + metadata
            val cleanedJpeg = sanitizer.sanitize(base64(jpeg.copyOfRange(0, 2) + segment + jpeg.copyOfRange(2, jpeg.size)), "jpeg")
            String(cleanedJpeg, Charsets.ISO_8859_1).contains("private caption") shouldBe false
        }
        Then("trailing polyglots, truncated files and corrupt PNG CRC are rejected") {
            for (format in listOf("png", "jpeg")) {
                val bytes = encoded(format)
                shouldThrow<IllegalArgumentException> { sanitizer.sanitize(base64(bytes + "<script>".toByteArray()), format) }
                shouldThrow<IllegalArgumentException> { sanitizer.sanitize(base64(bytes.copyOf(bytes.size - 2)), format) }
            }
            val corrupt = encoded("png").also { it[29] = (it[29].toInt() xor 1).toByte() }
            shouldThrow<IllegalArgumentException> { sanitizer.sanitize(base64(corrupt), "png") }
        }
    }
})
