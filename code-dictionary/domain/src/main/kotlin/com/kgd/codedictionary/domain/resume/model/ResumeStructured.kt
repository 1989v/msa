package com.kgd.codedictionary.domain.resume.model

import com.kgd.common.exception.BusinessException
import com.kgd.common.exception.ErrorCode
import java.time.LocalDate

/** 프로젝트를 묶는 축. 코드는 URL·필터 키로 쓰이므로 소문자-하이픈만 허용한다. */
data class ResumeCategory(
    val id: Long?,
    val code: String,
    val label: String,
    val description: String?,
    val orderNo: Int,
) {
    init {
        if (!CODE_PATTERN.matches(code)) {
            throw BusinessException(ErrorCode.INVALID_INPUT, "카테고리 코드 형식이 올바르지 않습니다: $code")
        }
        if (label.isBlank()) {
            throw BusinessException(ErrorCode.INVALID_INPUT, "카테고리 이름은 비어 있을 수 없습니다")
        }
    }

    companion object {
        private val CODE_PATTERN = Regex("^[a-z0-9][a-z0-9-]{0,39}$")
    }
}

data class ResumeCompany(
    val id: Long?,
    val name: String,
    val period: CareerPeriod,
    val position: String?,
    val team: String?,
    val note: String?,
) {
    init {
        if (name.isBlank()) {
            throw BusinessException(ErrorCode.INVALID_INPUT, "회사명은 비어 있을 수 없습니다")
        }
    }

    fun tenure(asOf: LocalDate): Tenure = Tenure(period.months(asOf))
}

data class ResumeProject(
    val id: Long?,
    val title: String,
    val companyId: Long?,
    val categoryId: Long?,
    val period: CareerPeriod?,
    val summary: String?,
    /** 공개면(`/portfolio`) 전용 제목 · 요약. 회사에서 한 일은 이 둘만 공개면에 나간다 */
    val publicTitle: String?,
    val publicSummary: String?,
    val bodyMarkdown: String?,
    /** 공개면(`/portfolio`) 전용 서술. 게이트 뒤 본문과 수위가 다르다. */
    val publicBodyMarkdown: String?,
    val metrics: List<String>,
    /** 카탈로그의 기술 참조. 자유 문자열을 두지 않는 이유는 V11 마이그레이션 주석 참조 */
    val skillIds: List<Long>,
    /** 이어질 상세 문서의 slug. 문서가 지워져도 프로젝트는 남으므로 참조 무결성을 강제하지 않는다. */
    val detailSlug: String?,
    val orderNo: Int,
    val published: Boolean,
) {
    init {
        if (title.isBlank()) {
            throw BusinessException(ErrorCode.INVALID_INPUT, "프로젝트 제목은 비어 있을 수 없습니다")
        }
    }

    /**
     * 공개면(`/portfolio`)에 싣는 글. 올리지 않을 프로젝트면 null 이다.
     *
     * 개인 프로젝트는 쓴 그대로 나간다. 회사에서 한 일은 공개용으로 따로 쓴 제목 · 요약만 나가고
     * 성과 지표는 싣지 않는다 — 이력서용 제목 · 요약 · 지표에는 내부 이름과 수치가 들어가기 때문이다.
     * 공개용 제목이 없는 회사 업무는 공개면에 올리지 않는다(이력서에는 그대로 있다).
     * 이력서용 글로 대신 채우지 않는 이유: 그러면 새로 넣은 회사 업무가 아무도 고르지 않은 채 공개된다.
     */
    fun publicText(): PublicProjectText? = when {
        companyId == null -> PublicProjectText(title, summary, metrics)
        publicTitle.isNullOrBlank() -> null
        else -> PublicProjectText(publicTitle, publicSummary?.takeIf { it.isNotBlank() }, emptyList())
    }
}

/** 공개면에 나가는 프로젝트의 글 — [ResumeProject.publicText] 만 만든다 */
data class PublicProjectText(
    val title: String,
    val summary: String?,
    val metrics: List<String>,
)

data class ResumeSkillGroup(
    val id: Long?,
    val label: String,
    val note: String?,
    val orderNo: Int,
) {
    init {
        if (label.isBlank()) {
            throw BusinessException(ErrorCode.INVALID_INPUT, "기술 스택 그룹명은 비어 있을 수 없습니다")
        }
    }
}

/**
 * 개별 기술. 프로젝트가 이름이 아니라 이 식별자를 참조한다 —
 * 오타가 새 기술이 되는 일을 막고, 기술 하나로 프로젝트를 모아볼 수 있게 한다.
 */
data class ResumeSkill(
    val id: Long?,
    val name: String,
    /** null 이면 미분류 */
    val groupId: Long?,
    val orderNo: Int,
) {
    init {
        if (name.isBlank()) {
            throw BusinessException(ErrorCode.INVALID_INPUT, "기술명은 비어 있을 수 없습니다")
        }
    }
}
