package com.kgd.member.infrastructure.support

import com.kgd.member.application.support.port.SupportScreenshotPort
import org.springframework.stereotype.Component
import java.awt.Color
import java.awt.image.BufferedImage
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.util.Base64
import javax.imageio.ImageIO
import javax.imageio.stream.MemoryCacheImageInputStream
import javax.imageio.stream.MemoryCacheImageOutputStream

@Component
class SupportScreenshotAdapter : SupportScreenshotPort {
    private val decodes = java.util.concurrent.Semaphore(1)

    override fun sanitize(base64: String, extension: String): ByteArray {
        require(decodes.tryAcquire()) { "Screenshot processing is busy" }
        try { return sanitizeImage(base64, extension) } finally { decodes.release() }
    }

    private fun sanitizeImage(base64: String, extension: String): ByteArray {
        require(extension in setOf("png", "jpg", "jpeg")) { "Invalid screenshot extension" }
        require(base64.length <= 4 * ((640 * 1024 + 2) / 3)) { "Screenshot too large" }
        require(base64.matches(Regex("[A-Za-z0-9+/]+={0,2}"))) { "Invalid screenshot encoding" }
        val bytes = Base64.getDecoder().decode(base64)
        require(bytes.size in 1..640 * 1024 && Base64.getEncoder().encodeToString(bytes) == base64) { "Invalid screenshot encoding" }
        val stripped = if (extension == "png") validatePng(bytes) else validateJpeg(bytes)
        MemoryCacheImageInputStream(ByteArrayInputStream(stripped)).use { input ->
            val readers = ImageIO.getImageReaders(input)
            require(readers.hasNext()) { "Invalid screenshot" }
            val reader = readers.next()
            try {
                require(reader.formatName.lowercase() == if (extension == "png") "png" else "jpeg") { "Invalid screenshot type" }
                reader.addIIOReadWarningListener { _, _ -> throw IllegalArgumentException("Invalid screenshot") }
                reader.setInput(input, true, true)
                val width = reader.getWidth(0)
                val height = reader.getHeight(0)
                require(width in 1..2048 && height in 1..2048) { "Invalid screenshot dimensions" }
                val decoded = reader.read(0) ?: throw IllegalArgumentException("Invalid screenshot")
                val rgb = BufferedImage(width, height, BufferedImage.TYPE_INT_RGB)
                rgb.createGraphics().let { graphics ->
                    try {
                        graphics.color = Color.WHITE
                        graphics.fillRect(0, 0, width, height)
                        graphics.drawImage(decoded, 0, 0, null)
                    } finally { graphics.dispose() }
                }
                val output = ByteArrayOutputStream()
                MemoryCacheImageOutputStream(output).use { stream ->
                    val writer = ImageIO.getImageWritersByFormatName("jpeg").next()
                    try {
                        writer.output = stream
                        writer.write(null, javax.imageio.IIOImage(rgb, null, null), writer.defaultWriteParam)
                        stream.flush()
                    } finally { writer.dispose() }
                }
                return output.toByteArray().also { require(it.size <= 1024 * 1024) { "Screenshot too large" } }
            } catch (error: java.io.IOException) {
                throw IllegalArgumentException("Invalid screenshot", error)
            } finally { reader.dispose() }
        }
    }

    private fun validatePng(bytes: ByteArray): ByteArray {
        require(bytes.take(8) == listOf(137, 80, 78, 71, 13, 10, 26, 10).map { it.toByte() }) { "Invalid PNG" }
        val output = ByteArrayOutputStream().apply { write(bytes, 0, 8) }
        val buffer = java.nio.ByteBuffer.wrap(bytes)
        var offset = 8
        var first = true
        var ended = false
        var palette = false
        var transparency = false
        var paletteEntries = 0
        var imageData = false
        var imageDataEnded = false
        val compressed = ByteArrayOutputStream()
        while (offset + 12 <= bytes.size) {
            val length = buffer.getInt(offset)
            require(length >= 0 && length <= bytes.size - offset - 12) { "Invalid PNG chunk" }
            val kind = String(bytes, offset + 4, 4, Charsets.US_ASCII)
            require(!first || (kind == "IHDR" && length == 13)) { "Invalid PNG header" }
            require(kind.matches(Regex("[A-Za-z]{4}")) && kind[2].isUpperCase()) { "Invalid PNG chunk type" }
            require(kind[0].isLowerCase() || kind in setOf("IHDR", "PLTE", "IDAT", "IEND")) { "Unknown PNG critical chunk" }
            require(first || kind != "IHDR") { "Duplicate PNG header" }
            if (kind == "PLTE") {
                require(!palette && !transparency && !imageData && bytes[25].toInt() !in setOf(0, 4) && length in 3..768 && length % 3 == 0) { "Invalid PNG palette" }
                palette = true
                paletteEntries = length / 3
            }
            if (kind == "tRNS") {
                require(!transparency && !imageData) { "Invalid PNG transparency" }
                require(when (bytes[25].toInt()) { 0 -> length == 2; 2 -> length == 6; 3 -> palette && length in 1..paletteEntries; else -> false }) { "Invalid PNG transparency" }
                transparency = true
            }
            if (kind == "IDAT") {
                require(!imageDataEnded) { "Invalid PNG data order" }
                imageData = true
                compressed.write(bytes, offset + 8, length)
            } else if (imageData) imageDataEnded = true
            require(kind !in setOf("acTL", "fcTL", "fdAT")) { "Animated PNG is not allowed" }
            val crc = java.util.zip.CRC32().apply { update(bytes, offset + 4, length + 4) }.value
            require(crc == (buffer.getInt(offset + 8 + length).toLong() and 0xffffffffL)) { "Invalid PNG checksum" }
            if (kind in setOf("IHDR", "PLTE", "IDAT", "IEND", "tRNS")) output.write(bytes, offset, length + 12)
            offset += length + 12
            first = false
            if (kind == "IEND") {
                require(length == 0 && offset == bytes.size && imageData) { "Invalid PNG ending" }
                ended = true
                break
            }
        }
        require(ended) { "Incomplete PNG" }
        return output.toByteArray()
    }
    private fun validateJpeg(bytes: ByteArray): ByteArray {
        require(bytes.size >= 4 && bytes[0] == 0xff.toByte() && bytes[1] == 0xd8.toByte()) { "Invalid JPEG" }
        val output = ByteArrayOutputStream().apply { write(bytes, 0, 2) }
        var offset = 2
        var scanning = false
        while (offset < bytes.size) {
            if (scanning && bytes[offset] != 0xff.toByte()) { output.write(bytes[offset].toInt()); offset++; continue }
            require(bytes[offset] == 0xff.toByte() && offset + 1 < bytes.size) { "Invalid JPEG marker" }
            val start = offset
            while (offset < bytes.size && bytes[offset] == 0xff.toByte()) offset++
            require(offset < bytes.size)
            val marker = bytes[offset].toInt() and 255
            offset++
            if (scanning && (marker == 0 || marker in 0xd0..0xd7)) { output.write(bytes, start, offset - start); continue }
            if (marker == 0xd9) {
                require(offset == bytes.size && scanning) { "Invalid JPEG ending" }
                output.write(255); output.write(217)
                return output.toByteArray()
            }
            require(marker !in setOf(0, 0xd8) && marker !in 0xd0..0xd7 && offset + 2 <= bytes.size) { "Invalid JPEG marker" }
            val length = ((bytes[offset].toInt() and 255) shl 8) or (bytes[offset + 1].toInt() and 255)
            require(length >= 2 && length <= bytes.size - offset) { "Invalid JPEG segment" }
            // Never pass comments or application metadata to ImageIO.
            if (marker !in 0xe0..0xef && marker != 0xfe) output.write(bytes, start, offset + length - start)
            offset += length
            if (marker == 0xda) scanning = true
        }
        throw IllegalArgumentException("Incomplete JPEG")
    }

}
