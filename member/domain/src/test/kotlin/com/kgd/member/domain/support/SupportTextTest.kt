package com.kgd.member.domain.support

import io.kotest.assertions.throwables.shouldThrow
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.shouldBe

class SupportTextTest :
    BehaviorSpec({
        val title = "문의 제목입니다"
        val body = "게임 화면에서 이동 버튼이 작동하지 않습니다"
        Given("private support text validation") {
            Then("Unicode codepoint boundaries and trimming are supported") {
                val text = SupportText.create("  A😀BCD  ", "  " + "😀".repeat(5000) + "  ")
                text.title shouldBe "A😀BCD"
                text.body.codePointCount(0, text.body.length) shouldBe 5000
                SupportText.create("😀".repeat(100), body).title.codePointCount(0, 200) shouldBe 100
                SupportText.create(title, body).fingerprint shouldBe SupportText.create(" $title ", " $body ").fingerprint
            }
            Then("both fields are required and length limits count Unicode characters") {
                shouldThrow<IllegalArgumentException> { SupportText.create(null, body) }
                shouldThrow<IllegalArgumentException> { SupportText.create(title, null) }
                shouldThrow<IllegalArgumentException> { SupportText.create("abcd", body) }
                shouldThrow<IllegalArgumentException> { SupportText.create("😀".repeat(101), body) }
                shouldThrow<IllegalArgumentException> { SupportText.create(title, "12345678가") }
                shouldThrow<IllegalArgumentException> { SupportText.create(title, "😀".repeat(5001)) }
            }
            Then("likely contacts, national IDs, cards and URLs are rejected in either field") {
                val examples =
                    listOf(
                        "test@example.test",
                        "test [at] example [dot] test",
                        "ｔｅｓｔ＠ｅｘａｍｐｌｅ．ｃｏｍ",
                        "te\u200bst@example.test",
                        "010-1234-5678",
                        "01012345678",
                        "02-123-4567",
                        "+82 10 1234 5678",
                        "+1 (202) 555-0123",
                        "900101-1234567",
                        "123-45-6789",
                        "4111 1111 1111 1111",
                        "4111111111111111",
                        "https://example.test/path",
                        "www.example.test",
                        "example.com",
                        "ftp://example.test",
                        "카톡: sample-user",
                        "연락처: sample-user",
                    )
                examples.forEach { personal ->
                    shouldThrow<SupportPersonalDataException> { SupportText.create(title, "문의 내용입니다 $personal") }
                    shouldThrow<SupportPersonalDataException> { SupportText.create("문의 $personal", body) }
                }
            }
            Then("ordinary Korean descriptions and error codes remain usable") {
                SupportText.create(title, "화면에 오류 404가 나온 뒤 버튼이 작동하지 않습니다").title shouldBe title
                SupportText.create(title, "2026년 12월 15일에 목록을 열었는데 화면이 멈췄습니다").title shouldBe title
            }
            Then("obfuscated cross-field contacts, HTML and hidden controls are rejected") {
                listOf("010\n1234\t5678", "０１０　１２３４　５６７８", "test at example dot com", "<img src=x>", "<script>alert(1)</script>").forEach {
                    shouldThrow<SupportPersonalDataException> { SupportText.create(title, "문의 내용입니다 $it") }
                }
                shouldThrow<SupportPersonalDataException> { SupportText.create("문의 test@", "example.com 에 문의합니다") }
                shouldThrow<IllegalArgumentException> { SupportText.create(title, "문의 내용에 숨긴 \u202e 문자가 있습니다") }
                SupportText.create("\u00a0😀ABCDE\u3000", "\u2003화면이 열리지 않아 다시 시도했습니다\u00a0").title shouldBe "😀ABCDE"
            }
            Then("maximum long words and repeated punctuation finish with bounded matching") {
                val started = System.nanoTime()
                repeat(5) { SupportText.create(title, "a".repeat(5000)) }
                ((System.nanoTime() - started) < 5_000_000_000L) shouldBe true
                SupportText.create(title, "👩‍💻".repeat(100)).body shouldBe "👩‍💻".repeat(100)
            }
        }
    })
