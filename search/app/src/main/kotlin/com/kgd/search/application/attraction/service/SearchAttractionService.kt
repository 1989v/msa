package com.kgd.search.application.attraction.service

import com.kgd.search.application.attraction.config.AttractionAnswerEvidenceProperties
import com.kgd.search.application.attraction.config.AttractionConditionWordsProperties
import com.kgd.search.application.attraction.config.AttractionHybridProperties
import com.kgd.search.application.attraction.ltr.AttractionLtrReranker
import com.kgd.search.application.queryvector.config.QueryVectorProperties
import com.kgd.search.application.queryvector.usecase.ResolveQueryVectorUseCase
import com.kgd.search.application.attraction.usecase.CategoryLexiconUseCase
import com.kgd.search.application.attraction.usecase.SearchAttractionUseCase
import com.kgd.search.application.attraction.usecase.SuggestAttractionUseCase
import com.kgd.search.domain.attraction.model.Admission
import com.kgd.search.domain.attraction.model.AttractionAttributeCodes
import com.kgd.search.domain.attraction.model.AttractionCoVisit
import com.kgd.search.domain.attraction.model.AttractionDocument
import com.kgd.search.domain.attraction.model.AttractionSeoText
import com.kgd.search.domain.attraction.model.AttractionSignalSort
import com.kgd.search.domain.attraction.model.AttributeFacetCounts
import com.kgd.search.domain.attraction.model.AttributeSelection
import com.kgd.search.domain.attraction.model.BarrierFreeInfo
import com.kgd.search.domain.attraction.model.Availability
import com.kgd.search.domain.attraction.model.ClosedToday
import com.kgd.search.domain.attraction.model.EventSchedule
import com.kgd.search.domain.attraction.model.EventStatusFilter
import com.kgd.search.domain.attraction.model.PetPolicy
import com.kgd.search.domain.query.model.QueryIntent
import com.kgd.search.domain.attraction.port.AttractionSearchPort
import io.micrometer.core.instrument.MeterRegistry
import org.springframework.data.domain.Page
import org.springframework.data.domain.PageImpl
import org.springframework.data.domain.PageRequest
import org.springframework.stereotype.Service
import java.time.Clock
import java.util.UUID

/**
 * 관광지 검색 (ADR-0065 P1) — BM25 관련도 + geo 반경/거리순. 랭킹 신호(function_score)는 P2.
 * 자동완성은 지역(행정 계층)+관광지 통합 (P2 슬라이스 1).
 */
@Service
class SearchAttractionService(
    private val attractionSearchPort: AttractionSearchPort,
    private val resolveQueryVector: ResolveQueryVectorUseCase,
    private val categoryLexicon: CategoryLexiconUseCase,
    private val hybrid: AttractionHybridProperties,
    private val queryVector: QueryVectorProperties,
    meterRegistry: MeterRegistry,
    /** 「오늘 정기휴무 아님」과 행사 상태의 오늘. 둘 다 KST 로 센다. */
    private val clock: Clock = Clock.systemUTC(),
    private val conditionWords: AttractionConditionWordsProperties = AttractionConditionWordsProperties(),
    private val answerEvidence: AttractionAnswerEvidenceProperties = AttractionAnswerEvidenceProperties(),
    /** 첫 장 상위를 다시 줄 세운다. 꺼져 있거나 없으면 하이브리드 순서 그대로다 */
    private val ltr: AttractionLtrReranker? = null,
) : SearchAttractionUseCase, SuggestAttractionUseCase {

    /** 벡터 레그가 실제로 켜진 요청 수. 사전 적중률(`search.qvec.*`)과 나눠 본다 — 여기가 낮으면 사전이 얇다. */
    private val hybridCounter = meterRegistry.counter("search.attraction.hybrid")
    private val bm25Counter = meterRegistry.counter("search.attraction.bm25")

    /** 질의 이해가 의도어를 필터로 옮긴 요청 수. 사전이 실제로 무는지 보는 값이다. */
    private val intentCounter = meterRegistry.counter("search.attraction.intent")

    /** 오타 교정으로 검색어를 바꾼 요청 수. */
    private val correctionCounter = meterRegistry.counter("search.attraction.correction")

    override fun execute(prefix: String, lang: String?, size: Int): List<SuggestAttractionUseCase.Suggestion> =
        attractionSearchPort.suggest(
            prefix,
            lang?.takeIf { it.isNotBlank() },
            size,
            // 끝난 행사를 제안하지 않는다 — 고르면 목록 기본값(진행 중·예정)에서 0건이 된다.
            EventSchedule.range(EventStatusFilter.NOT_ENDED, EventSchedule.todayKst(clock.instant())),
        ).map { hit ->
            SuggestAttractionUseCase.Suggestion(
                type = hit.type.name,
                id = hit.id,
                title = hit.title,
                titleLocal = hit.titleLocal,
                latitude = hit.latitude,
                longitude = hit.longitude,
                regionLevel = hit.regionLevel,
                category = hit.category,
            )
        }

    companion object {
        private const val DEFAULT_RADIUS_KM = 5.0
        private const val SORT_EVENT_START = "eventStart"
    }

    override fun execute(query: SearchAttractionUseCase.Query): SearchAttractionUseCase.Result {
        val geo = toGeoFilter(query)
        val sortByEventStart = query.sort == SORT_EVENT_START
        val signalSort = AttractionSignalSort.of(query.sort)
        val pageable = PageRequest.of(query.page.coerceAtLeast(0), query.size.coerceIn(1, 100))
        val original = query.keyword?.takeIf { it.isNotBlank() }
        // 자모·기호만인 입력은 찾을 말이 없다 — 교정·색인을 부르지 않는다. 지금도 결과는 무관한 문서였다.
        if (original != null && QueryIntent.hasNoContent(original)) {
            return emptyResult(pageable, SearchAttractionUseCase.ZeroReason.NO_CONTENT)
        }
        // 오타 교정은 두 레그 모두에 준다 — 오타가 섞인 문장은 벡터도 엉뚱한 곳을 가리킨다.
        // exact 는 사용자가 교정을 물린 검색이라 교정을 부르지 않는다.
        val corrected = original?.takeUnless { query.exact }
            ?.let { attractionSearchPort.correct(it, query.lang?.takeIf { l -> l.isNotBlank() }) }
        if (corrected != null) correctionCounter.increment()
        val keyword = corrected ?: original
        val categories = query.category
            ?.split(",")
            ?.map { it.trim() }
            ?.filter { it.isNotBlank() }
            .orEmpty()
        // 키워드 레그에는 의도어를 뺀 잔여만 준다. 형태소가 쪼갠 조각이 내용어로 채점되는 것을 막는다.
        // 행사만 고른 목록에서는 화면이 속성 조건을 모두 빼므로 조건어도 옮기지 않는다.
        val understood = keyword?.let {
            QueryIntent.analyze(
                it,
                categoryLexicon.lexicon(query.lang),
                lang = query.lang?.takeIf { l -> l.isNotBlank() },
                attractionOnly = true,
                conditionWords = conditionWords.enabled && !query.keepConditionWords &&
                    categories != listOf(NearbyAttractionsService.EVENT_CATEGORY),
                skipConditions = query.skipConditions,
            )
        }
        if (understood?.hasFilter == true) intentCounter.increment()
        // 벡터 레그에는 **원문**을 준다 — 문장의 뜻이 그 레그의 전부라 잘라내면 안 된다 (ADR-0090 개정).
        // 동반 표현만은 표준 문구로 바꾼 문장을 준다 — 원문의 「아이랑」은 임베딩에서도 상호 「아이…」에 끌린다.
        val embedding = resolveEmbedding(understood?.vectorText ?: keyword, geo, sortByEventStart || signalSort != null)
        val explicit = toAttributeSelection(query)
        // 같은 축에 칩이 켜져 있으면 칩이 이긴다(해석은 버리고, 해석에 쓴 어절은 검색어에서 빠진 채로 둔다)
        val interpreted = understood?.conditions.orEmpty().filterNot { explicit.has(it.kind) }
        // `?:` 를 쓰면 안 된다 — 잔여가 null 인 것은 「값이 없다」가 아니라
        // **「의도어만이라 검색어가 남지 않았다」**는 결과다. 엘비스로 원문을 되살리면
        // 방금 잘라낸 「해수욕장」이 그대로 BM25 에 돌아간다.
        val searchKeyword = if (understood != null) understood.residual else keyword
        val mode = answerEvidence.mode
        // 한정: 쿼리 언더스탠딩이 집합을 좁히지 않은 질의는 결과를 어휘 근거 일치 문서로 한정한다
        val confine = mode == AttractionAnswerEvidenceProperties.Mode.CONFINE &&
            understood?.narrowsByIntent != true && searchKeyword != null
        val evidenceKeyword = understood?.evidenceResidual
            ?.takeIf { mode != AttractionAnswerEvidenceProperties.Mode.OFF && !confine }
        val searchQuery = AttractionSearchPort.SearchQuery(
            keyword = searchKeyword,
            lang = query.lang?.takeIf { it.isNotBlank() },
            areaCode = query.areaCode?.takeIf { it.isNotBlank() },
            sidoCode = query.sidoCode?.takeIf { it.isNotBlank() },
            sigunguCode = query.sigunguCode?.takeIf { it.isNotBlank() },
            categories = categories,
            facets = understood?.facets.orEmpty() + query.eventCategory?.let {
                mapOf("lclsSystm${it.depth}" to it.code)
            }.orEmpty(),
            commerceIntent = understood?.commerceIntent ?: false,
            geo = geo,
            embedding = embedding,
            attributes = interpreted.fold(explicit) { selection, condition -> selection.with(condition) },
            countAttributeFacets = query.attributeFacets,
            eventRange = EventStatusFilter.of(query.eventStatus?.trim())
                ?.let { EventSchedule.range(it, EventSchedule.todayKst(clock.instant())) },
            sortByEventStart = sortByEventStart,
            signalSort = signalSort,
            evidenceKeyword = evidenceKeyword,
            confine = confine,
            companion = understood?.companion,
        )
        val ltrVector = ltrVector(original, searchQuery.lang, embedding, pageable)
        val found = if (ltr != null && ltrVector != null && original != null) {
            // 첫 장이 재정렬 깊이보다 작아도 깊이만큼 받는다 — 모델은 라이브 상위 20 안에서 줄 세우도록 배웠다
            val head = attractionSearchPort.search(searchQuery, PageRequest.of(0, maxOf(pageable.pageSize, ltr.depth)))
            head.copy(page = reranked(head.page, pageable, ltr, original, searchQuery.lang!!, ltrVector))
        } else {
            attractionSearchPort.search(searchQuery, pageable)
        }
        val byRelevance = geo?.sortByDistance != true && !sortByEventStart && signalSort == null
        val page = if (keyword != null && byRelevance && pageable.offset == 0L) sameNamesOrdered(found.page, pageable, keyword) else found.page
        val noEvidence = found.noEvidence || (confine && page.totalElements == 0L)
        // 근거 검사(GATE)로 0건이어도 센다 — 분류 필터 안에서 남은 말의 근거가 없는 것이 바로 「분류 안 0건」이고,
        // 「그 분류 보기」가 「등록된 정보에 없다」보다 다음 행동을 준다(「도쿄 수족관」)
        val relaxed = if (page.totalElements == 0L && searchKeyword != null) {
            understood?.facetPhrase?.let { phrase ->
                // 분류만으로 다시 센다 — 조건·구조 필터는 그대로 두고 남은 검색어·벡터·근거 검사만 뺀다
                val count = attractionSearchPort.search(
                    searchQuery.copy(keyword = null, embedding = null, evidenceKeyword = null, confine = false, countAttributeFacets = false),
                    PageRequest.of(0, 1),
                ).page.totalElements
                // 다시 찾을 검색어는 조건어도 함께 둔다 — 「주차 되는 도쿄 수족관」은 「주차 되는 수족관」으로 센 건수다
                val again = (interpreted.map { it.phrase } + phrase).joinToString(" ")
                (again to count).takeIf { count > 0 }
            }
        } else {
            null
        }
        return SearchAttractionUseCase.Result(
            searchId = UUID.randomUUID().toString(),
            attractions = page.content.mapIndexed { index, hit ->
                hit.document.toResult(distanceKm = hit.distanceKm, position = index, summarize = true)
            },
            totalElements = page.totalElements,
            totalPages = page.totalPages,
            currentPage = page.number,
            correctedKeyword = corrected,
            attributeFacets = found.attributeFacets?.toResult(),
            interpreted = interpreted,
            zeroReason = when {
                relaxed != null -> SearchAttractionUseCase.ZeroReason.NO_MATCH_IN_CATEGORY
                noEvidence -> SearchAttractionUseCase.ZeroReason.NO_EVIDENCE
                else -> null
            },
            relaxedKeyword = relaxed?.first,
            relaxedTotal = relaxed?.second,
        )
    }

    /**
     * 재정렬에 쓸 질의 벡터. 하이브리드로 찾은 첫 장일 때만 있다 — 정렬이 점수를 무시하거나 벡터 레그가 없으면 피처가 학습 때와 달라진다.
     * 학습 피처는 **입력 그대로의 검색어**를 인코딩했으므로, 벡터 레그에 준 문장(동반 표현을 바꾼 문장)이 아니라 원문으로 다시 얻는다.
     */
    private fun ltrVector(original: String?, lang: String?, embedding: List<Float>?, pageable: PageRequest): List<Float>? {
        if (ltr == null || original == null || embedding == null || pageable.offset != 0L || !ltr.appliesTo(lang)) return null
        return resolveQueryVector.resolve(original, queryVector.modelRef)
    }

    /** 앞 [AttractionLtrReranker.depth] 건만 다시 줄 세우고 나머지는 자리를 지킨다. 다음 장은 손대지 않으므로 장 사이에 겹치거나 빠지는 문서가 없다 */
    private fun reranked(
        head: Page<AttractionSearchPort.AttractionHit>,
        pageable: PageRequest,
        ltr: AttractionLtrReranker,
        keyword: String,
        lang: String,
        vector: List<Float>,
    ): Page<AttractionSearchPort.AttractionHit> {
        val content = head.content
        val top = ltr.rerank(keyword, lang, vector, content.take(ltr.depth))
        return PageImpl((top + content.drop(ltr.depth)).take(pageable.pageSize), pageable, head.totalElements)
    }

    /** 첫 장에서 이름이 검색어와 같은 관광지끼리 많이 함께 간 순으로 놓는다. 첫 장 안에서만 바꿔 장 사이에 겹치거나 빠지는 문서가 없다 */
    private fun sameNamesOrdered(
        page: Page<AttractionSearchPort.AttractionHit>,
        pageable: PageRequest,
        keyword: String,
    ): Page<AttractionSearchPort.AttractionHit> =
        PageImpl(AttractionCoVisit.exactNamesFirst(AttractionCoVisit.orderSameNames(page.content, keyword) { it.document }, keyword) { it.document }, pageable, page.totalElements)

    private fun emptyResult(pageable: PageRequest, reason: SearchAttractionUseCase.ZeroReason): SearchAttractionUseCase.Result {
        val page = PageImpl(emptyList<Any>(), pageable, 0)
        return SearchAttractionUseCase.Result(
            searchId = UUID.randomUUID().toString(),
            attractions = emptyList(),
            totalElements = 0,
            totalPages = page.totalPages,
            currentPage = page.number,
            zeroReason = reason,
        )
    }

    /** 그 축에 명시 선택(칩)이 있는가 — 축은 요청 파라미터 하나다. */
    private fun AttributeSelection.has(kind: QueryIntent.ConditionKind): Boolean = when (kind) {
        QueryIntent.ConditionKind.PARKING -> parking
        QueryIntent.ConditionKind.ADMISSION -> freeAdmission
        QueryIntent.ConditionKind.PET -> pet.isNotEmpty()
        QueryIntent.ConditionKind.STROLLER_RENTAL -> strollerRental
        QueryIntent.ConditionKind.BARRIER_FREE -> barrierFree.isNotEmpty()
        QueryIntent.ConditionKind.CREDIT_CARD -> creditCard
    }

    /** 해석한 조건을 선택에 더한다. 다른 축끼리는 합집합(속성 사이 AND)이다. */
    private fun AttributeSelection.with(condition: QueryIntent.Condition): AttributeSelection = when (condition.kind) {
        QueryIntent.ConditionKind.PARKING -> copy(parking = true)
        QueryIntent.ConditionKind.ADMISSION -> copy(freeAdmission = true)
        QueryIntent.ConditionKind.PET -> copy(pet = condition.values.map { PetPolicy.valueOf(it) }.toSet())
        QueryIntent.ConditionKind.STROLLER_RENTAL -> copy(strollerRental = true)
        QueryIntent.ConditionKind.BARRIER_FREE -> copy(barrierFree = condition.values)
        QueryIntent.ConditionKind.CREDIT_CARD -> copy(creditCard = true)
    }

    /**
     * 속성 파라미터 → 선택. **긍정 값만** 선택이 되고 나머지 값(`NO`·`UNKNOWN`·`PAID`·오타)은 조용히 버린다 —
     * 그 속성은 거르지 않는다. 부정·「정보 없음」으로 거르는 길을 열지 않기 위해서다.
     */
    private fun toAttributeSelection(query: SearchAttractionUseCase.Query) = AttributeSelection(
        today = ClosedToday.todayKst(clock),
        openToday = query.openToday,
        parking = query.parking.isCode(Availability.YES.name),
        creditCard = query.creditCard.isCode(Availability.YES.name),
        strollerRental = query.strollerRental.isCode(Availability.YES.name),
        pet = query.pet?.split(",")?.map { it.trim() }
            ?.let { codes -> AttributeSelection.PET_CHOICES.filter { it.name in codes }.toSet() }
            .orEmpty(),
        freeAdmission = query.admission.isCode(Admission.FREE.name),
        barrierFree = query.barrierFree?.split(",")?.map { it.trim() }
            ?.let { codes -> BarrierFreeInfo.FILTER_CODES.filter { it in codes }.toSet() }
            .orEmpty(),
        wellness = query.wellness,
    )

    private fun String?.isCode(code: String) = this?.trim() == code

    private fun AttributeFacetCounts.toResult() = SearchAttractionUseCase.AttributeFacets(
        openToday = openToday,
        parking = mapOf(Availability.YES.name to parking),
        creditCard = mapOf(Availability.YES.name to creditCard),
        strollerRental = mapOf(Availability.YES.name to strollerRental),
        pet = pet.mapKeys { (policy, _) -> policy.name },
        admission = mapOf(Admission.FREE.name to freeAdmission),
        barrierFree = barrierFree,
        wellness = wellness,
    )

    override fun findById(id: String): SearchAttractionUseCase.AttractionSearchResult? =
        attractionSearchPort.findById(id)?.toResult(distanceKm = null, position = 0, summarize = false)

    /**
     * 벡터 레그를 켤지 정한다. **끄는 쪽이 기본**이고, 넷 중 하나라도 아니면 BM25 로 간다:
     * 기능이 켜져 있고 · 스탬프가 설정돼 있고 · 키워드가 있고 · 거리순·시작일순·찜순·클릭순 정렬이 아니다.
     *
     * 거리순·시작일순·찜순·클릭순을 빼는 이유: 정렬이 점수를 무시하므로 벡터 레그를 얹어도 순서가 그대로다 —
     * 이웃 100개를 훑는 값만 치르고 얻는 것이 없다.
     */
    private fun resolveEmbedding(
        keyword: String?,
        geo: AttractionSearchPort.GeoFilter?,
        sortIgnoresScore: Boolean,
    ): List<Float>? {
        // 검색어가 없는 목록 조회는 **폴백이 아니다** — 인코딩할 질의가 애초에 없다.
        // 이것을 bm25 로 세면 「벡터를 쓰려다 못 썼다」로 읽혀 폴백률이 부풀려진다.
        if (keyword == null) return null
        if (!hybrid.enabled || !queryVector.enabled || geo?.sortByDistance == true || sortIgnoresScore) {
            bm25Counter.increment()
            return null
        }
        val vector = resolveQueryVector.resolve(keyword, queryVector.modelRef)
        if (vector == null) bm25Counter.increment() else hybridCounter.increment()
        return vector
    }

    private fun toGeoFilter(query: SearchAttractionUseCase.Query): AttractionSearchPort.GeoFilter? {
        val lat = query.lat ?: return null
        val lng = query.lng ?: return null
        return AttractionSearchPort.GeoFilter(
            latitude = lat,
            longitude = lng,
            radiusKm = (query.radiusKm ?: DEFAULT_RADIUS_KM).coerceIn(0.1, 50.0),
            sortByDistance = query.sort == "distance",
        )
    }
}

/**
 * 색인 문서 → 검색·상세 결과. 상세 API(`findById`)와 상세 서버 렌더가 싣는 데이터가 같은 함수를 지나게
 * 클래스 밖에 둔다 — 렌더 경로가 색인을 한 번 더 조회하지 않고 이미 받은 문서로 같은 모양을 만든다.
 */
internal fun AttractionDocument.toResult(
    distanceKm: Double?,
    position: Int,
    summarize: Boolean,
) = SearchAttractionUseCase.AttractionSearchResult(
    id = id,
    contentId = contentId,
    lang = lang,
    title = title,
    titleLocal = titleLocal,
    category = category,
    contentTypeId = contentTypeId,
    areaCode = areaCode,
    sidoCode = ldongRegnCd,
    address = address,
    latitude = latitude,
    longitude = longitude,
    imageUrl = imageUrl,
    thumbnailUrl = thumbnailUrl,
    tel = tel,
    overview = if (summarize) AttractionSeoText.summary(overview) else overview,
    useTime = useTime,
    restDate = restDate,
    useFee = useFee,
    parking = parking,
    parkingFee = parkingFee,
    infoCenter = infoCenter,
    introRaw = introRaw,
    imagesRaw = imagesRaw,
    infoRaw = infoRaw,
    sidoName = sidoName,
    links = links,
    camping = camping,
    googlePlaceId = googlePlaceId,
    distanceKm = distanceKm,
    position = position,
    modifiedAt = modifiedAt,
    contentUpdatedAt = contentUpdatedAt,
    source = source,
    copyrightDivCd = copyrightDivCd,
    feeText = feeText,
    petAcmpyType = petAcmpyType,
    closureState = attributes?.let { AttractionAttributeCodes.closureState(it.regularClosure).name },
    closedWeekdays = attributes?.let { AttractionAttributeCodes.closedWeekdays(it.regularClosure) },
    attrParking = attributes?.parking?.name,
    attrCreditCard = attributes?.creditCard?.name,
    attrStrollerRental = attributes?.strollerRental?.name,
    petPolicy = attributes?.petPolicy?.name,
    attrAdmission = attributes?.freeAdmission?.name,
    sigunguName = region?.sigunguName ?: sigunguName,
    region = if (summarize) null else region?.let { r ->
        SearchAttractionUseCase.Region(
            ldongSignguCd = ldongSignguCd,
            sigunguName = r.sigunguName,
            typeCount = r.typeCount,
            categoryCount = r.categoryCount,
            categoryName = r.categoryName,
            sameCategoryNearby = r.sameCategoryNearby.map {
                SearchAttractionUseCase.Nearby(it.id, it.title, it.distanceMeters, it.eventEndEffective)
            },
        )
    },
    similarElsewhere = if (summarize) null else similarElsewhere?.map {
        SearchAttractionUseCase.Similar(it.id, it.title, it.sidoName, it.eventEndEffective)
    },
    uniqueClickers14d = if (summarize) null else uniqueClickers14d,
    savedCount = savedCount,
    signalsAsOf = signalsAsOf,
    eventStart = eventPeriod?.start,
    eventEnd = eventPeriod?.end,
    courseStops = courseStops?.map { SearchAttractionUseCase.CourseStop(it.order, it.contentId, it.name, it.attractionId, it.latitude, it.longitude) },
    barrierFree = barrierFree?.flags?.takeIf { it.isNotEmpty() },
    barrierFreeDetail = if (summarize) null else barrierFree?.detail?.takeIf { it.isNotEmpty() },
    wellnessTheme = wellness?.code,
    wellnessThemeName = wellness?.name,
    congestion = if (summarize) null else congestion?.map { SearchAttractionUseCase.CongestionDay(it.date, it.rate) },
    relatedPlaces = if (summarize) null else relatedPlaces?.map {
        SearchAttractionUseCase.Related(it.rank, it.id, it.title, it.sidoName, it.category)
    },
    samePlace = if (summarize) null else samePlace?.map { SearchAttractionUseCase.SamePlaceRef(it.id, it.contentTypeId) },
    access = if (summarize) null else access?.let { a ->
        SearchAttractionUseCase.Access(
            a.stops.map { SearchAttractionUseCase.AccessStop(it.kind.name, it.rank, it.name, it.nameEn, it.lines, it.distanceM, it.baseDate) },
            a.busCovered,
        )
    },
    alternateId = alternateId,
)
