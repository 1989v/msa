package com.kgd.member.application.support.port

interface SupportScreenshotPort {
    fun sanitize(base64: String, extension: String): ByteArray
}
