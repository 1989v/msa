package com.kgd.codedictionary.domain.resume

import com.kgd.codedictionary.domain.resume.model.PublicProjectText
import com.kgd.codedictionary.domain.resume.model.ResumeProject
import io.kotest.core.spec.style.BehaviorSpec
import io.kotest.matchers.nulls.shouldBeNull
import io.kotest.matchers.shouldBe

class ResumeProjectPublicTextTest : BehaviorSpec({

    fun project(companyId: Long?, publicTitle: String?, publicSummary: String? = null) = ResumeProject(
        id = 1L,
        title = "이력서용 제목",
        companyId = companyId,
        categoryId = null,
        period = null,
        summary = "이력서용 요약",
        publicTitle = publicTitle,
        publicSummary = publicSummary,
        bodyMarkdown = null,
        publicBodyMarkdown = null,
        metrics = listOf("CVR +10.2%"),
        skillIds = emptyList(),
        detailSlug = null,
        orderNo = 0,
        published = true,
    )

    given("개인 프로젝트") {
        `when`("공개면에 실을 글을 물으면") {
            then("쓴 그대로 지표까지 준다 — 공개용 글을 따로 쓰지 않아도 된다") {
                project(companyId = null, publicTitle = null).publicText() shouldBe
                    PublicProjectText("이력서용 제목", "이력서용 요약", listOf("CVR +10.2%"))
            }
        }
    }

    given("회사에서 한 일") {
        `when`("공개용 제목 · 요약이 있으면") {
            then("그 둘만 주고 성과 지표는 싣지 않는다") {
                project(companyId = 3L, publicTitle = "공개용 제목", publicSummary = "공개용 요약").publicText() shouldBe
                    PublicProjectText("공개용 제목", "공개용 요약", emptyList())
            }
        }

        `when`("공개용 요약이 비어 있으면") {
            then("요약 없이 제목만 준다 — 이력서용 요약으로 채우지 않는다") {
                project(companyId = 3L, publicTitle = "공개용 제목", publicSummary = " ").publicText() shouldBe
                    PublicProjectText("공개용 제목", null, emptyList())
            }
        }

        `when`("공개용 제목이 없거나 비어 있으면") {
            then("공개면에 올리지 않는다") {
                project(companyId = 3L, publicTitle = null).publicText().shouldBeNull()
                project(companyId = 3L, publicTitle = "  ", publicSummary = "요약만 있다").publicText().shouldBeNull()
            }
        }
    }
})
