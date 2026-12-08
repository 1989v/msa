package com.kgd.codedictionary.application.resume.dto

import com.kgd.codedictionary.domain.resume.model.ResumeCategory
import com.kgd.codedictionary.domain.resume.model.ResumeCodeSnippet
import com.kgd.codedictionary.domain.resume.model.ResumeCompany
import com.kgd.codedictionary.domain.resume.model.ResumeProject
import com.kgd.codedictionary.domain.resume.model.ResumeSkillGroup
import java.time.LocalDate
import java.time.YearMonth

/**
 * 이력서의 구조화 영역 (ADR-0064).
 *
 * 서술은 마크다운 문서가 담당하고, 여기에는 시간이 지나면 틀려지거나 계속 늘어나는 것만 담는다.
 */
data class ResumeProfileDto(
    val career: CareerSummaryDto,
    val companies: List<ResumeCompanyDto>,
    val categories: List<ResumeCategoryDto>,
    val projects: List<ResumeProjectDto>,
    val skills: List<ResumeSkillGroupDto>,
)

/** 손으로 적지 않고 재직 기간에서 계산한다 — 매달 저절로 맞는다. */
data class CareerSummaryDto(
    val totalMonths: Int,
    val years: Int,
    val months: Int,
    /** 국내 관행의 "N년차" */
    val yearsInField: Int,
)

data class ResumeCompanyDto(
    val id: Long?,
    val name: String,
    val startMonth: String,
    val endMonth: String?,
    val ongoing: Boolean,
    val position: String?,
    val team: String?,
    val note: String?,
    val tenureMonths: Int,
    val tenureYears: Int,
    val tenureRemainderMonths: Int,
) {
    companion object {
        fun from(company: ResumeCompany, asOf: LocalDate): ResumeCompanyDto {
            val tenure = company.tenure(asOf)
            return ResumeCompanyDto(
                id = company.id,
                name = company.name,
                startMonth = company.period.start.format(),
                endMonth = company.period.end?.format(),
                ongoing = company.period.ongoing,
                position = company.position,
                team = company.team,
                note = company.note,
                tenureMonths = tenure.totalMonths,
                tenureYears = tenure.years,
                tenureRemainderMonths = tenure.months,
            )
        }
    }
}

data class ResumeCategoryDto(
    val id: Long?,
    val code: String,
    val label: String,
    val description: String?,
    val orderNo: Int,
) {
    companion object {
        fun from(category: ResumeCategory) = ResumeCategoryDto(
            id = category.id,
            code = category.code,
            label = category.label,
            description = category.description,
            orderNo = category.orderNo,
        )
    }
}

data class ResumeProjectDto(
    val id: Long?,
    val title: String,
    val companyId: Long?,
    val companyName: String?,
    val categoryId: Long?,
    val categoryCode: String?,
    val categoryLabel: String?,
    val startMonth: String?,
    val endMonth: String?,
    val ongoing: Boolean,
    val summary: String?,
    val publicTitle: String?,
    val publicSummary: String?,
    val bodyMarkdown: String?,
    val publicBodyMarkdown: String?,
    val metrics: List<String>,
    /** 카탈로그 기술 참조 — 화면이 이 id 로 같은 기술의 프로젝트를 모아본다 */
    val skills: List<ResumeSkillRefDto>,
    /** 이력서는 게이트 뒤라 항상 전문이다 — 잠금 개념은 공개면 DTO 에만 있다 (ADR-0064) */
    val snippets: List<ResumeCodeSnippetDto>,
    val detailSlug: String?,
    val orderNo: Int,
    val published: Boolean,
) {
    companion object {
        fun from(
            project: ResumeProject,
            company: ResumeCompany?,
            category: ResumeCategory?,
            skills: List<ResumeSkillRefDto> = emptyList(),
            snippets: List<ResumeCodeSnippetDto> = emptyList(),
        ) = ResumeProjectDto(
            id = project.id,
            title = project.title,
            companyId = project.companyId,
            companyName = company?.name,
            categoryId = project.categoryId,
            categoryCode = category?.code,
            categoryLabel = category?.label,
            startMonth = project.period?.start?.format(),
            endMonth = project.period?.end?.format(),
            ongoing = project.period?.ongoing ?: false,
            summary = project.summary,
            publicTitle = project.publicTitle,
            publicSummary = project.publicSummary,
            bodyMarkdown = project.bodyMarkdown,
            publicBodyMarkdown = project.publicBodyMarkdown,
            metrics = project.metrics,
            skills = skills,
            snippets = snippets,
            detailSlug = project.detailSlug,
            orderNo = project.orderNo,
            published = project.published,
        )
    }
}

/** 코드 스니펫 전문 — 이력서·어드민용. 공개면의 잘린 형태는 portfolio DTO 가 따로 만든다. */
data class ResumeCodeSnippetDto(
    val id: Long?,
    val title: String?,
    val language: String,
    val filePath: String?,
    val lineStart: Int?,
    val lineEnd: Int?,
    val gitUrl: String?,
    val code: String,
    val totalLines: Int,
    val orderNo: Int,
) {
    companion object {
        fun from(snippet: ResumeCodeSnippet) = ResumeCodeSnippetDto(
            id = snippet.id,
            title = snippet.title,
            language = snippet.language,
            filePath = snippet.filePath,
            lineStart = snippet.lineStart,
            lineEnd = snippet.lineEnd,
            gitUrl = snippet.gitUrl,
            code = snippet.code,
            totalLines = snippet.totalLines,
            orderNo = snippet.orderNo,
        )
    }
}

/** 기술 한 건의 최소 표현 — 화면이 식별하고 모아보는 데 필요한 만큼만 */
data class ResumeSkillRefDto(val id: Long, val name: String)

data class ResumeSkillGroupDto(
    val id: Long?,
    val label: String,
    val skills: List<ResumeSkillRefDto>,
    val note: String?,
    val orderNo: Int,
) {
    companion object {
        fun from(group: ResumeSkillGroup, skills: List<ResumeSkillRefDto>) = ResumeSkillGroupDto(
            id = group.id,
            label = group.label,
            skills = skills,
            note = group.note,
            orderNo = group.orderNo,
        )
    }
}

/** `2022-08` — 화면이 그대로 쓰거나 다시 쪼갤 수 있게 ISO 로 내보낸다. */
internal fun YearMonth.format(): String = toString()

// ─── 어드민 요청 ─────────────────────────────────────────────────────────────
//
// 선택 필드는 전부 nullable 로 둔다. Spring Boot 4 의 MVC JSON 스택은 Jackson 3 인데
// Kotlin 모듈이 붙어 있지 않아 **Kotlin 기본 인자값이 적용되지 않는다** — 값이 빠진
// non-null 필드는 바인딩 자체가 실패한다(400 "요청 본문을 읽을 수 없습니다").
// 기본값은 코드에서 `?: 0` 으로 정한다. 와이어 포맷이 언어 기능에 기대지 않게 하는 게 맞다.

data class ResumeCompanyUpsertRequest(
    val id: Long? = null,
    val name: String,
    val startMonth: String,
    val endMonth: String? = null,
    val position: String? = null,
    val team: String? = null,
    val note: String? = null,
)

data class ResumeCategoryUpsertRequest(
    val id: Long? = null,
    val code: String,
    val label: String,
    val description: String? = null,
    val orderNo: Int? = null,
)

data class ResumeProjectUpsertRequest(
    val id: Long? = null,
    val title: String,
    val companyId: Long? = null,
    val categoryId: Long? = null,
    val startMonth: String? = null,
    val endMonth: String? = null,
    val summary: String? = null,
    val publicTitle: String? = null,
    val publicSummary: String? = null,
    val bodyMarkdown: String? = null,
    val publicBodyMarkdown: String? = null,
    val metrics: List<String> = emptyList(),
    val skillIds: List<Long> = emptyList(),
    val detailSlug: String? = null,
    val orderNo: Int = 0,
    val published: Boolean = true,
)

/** 순서 변경도 이 요청으로 한다 — orderNo 를 실어 upsert (다른 구조화 영역과 같은 방식) */
data class ResumeSnippetUpsertRequest(
    val id: Long? = null,
    val projectId: Long,
    val title: String? = null,
    val language: String,
    val filePath: String? = null,
    val lineStart: Int? = null,
    val lineEnd: Int? = null,
    val gitUrl: String? = null,
    val code: String,
    val orderNo: Int? = null,
)

data class ResumeSkillGroupUpsertRequest(
    val id: Long? = null,
    val label: String,
    val note: String? = null,
    val orderNo: Int? = null,
)

data class ResumeSkillUpsertRequest(
    val id: Long? = null,
    val name: String,
    val groupId: Long? = null,
    val orderNo: Int? = null,
)
