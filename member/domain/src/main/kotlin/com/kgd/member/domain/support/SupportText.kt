package com.kgd.member.domain.support

import java.nio.charset.StandardCharsets
import java.security.MessageDigest
import java.text.Normalizer

/** Text stays in the private ticket; it is never part of a worker submission. */
class SupportText private constructor(
    val title: String,
    val body: String,
) {
    val fingerprint: String =
        MessageDigest
            .getInstance("SHA-256")
            .digest("${title.length}:$title$body".toByteArray(StandardCharsets.UTF_8))
            .joinToString("") { "%02x".format(it) }

    fun validate(limits: SupportTextLimits) {
        require(title.codePointCount(0, title.length) <= limits.titleMax) { "Invalid support title length" }
        require(body.codePointCount(0, body.length) <= limits.bodyMax) { "Invalid support body length" }
    }

    companion object {
        fun create(
            title: String?,
            body: String?,
        ): SupportText {
            val cleanTitle = title?.trim { Character.isWhitespace(it) || Character.isSpaceChar(it) } ?: throw IllegalArgumentException("Support title required")
            val cleanBody = body?.trim { Character.isWhitespace(it) || Character.isSpaceChar(it) } ?: throw IllegalArgumentException("Support body required")
            require(cleanTitle.codePointCount(0, cleanTitle.length) in 5..100) { "Invalid support title length" }
            require(cleanBody.codePointCount(0, cleanBody.length) in 10..5000) { "Invalid support body length" }
            val fields = listOf(cleanTitle, cleanBody)
            for (text in fields) {
                require(text.codePoints().noneMatch { it in 0xD800..0xDFFF || it in 0x202A..0x202E || it in 0x2066..0x2069 ||
                    (Character.isISOControl(it) && it !in listOf(9, 10, 13)) })
                if (containsPersonalData(text)) throw SupportPersonalDataException()
            }
            // Check both separated prose and adjacent field boundaries, including split contacts/tags.
            for (left in fields.indices) for (right in left + 1 until fields.size) {
                if (containsPersonalData(fields[left] + " " + fields[right]) || containsPersonalData(fields[left] + fields[right])) throw SupportPersonalDataException()
            }
            if (containsPersonalData(fields.joinToString(" ")) || containsPersonalData(fields.joinToString(""))) throw SupportPersonalDataException()
            return SupportText(cleanTitle, cleanBody)
        }

        private fun containsPersonalData(text: String): Boolean {
            val normalized =
                Normalizer
                    .normalize(text, Normalizer.Form.NFKC)
                    .replace(Regex("[\\p{Cf}]"), "")
                    .map { if (it.isDigit()) Character.forDigit(Character.digit(it, 10), 10) else if (Character.isSpaceChar(it)) ' ' else it }
                    .joinToString("")
                    .replace(Regex("(?i)\\s*[\\[(]at[\\])]\\s*"), "@")
                    .replace(Regex("(?i)\\s*[\\[(]dot[\\])]\\s*"), ".")
            // Remove separators only inside contact-like runs. Never remove spaces globally:
            // ordinary prose (including dates and error codes) must retain its meaning.
            val contact = normalized
                .replace(Regex("(?i)\\s*(?:\\[|\\()?\\bat\\b(?:\\]|\\))?\\s*"), "@")
                .replace(Regex("(?i)\\s*(?:\\[|\\()?\\bdot\\b(?:\\]|\\))?\\s*"), ".")
            return PATTERNS.any { it.containsMatchIn(contact) } ||
                Regex("(?i)<\\s*/?\\s*[a-z!][^>]{0,5101}>").containsMatchIn(normalized)
        }

        private val PATTERNS =
            listOf(
                Regex("[\\p{L}\\p{N}._%+\\-]{1,254}\\s*@\\s*[\\p{L}\\p{N}.\\-]{1,253}\\s*\\.\\s*[\\p{L}]{2,}", RegexOption.IGNORE_CASE),
                Regex("\\b[a-z][a-z0-9+.-]{0,30}\\s*:\\s*/\\s*/|\\bwww\\s*\\.", RegexOption.IGNORE_CASE),
                Regex("[a-z0-9-]{1,63}\\s*\\.\\s*[a-z]{2,63}(?:\\b|/)", RegexOption.IGNORE_CASE),
                Regex("(?<!\\d)\\d{6}[-\\s]?\\d{7}(?!\\d)|(?<!\\d)\\d{3}[- ]\\d{2}[- ]\\d{4}(?!\\d)"),
                Regex("(?<!\\d)(?:\\d[\\s.()_\\-‐‑‒–—·/]{0,4}){9,19}(?!\\d)"),
                Regex("\\+\\s*\\d[\\d .()\\-]{6,}\\d"),
                Regex(
                    "(?:email|e-mail|이메일|메일|전화|연락처|휴대폰|카카오톡|카톡|telegram|텔레그램|whatsapp|왓츠앱|instagram|인스타그램|contact)\\s*(?:주소|번호|아이디|id)?\\s*[:=]",
                    RegexOption.IGNORE_CASE,
                ),
            )
    }
}

data class SupportTextLimits(val titleMax: Int, val bodyMax: Int)

data class SupportWriteLimits(val minute: Int, val hour: Int, val day: Int) {
    fun windows() = listOf(60L to minute, 3600L to hour, 86400L to day)
}

data class SupportCapabilities(
    val textEnabled: Boolean = true,
    val limits: Map<SupportCategory, SupportTextLimits> = SupportCategory.entries.associateWith { SupportPolicy.textLimits(it) },
    val writeLimits: SupportWriteLimits = SupportPolicy.writeLimits(),
    val attachments: Boolean = false,
)

class SupportPersonalDataException : RuntimeException("Personal data is not accepted")

class SupportTextDisabledException : RuntimeException("Support text is disabled")
