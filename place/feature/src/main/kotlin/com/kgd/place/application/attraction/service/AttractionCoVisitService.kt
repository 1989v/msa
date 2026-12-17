package com.kgd.place.application.attraction.service

import com.kgd.place.application.attraction.port.AttractionLinkRepositoryPort
import com.kgd.place.application.attraction.port.AttractionRelatedRepositoryPort
import com.kgd.place.application.attraction.usecase.GetAttractionCoVisitsUseCase
import org.springframework.stereotype.Service
import org.springframework.transaction.annotation.Transactional

@Service
class AttractionCoVisitService(
    private val related: AttractionRelatedRepositoryPort,
    private val links: AttractionLinkRepositoryPort,
) : GetAttractionCoVisitsUseCase {

    @Transactional(readOnly = true)
    override fun execute() = GetAttractionCoVisitsUseCase.Result(
        counts = related.countCoVisits(),
        widelyViewed = links.findIdsWithVideoViewsAtLeast(WIDELY_VIEWED_MIN),
    )

    companion object {
        const val WIDELY_VIEWED_MIN = 1_000_000L
    }
}
