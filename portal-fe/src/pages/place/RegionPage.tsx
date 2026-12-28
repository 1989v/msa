import TourDirectory from './tour3d/TourEntry';
import { AttractionDiorama, GyeongjuRegionDiorama } from './GyeongjuDiorama';
import AppInstallMenu from '../../components/shell/AppInstallMenu';
import MarketMapBadge from './MarketMapBadge';
import { useEffect, useMemo, useState } from 'react';
import { Link, useLocation, useParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import {
  EVENT_CATEGORY,
  fetchAdministrativeRegions,
  fetchRegionVisitorRanking,
  fetchRegionVisitors,
  searchAttractions,
  SIGHT_CATEGORIES,
  type AdministrativeRegion,
  type PlaceLang,
} from '../../api/placeApi';
import {
  PLACE_ORIGIN,
  attractionPath,
  breadcrumbJsonLd,
  placeBrand,
  placeCategoryLabel,
  placeHreflangAlternates,
  placePath,
  placeUrl,
  regionDisplayName,
  regionMeta,
  regionIntro,
  regionVisitGuide,
  regionPath,
  regionUrl,
  touristDestinationJsonLd,
} from '../../seo/copy.mjs';
import { useSeo } from '../../seo/useSeo';
import { useHeritageSurface } from '../../hooks/useHeritageSurface';
import Footer from '../../components/Footer';
import { secureImageUrl, titleParts } from './placeView';
import EventLine from './EventLine';
import RegionVisitorTrend from './RegionVisitorTrend';
import RegionVisitorRanking from './RegionVisitorRanking';
import RegionSiteSignals from './RegionSiteSignals';
import { SITE_SECTION_SIZE } from './visitSignals';
import TrackedLink from '../../analytics/TrackedLink';
import { newViewId } from '../../analytics/identity';
import { installFlushOnLeave } from '../../analytics/tracker';
import './PlacePage.css';

const UI = {
  ko: {
    back: '← 관광지 탐색',
    districts: '시·군·구별로 보기',
    searchDistricts: '시·군·구 이름 검색',
    noDistricts: '검색 결과가 없습니다.',
    top: '대표 관광지',
    events: '이번 달 행사',
    all: '지도에서 전체 보기',
    notFound: '지역을 찾을 수 없습니다.',
    failed: '정보를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.',
    loading: '불러오는 중…',
  },
  en: {
    back: '← Explore Korea',
    districts: 'Browse by district',
    searchDistricts: 'Search district names',
    noDistricts: 'No matching districts.',
    top: 'Top attractions',
    events: 'Events this month',
    all: 'View all on the map',
    notFound: 'Region not found.',
    failed: 'Could not load this page. Please try again in a moment.',
    loading: 'Loading…',
  },
} as const;

/** 지역 페이지가 대표로 보여주는 관광지 수 — 목록 전체는 지도(허브)의 몫이다 */
const TOP_ATTRACTIONS = 12;
/** 이번 달 행사 — 시작일 순 최대 8건 */
const MONTH_EVENTS = 8;
/** 화면 안 섹션 순서 (ADR-0095) — 시·군·구 0 · 대표 관광지 1 · 이번 달 행사 2. 배치를 바꾸면 같이 바꾼다. */
const REGION_EVENTS_SECTION_INDEX = 2;

/**
 * 지역 페이지 (ADR-0071 §9). "제주 가볼 만한 곳" 류 질의의 착지점 — 지역 단위 URL 이 없으면
 * 그 질의에서 관광지 데이터 전체가 색인 밖이다 (`/attractions/:id` 를 만든 이유와 같다).
 *
 * 세그먼트는 법정동 코드 하나다 — 시도 2자리(41) / 시군구 5자리(41110). 코드 길이가 레벨을
 * 정하므로 라우트도 페이지도 하나면 된다. 상위는 앞 2자리에서 유도한다.
 */
export default function RegionPage() {
  useHeritageSurface();
  const { code = '' } = useParams();
  const { pathname } = useLocation();
  const lang: PlaceLang = pathname.startsWith('/en') ? 'en' : 'ko';
  const L = UI[lang];
  const [districtSearch, setDistrictSearch] = useState('');
  useEffect(() => setDistrictSearch(''), [code]);
  const isSido = code.length === 2;
  const parentCode = isSido ? null : code.slice(0, 2);

  // 지역 메타는 부모 목록에서 찾는다 — 단건 조회 API 를 만들 만큼 목록이 크지 않다(시도 16·시군구 최대 55)
  const { data: siblings, isLoading, isError } = useQuery({
    queryKey: ['administrative-regions', isSido ? 'SIDO' : 'SIGUNGU', parentCode, lang],
    queryFn: () =>
      isSido
        ? fetchAdministrativeRegions({ level: 'SIDO', lang })
        : fetchAdministrativeRegions({ level: 'SIGUNGU', parent: parentCode!, lang }),
    staleTime: 30 * 60_000,
  });
  const region = siblings?.find((r) => r.code === code) ?? null;

  const { data: children } = useQuery({
    queryKey: ['administrative-regions', 'SIGUNGU', code, lang],
    queryFn: () => fetchAdministrativeRegions({ level: 'SIGUNGU', parent: code, lang }),
    enabled: isSido,
    staleTime: 30 * 60_000,
  });

  const { data: parentRegions } = useQuery({
    queryKey: ['administrative-regions', 'SIDO', null, lang],
    queryFn: () => fetchAdministrativeRegions({ level: 'SIDO', lang }),
    enabled: !isSido,
    staleTime: 30 * 60_000,
  });
  const parent = parentCode ? (parentRegions?.find((r) => r.code === parentCode) ?? null) : null;

  const { data: attractions } = useQuery({
    queryKey: ['region-attractions', code, lang],
    queryFn: () =>
      searchAttractions({
        lang,
        ...(isSido ? { sidoCode: code } : { sidoCode: parentCode!, sigunguCode: code.slice(2) }),
        // 색인되는 지역 페이지다 — 안 걸면 병원·상점이 "이 지역 관광지" 로 색인된다
        // (부산 중구 영문 상위 12건에 `First Eye Clinic` 이 들어 있었다).
        category: SIGHT_CATEGORIES.join(','),
        size: TOP_ATTRACTIONS,
      }),
    enabled: region != null,
    staleTime: 10 * 60_000,
  });
  const top = attractions?.attractions ?? [];

  // 이번 달 행사 — 조회 시점에 화면이 그린다. 지역 프리렌더 본문에는 넣지 않는다(빌드 사이에 낡는다).
  const { data: monthEvents } = useQuery({
    queryKey: ['region-events-this-month', code, lang],
    queryFn: () =>
      searchAttractions({
        lang,
        ...(isSido ? { sidoCode: code } : { sidoCode: parentCode!, sigunguCode: code.slice(2) }),
        category: EVENT_CATEGORY,
        eventStatus: 'THIS_MONTH',
        sort: 'eventStart',
        size: MONTH_EVENTS,
      }),
    enabled: region != null,
    staleTime: 10 * 60_000,
  });
  const events = monthEvents?.attractions ?? [];

  // 방문 추이 — place 레디스 캐시 경로(ADR-0071 §10). 조회 시점에 그리고 프리렌더 본문에는 넣지 않는다.
  // 실패하면 절만 빠진다 — 허브의 나머지를 막지 않는다.
  const { data: visitorTrend } = useQuery({
    queryKey: ['region-visitors', code],
    queryFn: () => fetchRegionVisitors(code),
    enabled: region != null,
    staleTime: 60 * 60_000,
  });

  // 시도 「타지 방문자가 많은 시군구」 — 시도 페이지에서만 부른다(시군구 페이지에는 순위가 없다). 실패하면 절만 빠진다.
  const { data: visitorRanking } = useQuery({
    queryKey: ['region-visitor-ranking', code],
    queryFn: () => fetchRegionVisitorRanking(code),
    enabled: isSido && region != null,
    staleTime: 60 * 60_000,
  });

  // 시군구 「많이 찜한 곳」·「이 사이트에서 많이 누른 곳」 — 서버가 하한 이상만 정렬해 준다. 시도 페이지에는 없다.
  const siteSignalQuery = (sort: 'saved' | 'clicked') => ({
    queryKey: ['region-site-signal', code, lang, sort],
    queryFn: () =>
      searchAttractions({
        lang,
        sidoCode: parentCode!,
        sigunguCode: code.slice(2),
        category: SIGHT_CATEGORIES.join(','),
        sort,
        size: SITE_SECTION_SIZE,
      }),
    enabled: !isSido && region != null,
    staleTime: 10 * 60_000,
  });
  const { data: mostSaved } = useQuery(siteSignalQuery('saved'));
  const { data: mostClicked } = useQuery(siteSignalQuery('clicked'));

  // 노출 기록용 화면 식별자 (ADR-0095) — 지역이 바뀌면 새 한 벌이다
  // eslint-disable-next-line react-hooks/exhaustive-deps -- code 가 바뀔 때만 새 한 벌이다
  const viewId = useMemo(() => newViewId(), [code]);
  useEffect(installFlushOnLeave, []);

  const meta = region ? regionMeta(lang, region, region.attractionCount) : null;
  const visitGuide = region ? regionVisitGuide(lang, region) : null;
  useSeo(
    region && meta
      ? {
          title: meta.title,
          description: meta.description,
          canonical: regionUrl(lang, region.code),
          lang,
          // 지역 페이지는 관광지 상세와 달리 **진짜 번역쌍**이다 — 같은 코드가 두 언어에 있다
          alternates: placeHreflangAlternates(`/regions/${region.code}`),
          jsonLd: [
            touristDestinationJsonLd(lang, region, top),
            breadcrumbJsonLd(lang, [
              { name: lang === 'en' ? 'Explore Korea' : '한국 관광지 탐색', url: placeUrl(lang) },
              ...(parent
                ? [{ name: regionDisplayName(lang, parent), url: regionUrl(lang, parent.code) }]
                : []),
              { name: meta.heading, url: regionUrl(lang, region.code) },
            ]),
          ],
        }
      : // 조회 실패에 noindex 를 심지 않는다 (AttractionPage 와 같은 이유) — 프리렌더 메타 유지
        { title: '', lang },
  );

  const childRegions = (children ?? []).filter((c) => (c.attractionCount ?? 0) > 0);

  const visibleChildren = childRegions.filter((child) =>
    [child.name, child.nameEn].some((name) => name?.toLocaleLowerCase().includes(districtSearch.trim().toLocaleLowerCase())),
  );

  return (
    <div className="place-page">
      <header className="place-header">
        <nav aria-label={lang === 'en' ? 'Breadcrumb' : '탐색 경로'} className="place-region-crumbs">
          <Link className="place-btn" to={placePath(lang)}>
            {L.back}
          </Link>
          {parent && (
            <Link className="place-btn" to={regionPath(lang, parent.code)}>
              {regionDisplayName(lang, parent)}
            </Link>
          )}
          <AppInstallMenu />
        </nav>
      </header>

      {isLoading && <p className="place-empty">{L.loading}</p>}
      {/* 목록을 받았는데 그 코드가 없으면 진짜 '없음'. 조회 자체가 실패한 것은 일시 장애로
          말한다 — 200 응답에 '찾을 수 없음' 문구가 실리면 Soft 404 로 잡힌다 */}
      {!isLoading && siblings && !region && <p className="place-empty">{L.notFound}</p>}
      {isError && <p className="place-empty">{L.failed}</p>}

      {region && meta && (
        <main className="place-body">
          <article className="place-detail" aria-label={meta.heading}>
            <h1 className="place-detail-title">{meta.heading}</h1>
            <p className="place-detail-overview">{regionIntro(lang, region, region.attractionCount)}</p>
            {code === '47130' && <GyeongjuRegionDiorama lang={lang} />}
            <TourDirectory lang={lang} sidoCode={code?.slice(0, 2)} />
            {visitGuide && <p className="place-detail-overview">{visitGuide}</p>}
            {region.attractionCount != null && region.attractionCount > 0 && (
              <span className="place-chip active">
                {lang === 'en'
                  ? `${region.attractionCount.toLocaleString('en')} attractions`
                  : `관광지 ${region.attractionCount.toLocaleString('ko')}곳`}
              </span>
            )}

            {childRegions.length > 0 && (
              <section aria-label={L.districts}>
                <h2 className="place-subtitle">{L.districts}</h2>
                <label className="place-region-hint">
                  {L.searchDistricts}
                  <input type="search" className="place-search-input" value={districtSearch} onChange={(event) => setDistrictSearch(event.target.value)} />
                </label>
                {visibleChildren.length === 0 && <p role="status" className="place-region-hint">{L.noDistricts}</p>}
                <div className="place-region-list">
                  {visibleChildren.map((child: AdministrativeRegion) => (
                    <Link key={child.code} className="place-chip" to={regionPath(lang, child.code)}>
                      {regionDisplayName(lang, child)}
                      <span className="place-region-count">
                        {(child.attractionCount ?? 0).toLocaleString(lang === 'en' ? 'en' : 'ko')}
                      </span>
                    </Link>
                  ))}
                </div>
              </section>
            )}

            {visitorTrend && visitorTrend.months.length > 0 && <RegionVisitorTrend trend={visitorTrend} lang={lang} />}

            {isSido && visitorRanking && (
              <RegionVisitorRanking ranking={visitorRanking} sidoName={regionDisplayName(lang, region)} lang={lang} />
            )}

            <Link className="place-btn primary" to={placePath(lang)}>
              {L.all}
            </Link>
          </article>

          {top.length > 0 && (
            <section className="place-list" aria-label={L.top}>
              <h2 className="place-subtitle">{L.top}</h2>
              {top.map((a) => (
                <div key={a.id} className="place-card-entry">
                  <Link className="place-card" to={attractionPath(lang, a.id)}>
                    {a.imageUrl ? (
                      <img className="place-card-img" src={secureImageUrl(a.imageUrl)} alt="" loading="lazy" />
                    ) : (
                      <div className="place-card-img place-card-img-empty" aria-hidden />
                    )}
                    <div className="place-card-body">
                      <h3 className="place-card-title">{a.title}</h3><MarketMapBadge contentId={a.contentId} lang={lang} />
                      {titleParts(a).secondary && (
                        <p className="place-card-local">{titleParts(a).secondary}</p>
                      )}
                      {a.category && (
                        <span className="place-card-addr">{placeCategoryLabel(a.category, lang)}</span>
                      )}
                      {a.address && <p className="place-card-addr">{a.address}</p>}
                    </div>
                  </Link>
                  <AttractionDiorama attraction={a} lang={lang} compact />
                </div>
              ))}
            </section>
          )}

          {events.length > 0 && (
            <section className="place-list place-region-events" aria-label={L.events} data-place-section="REGION_EVENTS_THIS_MONTH">
              <h2 className="place-subtitle">{L.events}</h2>
              {events.map((a, i) => (
                <TrackedLink
                  key={a.id}
                  className="place-card"
                  to={attractionPath(lang, a.id)}
                  viewId={viewId}
                  item={{
                    entityType: 'ATTRACTION',
                    entityId: a.id,
                    screenType: 'PLACE_REGION',
                    screenRef: code,
                    sectionId: 'REGION_EVENTS_THIS_MONTH',
                    sectionIndex: REGION_EVENTS_SECTION_INDEX,
                    itemIndex: i,
                  }}
                >
                  {a.imageUrl ? (
                    <img className="place-card-img" src={secureImageUrl(a.imageUrl)} alt="" loading="lazy" />
                  ) : (
                    <div className="place-card-img place-card-img-empty" aria-hidden />
                  )}
                  <div className="place-card-body">
                    <h3 className="place-card-title">{titleParts(a).primary}</h3><MarketMapBadge contentId={a.contentId} lang={lang} />
                    <EventLine attraction={a} lang={lang} />
                    {a.address && <p className="place-card-addr">{a.address}</p>}
                  </div>
                </TrackedLink>
              ))}
            </section>
          )}

          {!isSido && (
            <>
              <RegionSiteSignals kind="SITE_SAVES" items={mostSaved?.attractions ?? []} sigunguName={regionDisplayName(lang, region)} lang={lang} />
              <RegionSiteSignals kind="SITE_CLICKS" items={mostClicked?.attractions ?? []} sigunguName={regionDisplayName(lang, region)} lang={lang} />
            </>
          )}
        </main>
      )}

      {/* 통합 푸터 + 출처표시 의무 슬롯 — 허브(PlacePage)와 동일 구성 (data-sources.md §0) */}
      <Footer lang={lang}>
        <p>
          <a href={PLACE_ORIGIN}>{placeBrand(lang)}</a>
          {' · '}
          {lang === 'en' ? 'Source: Korea Tourism Organization TourAPI' : '출처: 한국관광공사 TourAPI'}
          {' · GeoNames (CC BY 4.0)'}
        </p>
      </Footer>
    </div>
  );
}
