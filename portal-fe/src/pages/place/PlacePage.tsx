import SeasonDiscovery from './SeasonDiscovery';
import PanelOverview from './PanelOverview';
import VisitPassport from './VisitPassport';
import VisitConditionDiscovery from './VisitConditionDiscovery';
import './ContainingCourses.css';
import { TravelLanguages } from './travel/TravelLanguages';
import { lazy, Suspense } from 'react';
const CuratedCourses = lazy(() => import('./CuratedCourses'));
const CourseDiscovery = lazy(() => import('./CourseDiscovery'));

import { TripPlanner } from './TripPlanner';
import CoursePreview from './CoursePreview';
import { prioritizeCourseDuration } from './coursePreviewData';
import RegionDioramaMap from './RegionDioramaMap';
import { activityRegion, itineraryArea, itineraryIntent, itineraryRegion, requestedDuration } from './searchIntent';
import { searchTourPoints, tourNameExact } from './tour3d/search';
import { openTourPoint } from './tour3d/TourEntry';
import TourDirectory from './tour3d/TourEntry';
import { AttractionDiorama, GyeongjuRegionDiorama } from './GyeongjuDiorama';
import { JejuRegionDiorama, isJejuContext } from './JejuDiorama';

import { isGyeongjuContext } from './gyeongjuCatalogue';
import AppInstallMenu from '../../components/shell/AppInstallMenu';
import MarketMapBadge from './MarketMapBadge';
import MarketPanelPreview from './MarketPanelPreview';
import PlaceMarketMatches from './PlaceMarketMatches';
import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties } from 'react';
import { useLocation, useNavigate, useNavigationType } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import {
  COURSE_CATEGORY,
  MARKET_CATEGORY,
  EVENT_CATEGORY,
  fetchAdministrativeRegions,
  fetchAttraction,
  OVERLAY_CATEGORIES,
  searchAttractions,
  SIGHT_CATEGORIES,
  suggestPlaces,
  type AdministrativeRegion,
  type Attraction,
  type AttractionQuery,
  type AttractionSearchResult,
  type AttributeFacets,
  type PlaceLang,
  type Suggestion,
} from '../../api/placeApi';
import { googleMapsSearchUrl, nearestRegion } from './googleMaps';
import { createPinClusterer, mountPlaceMap, placeMapEnabled, type MapPin, type PlaceMap } from './placeMap';
import MapWaitHint from './maps/MapWaitHint';
import { previewLayout } from './maps/previewProjection';
import { canRequestMap, useMapIntent, useMapNeeded } from './maps/useMapNeeded';
import AttractionLinks from './AttractionLinks';
import RegionSheet from './RegionSheet';
import KhSheet from '../../components/shell/KhSheet';
import PlaceDrawFold from './PlaceDrawFold';
import Footer from '../../components/Footer';
import ThemeToggle from '../../components/ThemeToggle';
import FavoriteButton from '../../components/favorite/FavoriteButton';
import { useResumeFavoriteIntent } from '../../components/favorite/useResumeFavoriteIntent';
import { clearPlaceDetailReturn, readPlaceDetailReturn, writePlaceDetailReturn, clearPlaceHubState, readPlaceHubState, writePlaceHubState, type PlaceHubKnownValues } from './placeHubState';
import {
  activeFilterConditions,
  isPlottable,
  mergePages,
  nextPage,
  overviewText,
  parseMobileLayout,
  relaxConditions,
  secureImageUrl,
  titleParts,
  type RelaxCondition,
} from './placeView';
import {
  ATTRIBUTE_CAPTION,
  ATTRIBUTE_SHORTCUTS,
  attributeShortcutSelected,
  applyAttributeShortcut,
  type AttributeShortcut,
  ATTRIBUTE_CHIPS,
  ATTRIBUTE_PARAMS,
  attributeChips,
  attributeQuery,
  cardFacts,
  chipCount,
  interpretedChipIds,
  interpretedNotice,
  type AttributeChipId,
} from './placeAttributes';
import { useMediaQuery } from './useMediaQuery';
import './PlacePage.css';
import { useHeritageSurface } from '../../hooks/useHeritageSurface';
import {
  PLACE_LANDINGS_INDEXABLE,
  PLACE_LANDING_MIN_RESULTS,
  PLACE_ORIGIN,
  attractionPath,
  collectionPageJsonLd,
  landingAsOf,
  landingMeta,
  ogCardUrl,
  placeBrand,
  placeFeed,
  placeHreflangAlternates,
  placeHubMeta,
  placeHubIntro,
  placeUrl,
} from '../../seo/copy.mjs';
import { useSeo } from '../../seo/useSeo';
import EventLine from './EventLine';
import { todayKst } from '../../seo/eventSchedule';
import { newViewId } from '../../analytics/identity';
import { installFlushOnLeave, track } from '../../analytics/tracker';
import { useImpression } from '../../analytics/useImpression';

// ADR-0065 K-관광/지리 탐색 — 관광지 지도 검색. 데이터 출처: 한국관광공사 TourAPI.
// place.<domain> 서브도메인이 정규 주소 (game 과 동일한 host 인식 루트 라우팅):
//   place 호스트: /(ko) · /en(en) — apex/개발: /place · /en/place (ADR-0062 언어 URL 규칙)

/** 행사 목록의 상태 칩 — 아무것도 안 고르면 끝나지 않은 행사 전부(NOT_ENDED)다. */
type ListEventStatus = 'ONGOING' | 'WEEKEND' | 'UPCOMING';
const LIST_EVENT_STATUSES: ListEventStatus[] = ['ONGOING', 'WEEKEND', 'UPCOMING'];
/** 로그인 복귀로 되살릴 수 있는 값 — 화면이 고를 수 있는 것만 */
const HUB_KNOWN: PlaceHubKnownValues = {
  categories: [...SIGHT_CATEGORIES, EVENT_CATEGORY, MARKET_CATEGORY, COURSE_CATEGORY],
  attributes: ATTRIBUTE_CHIPS.map((c) => c.id),
  eventStatuses: LIST_EVENT_STATUSES,
  conditionParams: ATTRIBUTE_PARAMS,
};

const UI = {
  ko: {
    title: 'K-관광 지도',
    searchPlaceholder: '관광지 검색 — 예: 궁궐, 해수욕장',
    nearMe: '내 주변',
    searchArea: '이 지역 재검색',
    all: '전체',
    empty: '검색 결과가 없습니다',
    emptyReason: '고른 조건을 모두 만족하는 관광지가 없습니다. 아래에서 조건을 풀면 결과가 넓어집니다.',
    emptyNoFilter: '이 범위에 등록된 관광지가 없습니다.',
    // 0건의 이유가 조건이 아니라 검색어일 때(어휘 근거 없음·자모만인 입력) — 조건을 풀라고 권하지 않는다
    emptyNoMatch: '검색어와 맞는 관광지가 없습니다. 다른 검색어로 찾아보세요.',
    // 「도쿄 수족관」 — 수족관은 분류로 읽었고, 국내 수족관 중 「도쿄」와 겹치는 곳이 없다
    emptyInCategory: (k: string) => `‘${k}’ 관광지 중에는 나머지 검색어와 겹치는 곳이 없습니다.`,
    searchRelaxed: (k: string, n: number) => `‘${k}’ 결과 ${n.toLocaleString('ko-KR')}건 보기`,
    relaxGroup: '조건 해제',
    relaxKeyword: '검색어 빼고 보기',
    relaxCategory: (c: string) => `분류 ‘${c}’ 해제`,
    relaxEventStatus: (st: string) => `행사 상태 ‘${st}’ 해제`,
    relaxAttribute: (a: string) => `‘${a}’ 해제`,
    relaxRegion: (r: string) => `지역 ‘${r}’ 해제`,
    relaxGeo: (km: string) => `반경 ${km}km 해제`,
    relaxAll: '모두 해제',
    sigunguFallback: '시군구',
    sidoFallback: '시·도',
    corrected: (k: string) => `‘${k}’ 검색 결과입니다`,
    searchExact: (k: string) => `입력한 검색어 ‘${k}’ 결과 보기`,
    searchCorrected: (k: string) => `고친 검색어 ‘${k}’ 결과 보기`,
    keepConditionWords: '입력한 단어를 모두 검색어로 쓰기',
    failed: '목록을 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.',
    mapKeyMissing: '지금은 지도를 볼 수 없어 목록만 보여 드립니다',
    openInGoogleMaps: '구글맵에서 보기',
    source: '출처: 한국관광공사 TourAPI',
    prev: '이전',
    next: '다음',
    close: '닫기',
    hideList: '목록 접기',
    showList: '목록 펼치기',
    onMap: '지도에 표시',
    loadMore: '더 보기',
    pickRegion: '어느 지역부터 볼까요?',
    pickRegionHint: '지도의 숫자는 그 시·도의 관광지 수입니다',
    countSuffix: '곳',
    regionTrigger: '지역 선택',
    allRegions: '전국',
    showMap: '지도 보기',
    showListView: '목록 보기',
    filters: '필터',
    categories: {
      nature: '자연', history: '역사', culture: '문화', leisure: '레포츠',
      shopping: '쇼핑', food: '음식', stay: '숙박', etc: '기타',
      festival: '행사', course: '여행코스', market: '전통시장',
    } as Record<string, string>,
    eventStatusGroup: '행사 상태',
    eventStatuses: { ONGOING: '진행 중', WEEKEND: '이번 주말', UPCOMING: '예정' } as Record<ListEventStatus, string>,
    regionLabel: '지역',
    attractionLabel: '관광지',
    regionLevels: {
      CONTINENT: '대륙', COUNTRY: '국가', REGION: '광역', CITY: '도시',
    } as Record<string, string>,
  },
  en: {
    title: 'K-Tour Map',
    searchPlaceholder: 'Search attractions — e.g. palace, beach',
    nearMe: 'Near me',
    searchArea: 'Search this area',
    all: 'All',
    empty: 'No results found',
    emptyReason: 'No attractions match all the selected filters. Removing a filter below widens the results.',
    emptyNoFilter: 'No attractions are listed in this range.',
    emptyNoMatch: 'Nothing in our attraction listings matches what you searched for. Try a different search term.',
    emptyInCategory: (k: string) => `None of the “${k}” listings match the rest of your search.`,
    searchRelaxed: (k: string, n: number) => `Show ${n.toLocaleString('en-US')} results for “${k}”`,
    relaxGroup: 'Remove filters',
    relaxKeyword: 'Show without the keyword',
    relaxCategory: (c: string) => `Remove category “${c}”`,
    relaxEventStatus: (st: string) => `Remove event status “${st}”`,
    relaxAttribute: (a: string) => `Remove “${a}”`,
    relaxRegion: (r: string) => `Remove region “${r}”`,
    relaxGeo: (km: string) => `Remove ${km} km radius`,
    relaxAll: 'Remove all',
    sigunguFallback: 'district',
    sidoFallback: 'province',
    corrected: (k: string) => `Showing results for “${k}”`,
    searchExact: (k: string) => `Search for “${k}” instead`,
    searchCorrected: (k: string) => `Search for “${k}” (corrected)`,
    keepConditionWords: 'Search words as typed',
    failed: 'Could not load the list. Please try again in a moment.',
    mapKeyMissing: 'The map is unavailable, so only the list is shown',
    openInGoogleMaps: 'Open in Google Maps',
    source: 'Source: Korea Tourism Organization TourAPI',
    prev: 'Prev',
    next: 'Next',
    close: 'Close',
    hideList: 'Hide list',
    showList: 'Show list',
    onMap: 'Show on map',
    loadMore: 'Load more',
    pickRegion: 'Where do you want to start?',
    pickRegionHint: 'Numbers on the map are attraction counts per province',
    countSuffix: 'places',
    regionTrigger: 'Choose a region',
    allRegions: 'All Korea',
    showMap: 'Map',
    showListView: 'List',
    filters: 'Filters',
    categories: {
      nature: 'Nature', history: 'History', culture: 'Culture', leisure: 'Leisure',
      shopping: 'Shopping', food: 'Food', stay: 'Stay', etc: 'Etc',
      festival: 'Events', course: 'Courses', market: 'Markets',
    } as Record<string, string>,
    eventStatusGroup: 'Event status',
    eventStatuses: { ONGOING: 'Ongoing', WEEKEND: 'This weekend', UPCOMING: 'Upcoming' } as Record<ListEventStatus, string>,
    regionLabel: 'Region',
    attractionLabel: 'Attraction',
    regionLevels: {
      CONTINENT: 'Continent', COUNTRY: 'Country', REGION: 'Province', CITY: 'City',
    } as Record<string, string>,
  },
};

/*
 * 목록에는 관광 분류만 올린다 (ADR-0071 §5). 적재의 62% 가 음식·쇼핑이라 한 목록에 섞으면
 * 관광지가 보이지 않는다. 분류 가중치로 순위를 눌렀지만, 목록과 지도의 **역할을 나누는 것**이
 * 더 정직한 해법이다 — 음식·쇼핑을 지우는 게 아니라 지도로 옮긴다.
 */
/** 지도 오버레이는 화면에 보이는 범위만 가져온다 — 시군구 전체 식당을 찍으면 마커로 덮인다 */
const OVERLAY_SIZE = 60;

// 선택 시 확대 상한 (건물 단위까지 당기지 않는다)
const MAX_SELECT_ZOOM = 16;

/** JS 렌더 분기(시트·무한스크롤·목록 상시 노출)용 모바일 판정 — CSS 900px 티어와 같은 경계 */
const MOBILE_QUERY = '(max-width: 899.98px)';

/** 좁은 화면 필터 줄에 바로 꺼내 두는 분류 칩(전체 = null). 나머지 분류는 「필터」 시트 안에 있다. */
const QUICK_CATEGORIES: (string | null)[] = [null, 'nature', EVENT_CATEGORY];

/*
 * 지도 핀 — 기본과 선택이 같은 실루엣을 쓰고 색·크기·발밑 고리로 갈린다(placeMap.css). 색각 이상(2형)에서
 * 정경 액션색(소나무·청자)과 연지가 붙어 보여, 색만으로 선택을 말하지 않는다.
 */
const PIN = 'place-pin--drop';
const PIN_ACTIVE = `${PIN} is-active`;
const PIN_BOX = 40;

const prefersReducedMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;

/*
 * 행정 레벨별 확대 상한 (ADR-0071 §4). 시도를 골랐는데 결과가 한 동네에 몰리면 fitBounds 가
 * 그 동네까지 당겨 "제주를 봤는데 성산 골목이 보이는" 상태가 된다. 고른 레벨이 화면의 축이다.
 */
const MAX_ZOOM_BY_LEVEL = { SIDO: 11, SIGUNGU: 13 } as const;

/**
 * 첫 진입에 좌표를 못 얻었을 때의 기본 시도 (법정동 코드 11 = 서울특별시).
 *
 * 전국 지도로 시작하지 않는 이유: 6만 곳 중 30개를 무작위로 흩뿌린 화면은 고를 근거가 안 된다.
 * 어디든 한 곳을 정해야 하고, 정할 거면 관광 수요가 가장 두꺼운 곳이 덜 틀린다.
 */
const DEFAULT_SIDO_CODE = '11';
/** 좌표를 기다리는 상한 — 넘으면 기본 시도로 간다. 길게 잡으면 빈 화면이 그만큼 길어진다. */
const GEO_TIMEOUT_MS = 4000;

const AREAS: Array<{ code: string; ko: string; en: string }> = [
  { code: '1', ko: '서울', en: 'Seoul' },
  { code: '6', ko: '부산', en: 'Busan' },
  { code: '31', ko: '경기', en: 'Gyeonggi' },
  { code: '32', ko: '강원', en: 'Gangwon' },
  { code: '35', ko: '경북', en: 'Gyeongbuk' },
  { code: '37', ko: '전북', en: 'Jeonbuk' },
  { code: '39', ko: '제주', en: 'Jeju' },
];

interface GeoState {
  lat: number;
  lng: number;
  radiusKm: number;
}

/**
 * SEARCH `payload.trigger` (ADR-0095 허브 계측) — 무엇이 질의를 바꿨는지. 조작 시점에 ref 로 남겼다가
 * 결과 도착 시 소비한다. `landing` 은 직전 조건이 없는 첫 질의, `other` 는 ref 가 빈 채 결과가 온
 * 안전망(= ref 를 안 심은 핸들러)이라 기준선에서 0 이어야 한다. `relax` 는 0건 화면의 조건 해제·「모두 해제」·
 * 「원래 검색어로 검색」 — 검색 제출·필터 적용 건수에서 빼고 결과 view 에는 넣는다. `restore` 는 로그인 뒤
 * 돌아와 되살린 화면의 첫 질의 — 사람이 바꾼 조건이 아니라 같은 이유로 건수에서 빼고 결과 view 에는 넣는다.
 */
type SearchTrigger =
  | 'submit'
  | 'suggestion'
  | 'nearMe'
  | 'area'
  | 'region'
  | 'category'
  | 'attribute'
  | 'eventStatus'
  | 'page'
  | 'initial'
  | 'landing'
  | 'lang'
  | 'relax'
  | 'restore'
  | 'other';

/*
 * 허브 세션 시작은 세션당 한 번 — 화면 쪽 sessionId(sessionStorage, 탭 수명)와 같은 범위다.
 * 저장소를 못 쓰면(사파리 프라이빗·용량 초과) 모듈 변수가 대신한다 — 그때는 새로고침마다 1회.
 */
const SESSION_STARTED_KEY = 'kgd.place.sessionStarted';
let sessionStartedFallback = false;
function claimSessionStart(): boolean {
  try {
    if (sessionStorage.getItem(SESSION_STARTED_KEY)) return false;
    sessionStorage.setItem(SESSION_STARTED_KEY, '1');
    return true;
  } catch {
    if (sessionStartedFallback) return false;
    sessionStartedFallback = true;
    return true;
  }
}

/** 테스트 전용 — 세션 시작 플래그(저장소·모듈 변수)를 비운다. */
// eslint-disable-next-line react-refresh/only-export-components -- 테스트 초기화는 이 화면의 모듈 변수를 만져야 한다
export function resetPlaceSessionForTest(): void {
  sessionStartedFallback = false;
  try {
    sessionStorage.removeItem(SESSION_STARTED_KEY);
  } catch {
    /* 저장소가 없으면 모듈 변수만 비운다 */
  }
}

/**
 * 속성 랜딩 프리셋 — `PlaceLandingRoute` 가 커밋된 목록(place-landings.json)의 항목으로 만든다.
 * 조건은 첫 화면의 초기값일 뿐이고, 사람이 바꾸면 허브처럼 움직인다(주소·canonical 은 그대로).
 */
export interface PlacePreset {
  sidoCode: string;
  /** 검색 API 의 시군구 3자리(`code.slice(2)`) */
  sigunguCode: string;
  attribute: AttributeChipId;
  retired: boolean;
  /** 랜딩 주소의 시군구 5자리·속성 슬러그와 고정 canonical — 메타 문구는 첫 결과의 N 이 와야 정해진다 */
  seo: { code: string; attr: string; canonical: string };
}

export default function PlacePage({ preset }: { preset?: PlacePreset } = {}) {
  useHeritageSurface();
  const { pathname, search, key: entryKey } = useLocation();
  const navigationType = useNavigationType();
  const returnEntryKey = entryKey === 'default' ? window.history.state?.placeHubEntry ?? '' : entryKey;
  const navigate = useNavigate();
  const lang: PlaceLang = pathname.startsWith('/en') ? 'en' : 'ko';
  const L = UI[lang];

  /*
   * 로그인 복귀 — 게스트가 별을 눌러 로그인으로 가기 직전에 남긴 화면 상태(10분). 초기값 함수는 읽기만 하고
   * (StrictMode 는 두 번 부른다) 지우는 것은 마운트 effect 다. 로그인 여부와 무관하게 되살린다.
   * 모바일 목록은 0쪽부터 누적되고 지도 맞춤도 0쪽에서만 돌아 0쪽부터 다시 시작한다 — 그때 선택은 첫 쪽에
   * 있을 때만 살린다(첫 쪽 도착까지 보류).
   */
  // 랜딩에서는 프리셋이 이긴다 — 복귀 상태는 주소와 묶여 있지 않아(허브에서 남긴 것일 수 있다) 되살리면
  // 첫 질의가 그 랜딩의 조건이 아니게 되고, N·noindex 의 근거(프리셋 첫 결과)가 사라진다. 키는 그대로 지운다.
  const [loginReturn] = useState(() => preset ? null : readPlaceHubState(HUB_KNOWN));
  const [detailReturn] = useState(() => !loginReturn && navigationType === 'POP'
    ? readPlaceDetailReturn(returnEntryKey, pathname + search, HUB_KNOWN) : null);
  const [restored] = useState(() => loginReturn ?? detailReturn?.hub ?? null);
  const [restoredMobile] = useState(() => restored != null && window.matchMedia(MOBILE_QUERY).matches);
  const [pendingSelectId, setPendingSelectId] = useState<string | null>(() =>
    restoredMobile ? (restored?.selectedId ?? null) : null,
  );
  useEffect(() => { clearPlaceHubState(); clearPlaceDetailReturn(); }, []);

  const [keywordInput, setKeywordInput] = useState(restored?.keyword ?? '');
  const [keyword, setKeyword] = useState(restored?.keyword ?? '');
  // 「원래 검색어로 검색」을 누른 순간의 검색어. 검색어가 바뀌면 질의에서 저절로 빠진다(불리언이면 남는다).
  const [exactFor, setExactFor] = useState<string | null>(restored?.exactFor ?? null);
  // 원래 검색어 검색을 누르기 직전의 교정어 — exact 질의가 근거 없음으로 0건이면 교정어로 되돌아갈 링크에 쓴다
  const [correctedBeforeExact, setCorrectedBeforeExact] = useState<{ for: string; corrected: string } | null>(null);
  // 조건어 해석 해제 — exactFor 와 같이 그 검색어에 묶어 두어, 검색어가 바뀌면 질의에서 저절로 빠진다
  const [keepWordsFor, setKeepWordsFor] = useState<string | null>(restored?.keepWordsFor ?? null);
  const [skipConditions, setSkipConditions] = useState<{ for: string; params: string[] } | null>(
    restored?.skipConditions ?? null,
  );
  const [activeSuggestion, setActiveSuggestion] = useState(-1);
  const composing = useRef(false);
  const [suggestions, setSuggestions] = useState<Suggestion[]>([]);
  const [showSuggest, setShowSuggest] = useState(false);
  const [category, setCategory] = useState<string | null>(restored?.category ?? null);
  // 행사 칩을 골랐을 때만 쓰는 상태 칩. null 이면 NOT_ENDED.
  const [listEventStatus, setListEventStatus] = useState<ListEventStatus | null>(
    (restored?.listEventStatus as ListEventStatus | null | undefined) ?? null,
  );
  // 속성 칩 조작은 주소를 만들지 않는다 — 속성 주소는 `place-landings.json` 에 커밋된 랜딩뿐. 속성끼리 AND.
  // 프리셋은 초기값으로만 넣는다 — effect·selectRegion 을 거치면 trigger 가 initial/region 으로 덮인다.
  const [attributes, setAttributes] = useState<ReadonlySet<AttributeChipId>>(
    () => new Set(preset ? [preset.attribute] : ((restored?.attributes ?? []) as AttributeChipId[])),
  );
  const [areaCode, setAreaCode] = useState<string | null>(restored?.areaCode ?? null);
  const [sidoCode, setSidoCode] = useState<string | null>(preset?.sidoCode ?? restored?.sidoCode ?? null);
  const [sigunguCode, setSigunguCode] = useState<string | null>(preset?.sigunguCode ?? restored?.sigunguCode ?? null);
  const [overlay, setOverlay] = useState<string | null>(null);
  const [mapView, setMapView] = useState<{ lat: number; lng: number; radiusKm: number } | null>(null);
  const [geo, setGeo] = useState<GeoState | null>(restored?.geo ?? null);
  const [page, setPage] = useState(restored && !restoredMobile ? restored.page : 0);
  const [selectedId, setSelectedId] = useState<string | null>(restoredMobile ? null : (restored?.selectedId ?? null));
  const selectedCardRef = useRef<string | null>(null);
  const selectedIdRef = useRef(selectedId);
  const closeFocusFrameRef = useRef<number | null>(null);
  const cancelCloseFocus = useCallback(() => {
    if (closeFocusFrameRef.current != null) cancelAnimationFrame(closeFocusFrameRef.current);
    closeFocusFrameRef.current = null;
  }, []);
  const selectDetail = useCallback((id: string | null, cardId: string | null = null) => {
    cancelCloseFocus();
    selectedCardRef.current = cardId;
    selectedIdRef.current = id;
    setSelectedId(id);
  }, [cancelCloseFocus]);
  // KhSheet 의 onClose 는 고정한다. 새 상세 선택은 이전 닫기의 대기 중인 초점 복귀도 취소한다.
  const closeDetail = useCallback(() => {
    const id = selectedCardRef.current === `place-card-${selectedIdRef.current}` ? selectedCardRef.current : null;
    selectDetail(null);
    if (id) {
      closeFocusFrameRef.current = requestAnimationFrame(() => {
        closeFocusFrameRef.current = null;
        document.getElementById(id)?.focus({ preventScroll: true });
      });
    }
  }, [selectDetail]);
  useEffect(() => cancelCloseFocus, [cancelCloseFocus]);
  const [mapMoved, setMapMoved] = useState(false);
  const [mapReady, setMapReady] = useState(false);
  // 데스크톱 전용 — 목록 열을 접어 지도를 넓힌다. 모바일은 목록이 항상 지도 아래에 있다.
  const [listOpen, setListOpen] = useState(() => true);
  const [regionSheetOpen, setRegionSheetOpen] = useState(false);
  // KhSheet 는 onClose 가 바뀔 때마다 패널로 포커스를 옮긴다 — closeFilterSheet 와 같은 이유로 고정한다
  const closeRegionSheet = useCallback(() => setRegionSheetOpen(false), []);
  const isMobile = useMediaQuery(MOBILE_QUERY);
  const mapDivRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<PlaceMap | null>(null);
  const markersRef = useRef<Map<string, MapPin>>(new Map());
  const clustererRef = useRef<ReturnType<typeof createPinClusterer> | null>(null);
  const overlayMarkersRef = useRef<MapPin[]>([]);
  const [mapFailed, setMapFailed] = useState(false);
  const sentinelRef = useRef<HTMLDivElement>(null);
  const toolbarRef = useRef<HTMLDivElement>(null);
  const hasMapKey = placeMapEnabled();

  /*
   * 좁은 화면 배치 — listFirst 는 목록이 먼저고 지도는 「지도 보기」로 연다. 지도 스크립트는 처음 열 때
   * 부르고(mapRequested), 한 번 부르면 되돌리지 않는다. 지도 div 는 늘 마운트하고 CSS 로만 숨긴다.
   * 넓은 화면과 mapSplit 도 지도 자리의 「지도 보기」를 직접 누른 뒤에 부른다.
   */
  const layout = parseMobileLayout(search);
  const listFirst = isMobile && layout === 'listFirst';
  const [mobileView, setMobileView] = useState<'list' | 'map'>(() => hasMapKey ? restored?.mobileView ?? 'list' : 'list');
  const mapHidden = listFirst && mobileView === 'list';
  const [mapRequested, setMapRequested] = useState(() => !listFirst || restored?.mobileView === 'map');
  if (!mapRequested && !listFirst) setMapRequested(true);
  // 지도 상태로 들어간 횟수 — 들어갈 때마다 한 번 결과에 맞춰 지도를 맞춘다
  const [mapEntry, setMapEntry] = useState(0);
  // 지도 상태의 지도 높이 = 화면 높이 − 툴바 아래끝(문서 좌표). 들어갈 때 재고 맨 위로 올린다
  const [mapTop, setMapTop] = useState(0);
  useEffect(() => { if (mobileView === 'map') setMapTop(Math.round((toolbarRef.current?.getBoundingClientRect().bottom ?? 0) + window.scrollY)); }, [mobileView, isMobile]);
  const listScrollRef = useRef(restored?.listScrollY ?? 0);
  const savedCameraRef = useRef(restored?.mapCamera ?? null);
  const captureCamera = () => {
    const map = mapRef.current; const view = map?.view();
    if (map && view) savedCameraRef.current = { lat: view.lat, lng: view.lng, zoom: map.zoom() };
    return savedCameraRef.current;
  };
  const enterMapView = () => {
    listScrollRef.current = window.scrollY;
    setMapTop(Math.round((toolbarRef.current?.getBoundingClientRect().bottom ?? 0) + window.scrollY));
    setMobileView('map');
    setMapRequested(true);
    setMapEntry((n) => n + 1);
    window.scrollTo(0, 0);
  };
  const leaveMapView = () => {
    captureCamera();
    setMobileView('list');
    // 목록이 다시 펼쳐진 뒤 보던 자리로
    requestAnimationFrame(() => window.scrollTo(0, listScrollRef.current));
  };
  const [filterSheetOpen, setFilterSheetOpen] = useState(false);
  // KhSheet 는 onClose 가 바뀔 때마다 패널로 포커스를 옮긴다 — 고정해야 칩을 누른 뒤 포커스가 칩에 남는다
  const closeFilterSheet = useCallback(() => setFilterSheetOpen(false), []);
  /*
   * 오버레이(음식·쇼핑·숙박)는 지도 위에만 그려지고 질의도 지도 범위가 있어야 나간다.
   * 목록 상태에서 켜면 지도로 넘어가 시트를 닫는다. 지도 키가 없으면 돌아올 버튼이 없어 넘어가지 않는다.
   * 넓은 화면은 켜는 순간 다이얼로그를 닫는다 — 뒤 가림막(먹빛·흐림)이 지도 반응을 가린다.
   */
  const toggleOverlay = (c: string) => {
    const turningOn = overlay !== c;
    setOverlay(turningOn ? c : null);
    if (turningOn && !isMobile) {
      closeFilterSheet();
    } else if (turningOn && hasMapKey && mapHidden) {
      enterMapView();
      closeFilterSheet();
    }
  };

  const autoRegionRef = useRef(restored?.autoRegion ?? false);
  const courseIntent = lang === 'ko' && category == null && keepWordsFor !== keyword && Boolean(itineraryRegion(keyword));
  const courseTextRegion = courseIntent ? itineraryRegion(keyword) : null;
  const courseTextOnly = courseIntent && (autoRegionRef.current || (!sidoCode && !areaCode && !sigunguCode));
  const [courseNameFallbackFor, setCourseNameFallbackFor] = useState<string | null>(null);
  const courseArea = courseTextOnly && courseNameFallbackFor !== keyword ? itineraryArea(keyword) : null;
  const query: AttractionQuery = useMemo(
    () => ({
      view: 'map' as const,
      keyword: courseArea ? undefined : courseTextRegion || keyword || undefined,
      lang,
      // 두 축을 같이 보내지 않는다 — 어느 쪽이 이기는지 서버도 호출자도 모른다 (ADR-0071 §9)
      areaCode: courseTextOnly || sidoCode ? undefined : (areaCode ?? undefined),
      sidoCode: courseArea?.sidoCode ?? (courseTextOnly ? undefined : sidoCode ?? undefined),
      sigunguCode: courseArea?.sigunguCode ?? (courseTextOnly ? undefined : sigunguCode ?? undefined),
      // 분류를 안 고르면 관광 분류 전체 — 음식·쇼핑은 목록에 올리지 않는다.
      // 검색어가 있으면 끝나지 않은 행사도 더한다 — 「보령 머드축제」를 친 사람이 0건을 받지 않게 (ADR-0071 §5)
      // 전통시장도 더한다 — 「광명시장」을 친 사람이 시장을 받게. 쇼핑(상점)은 더하지 않는다.
      category: courseIntent ? 'course' : category ?? (keyword ? [...SIGHT_CATEGORIES, EVENT_CATEGORY, MARKET_CATEGORY, ...(itineraryIntent(keyword) ? ['course'] : [])] : SIGHT_CATEGORIES).join(','),
      lat: geo?.lat,
      lng: geo?.lng,
      radiusKm: geo?.radiusKm,
      sort: category === EVENT_CATEGORY ? 'eventStart' : geo ? 'distance' : 'relevance',
      eventStatus:
        category === EVENT_CATEGORY
          ? (listEventStatus ?? 'NOT_ENDED')
          : !courseIntent && category == null && keyword
            ? 'NOT_ENDED'
            : undefined,
      // 속성(휴무·주차·반려동물 등)은 관광지 축이라 행사에는 뜻이 없다 — 행사 목록에서는 칩도 조건도 뺀다.
      // 고른 칩은 남겨 두어 행사 칩을 풀면 다시 걸린다
      ...(category === EVENT_CATEGORY ? {} : attributeQuery(attributes)),
      exact: (exactFor != null && exactFor === keyword) || undefined,
      keepConditionWords: (keepWordsFor != null && keepWordsFor === keyword) || undefined,
      skipCondition:
        skipConditions != null && skipConditions.for === keyword && skipConditions.params.length > 0
          ? skipConditions.params
          : undefined,
      page,
      size: 30,
    }),
    [courseArea?.sidoCode, courseArea?.sigunguCode, courseTextRegion, courseTextOnly, courseIntent, keyword, exactFor, keepWordsFor, skipConditions, lang, areaCode, sidoCode, sigunguCode, category, listEventStatus, geo, attributes, page],
  );

  const { data, isLoading, isError, isFetching, refetch } = useQuery({
    queryKey: ['place-attractions', query],
    // 건수는 첫 쪽만 센다 — 다음 쪽은 조건이 같아 건수도 같고, 세면 쪽마다 집계 요청이 는다.
    // query 에 넣지 않는 이유: 뽑기가 query 를 그대로 펼쳐 쓰는데 거기서는 건수가 필요 없다.
    queryFn: () => searchAttractions(query.page === 0 && query.category !== EVENT_CATEGORY ? { ...query, facets: true } : query),
    staleTime: 60_000,
    // 이 목록이 이 페이지의 본문이다. 한 번 실패했다고 '결과 없음' 을 띄우면 200 응답에
    // '찾을 수 없음' 문구가 실려 크롤러에게 Soft 404 로 읽힌다 (2026-08-22 구글 실측:
    // 렌더된 본문이 'No results found' 한 줄이었다). 기본 retry 1 로는 배포 중 재기동
    // 한 번을 못 넘긴다.
    retry: 3,
    retryDelay: (attempt) => Math.min(1000 * 2 ** attempt, 8000),
  });

  /*
   * 계측 한 벌 (ADR-0095) — 검색 조건이 바뀔 때마다 새 view. 마커 리스너는 ref 로 읽는다:
   * viewId 를 마커 동기화 effect 의 의존성에 넣으면 쪽을 넘길 때마다 마커를 전부 다시 만든다.
   */
  // eslint-disable-next-line react-hooks/exhaustive-deps -- query 가 바뀔 때만 새 한 벌이다
  const viewId = useMemo(() => newViewId(), [query]);
  const viewIdRef = useRef(viewId);
  // 행정구역 전체 코드 — 지역 페이지(PLACE_REGION)와 같은 체계. 시군구가 있으면 시도+시군구, 시도가 없으면 빈 값
  const screenRef = sidoCode ? sidoCode + (sigunguCode ?? '') : '';
  const screenRefRef = useRef(screenRef);
  useEffect(() => {
    viewIdRef.current = viewId;
    screenRefRef.current = screenRef;
  }, [viewId, screenRef]);
  // 로그인 복귀의 찜 마저 하기 — 화면에 한 번. 별마다 두지 않는다
  const resumeNotice = useResumeFavoriteIntent({ screenType: 'PLACE_HUB', screenRef, viewId }, lang);
  // 게스트 별이 로그인으로 가기 직전에 부른다 — 돌아오면 이 조건·선택으로 다시 그린다
  const hubSnapshot = () => ({
      keyword, exactFor, keepWordsFor, skipConditions, category, attributes: [...attributes], areaCode, sidoCode, sigunguCode,
      autoRegion: autoRegionRef.current, geo, listEventStatus, selectedId, page,
      mobileView, mapCamera: captureCamera(), listScrollY: listScrollRef.current,
    });
  const saveHubState = () => writePlaceHubState(hubSnapshot());
  const saveDetailReturn = (focusId = selectedId ? `place-card-${selectedId}` : null) => {
    let snapshotEntryKey = returnEntryKey;
    if (entryKey === 'default' && !snapshotEntryKey) {
      snapshotEntryKey = `place-${Date.now()}-${Math.random().toString(36).slice(2)}`;
      try {
        window.history.replaceState({ ...window.history.state, placeHubEntry: snapshotEntryKey }, '');
      } catch { return; }
    }
    writePlaceDetailReturn({
      entryKey: snapshotEntryKey, path: pathname + search, hub: { ...hubSnapshot(), selectedId: null },
      scrollY: window.scrollY, listScrollTop: document.querySelector('.place-list')?.scrollTop ?? 0, focusId,
    });
  };
  // 화면을 떠날 때 아직 안 보낸 것을 흘린다 — 그 순간의 fetch 는 취소된다.
  useEffect(installFlushOnLeave, []);
  // 허브 세션 시작 — 세션당 한 번. 마운트 시점에는 시도가 없어(자동 선택은 지역 자료 도착 뒤) screenRef 가 빈 값이다.
  // 착지가 아니라 마운트 때 발화해 「허브·속성 랜딩을 연 세션」을 센다 — 모든 place 세션은 부팅 때의 place-entry 가 센다(같은 세션에서 place-hub ⊆ place-entry).
  useEffect(() => {
    if (!claimSessionStart()) return;
    track('SESSION_START', { entityType: 'PAGE', entityId: 'place-hub', screenType: 'PLACE_HUB', screenRef: '' }, viewIdRef.current);
  }, []);

  /*
   * SEARCH 는 결과가 도착한 view 마다 한 번(0건 포함). 무엇이 질의를 바꿨는지는 조작 시점에 ref 로
   * 남겼다가 여기서 소비한다 — 필드 diff 로 역추론하지 않는다. ref 가 비어 있으면 첫 질의는 `landing`,
   * 그 뒤는 안전망 `other`. 실패(isError)는 보내지 않는다 — 실패한 제출은 분모가 아니다.
   * 이 effect 는 자동 시도 선택 effect 보다 앞에 둔다 — 같은 커밋에서 그쪽이 먼저 `initial` 을 심으면
   * 시도 없는 첫 질의(landing)가 그 값을 가져간다.
   */
  const triggerRef = useRef<SearchTrigger | null>(restored ? 'restore' : null);
  // 지금 걸린 시도가 첫 진입 자동 선택이면 참 — 검색어는 그 지역에 묶지 않고 전국에서 찾는다.
  // 「경주 중앙시장」을 쳤는데 서울 카드만 나오면 검색이 안 되는 것처럼 보인다. 사람이 고른 지역은 그대로 둔다.

  /** 자동으로 걸린 시도를 푼다. 풀었으면 바꾼 상태 필드 이름(계측 changed)을 돌려준다 */
  const releaseAutoRegion = useCallback((): string[] => {
    if (!autoRegionRef.current) return [];
    autoRegionRef.current = false;
    setSidoCode(null);
    setSigunguCode(null);
    setAreaCode(null);
    return ['sidoCode', 'sigunguCode'];
  }, []);
  const landingTag = preset ? `${preset.seo.code}/${preset.seo.attr}` : null;
  const changedRef = useRef<string[]>([]);
  const sentViewRef = useRef<string | null>(null);
  const hasSearchedRef = useRef(false);
  useEffect(() => {
    if (!data || isError || sentViewRef.current === viewId) return;
    sentViewRef.current = viewId;
    const trigger: SearchTrigger = triggerRef.current ?? (hasSearchedRef.current ? 'other' : 'landing');
    const changed = changedRef.current;
    triggerRef.current = null;
    changedRef.current = [];
    hasSearchedRef.current = true;
    track(
      'SEARCH',
      {
        entityType: 'SEARCH',
        entityId: keyword || '*',
        screenType: 'PLACE_HUB',
        screenRef,
        sectionId: 'ATTRACTION_LIST',
        // 기기 좌표(lat·lng)는 싣지 않는다. 검색어는 entityId 가 원본이고 payload 에는 `term` 으로 한 번 더 —
        // Streams 키워드 지표는 SEARCH 대상이면 entityId 로 묶는다(`AnalyticsStreamTopology.keywordOf`).
        payload: {
          trigger,
          changed,
          term: keyword,
          category,
          attributes: [...attributes],
          sido: sidoCode,
          sigungu: sigunguCode,
          radiusKm: geo?.radiusKm,
          page,
          total: data.totalElements,
          correctedKeyword: data.correctedKeyword,
          // 속성 랜딩에서 연 화면 — 라우트가 살아 있는 동안의 모든 SEARCH 에 싣는다(조건을 바꾼 뒤에도)
          ...(landingTag ? { landing: landingTag } : {}),
        },
      },
      viewId,
    );
  }, [data, isError, viewId, keyword, category, attributes, sidoCode, sigunguCode, geo, page, screenRef, landingTag]);

  // ─── 모바일 무한 스크롤 누적 — page 를 뺀 검색 조건이 바뀌면 처음부터 다시 쌓는다.
  // effect 가 아니라 렌더 중 조정(React 'adjusting state during render')이다 —
  // effect 를 거치면 프레임 하나 늦게 그려지고 set-state-in-effect 계단식 렌더가 된다.
  const baseKey = useMemo(() => JSON.stringify({ ...query, page: 0, courseDuration: courseIntent ? requestedDuration(keyword) : null }), [query, courseIntent, keyword]);
  const cameraSearchRef = useRef(baseKey);
  if (cameraSearchRef.current !== baseKey) { savedCameraRef.current = null; cameraSearchRef.current = baseKey; }
  const [store, setStore] = useState<{
    key: string;
    data: AttractionSearchResult | null;
    items: Attraction[];
  }>({ key: baseKey, data: null, items: [] });
  if (data && (store.key !== baseKey || store.data !== data)) {
    const prev = store.key === baseKey ? store.items : [];
    setStore({ key: baseKey, data, items: mergePages(prev, prioritizeCourseDuration(data.attractions, courseIntent ? requestedDuration(keyword) : null), data.currentPage) });
  }

  /*
   * 속성 랜딩의 N·기준일 — 프리셋 조건의 첫 결과에서 한 번만 잡는다(facet 이 아니라 totalElements).
   * 프리렌더와 같은 질의라 같은 값이 나온다. 조건을 바꾼 뒤의 결과로는 다시 계산하지 않는다.
   */
  const [presetBaseKey] = useState(baseKey);
  const [landingFirst, setLandingFirst] = useState<{ count: number; asOf: string | null } | null>(null);
  if (preset && landingFirst == null && data && data.currentPage === 0 && baseKey === presetBaseKey) {
    setLandingFirst({ count: data.totalElements, asOf: landingAsOf(data.attractions) });
  }

  /*
   * 속성 칩 건수 — 첫 쪽 응답에만 온다. 다음 쪽(건수 없이 요청)을 받아도 앞 값을 둔다.
   * 조건을 바꾼 뒤 새 첫 쪽이 오기 전까지도 앞 값을 둔다 — 칩 숫자가 비었다 찼다 하면
   * 칩 폭이 흔들린다. 새 첫 쪽이 건수 없이 오면(집계 실패·시간 초과) 숫자 없이 그린다.
   */
  const [facetStore, setFacetStore] = useState<{ data: AttractionSearchResult | null; facets: AttributeFacets | null }>(
    { data: null, facets: null },
  );
  if (data && data.currentPage === 0 && facetStore.data !== data) {
    setFacetStore({ data, facets: data.attributeFacets ?? null });
  }
  const facets = facetStore.facets;
  // 모바일 복원의 보류한 선택 — 첫 쪽이 오면 그 안에 있을 때만 연다. 실패면 버린다
  if (pendingSelectId != null && ((data && data.currentPage === 0) || isError)) {
    setPendingSelectId(null);
    if (data?.attractions.some((a) => a.id === pendingSelectId)) selectDetail(pendingSelectId);
  }
  /*
   * 검색어에서 읽은 속성 조건 — 응답에서 파생한 표시 상태다. `attributes` 에 넣지 않는다: 그건 질의 입력이라
   * 넣으면 같은 검색어로 요청이 한 번 더 나가고, 해석을 끌 때도 칩 조건으로 남는다.
   */
  const interpretedConditions = useMemo(() => data?.interpretedConditions ?? [], [data]);
  const interpreted = useMemo(
    () => interpretedConditions.map((c) => ({ param: c.param, ids: interpretedChipIds(c) })).filter((c) => c.ids.length > 0),
    [interpretedConditions],
  );
  const interpretedIds = useMemo(() => new Set(interpreted.flatMap((c) => c.ids)), [interpreted]);
  const shownAttributes = useMemo(() => new Set([...attributes, ...interpretedIds]), [attributes, interpretedIds]);
  /** 해석 하나를 끈다 — 그 param 만 다음 질의의 skipCondition 에 더한다. 나머지 해석은 해석으로 남는다 */
  const skipInterpreted = (param: string) =>
    setSkipConditions((prev) => {
      const kept = prev != null && prev.for === keyword ? prev.params : [];
      return { for: keyword, params: kept.includes(param) ? kept : [...kept, param] };
    });
  const toggleAttribute = (id: AttributeChipId) => {
    const byInterpretation = interpreted.find((c) => c.ids.includes(id));
    if (byInterpretation && !attributes.has(id)) {
      triggerRef.current = 'relax';
      changedRef.current = ['skipCondition', 'attributes', 'page'];
      skipInterpreted(byInterpretation.param);
      setPage(0);
      return;
    }
    triggerRef.current = 'attribute';
    changedRef.current = ['attributes', 'page'];
    setAttributes((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
    setPage(0);
  };
  const toggleAttributeShortcut = (shortcut: AttributeShortcut) => {
    const enable = !attributeShortcutSelected(shownAttributes, shortcut);
    const touched = new Set([...shortcut.ids, ...shortcut.excludes]);
    // The shortcut owns these parameters explicitly, including conditions read from the search text.
    const overridden = interpreted.filter(condition => condition.ids.some(id => touched.has(id)));
    overridden.forEach(condition => skipInterpreted(condition.param));
    triggerRef.current = 'attribute';
    changedRef.current = overridden.length > 0 ? ['attributes', 'skipCondition', 'page'] : ['attributes', 'page'];
    setAttributes(previous => applyAttributeShortcut(previous, shortcut, enable));
    setPage(0);
  };
  // 목록·마커의 단일 원본 — 모바일은 누적분, 데스크톱은 현재 페이지.
  // useMemo — 매 렌더 새 배열이면 마커 동기화 effect 가 키 입력마다 돈다.
  const attractions = useMemo(
    () => isMobile ? (store.key === baseKey ? store.items : []) : prioritizeCourseDuration(data?.attractions ?? [], courseIntent ? requestedDuration(keyword) : null),
    [isMobile, store, baseKey, data, courseIntent, keyword],
  );
  const [returnPositionRestored, setReturnPositionRestored] = useState(false);
  const [returnBaseKey] = useState(baseKey);
  useEffect(() => {
    if (!detailReturn || returnPositionRestored) return;
    if (baseKey !== returnBaseKey) { setReturnPositionRestored(true); return; }
    if (isLoading || isError || !data) return;
    if (isMobile && page < Math.min(detailReturn.hub.page, data.totalPages - 1)) {
      setPage(page + 1);
      return;
    }
    const frame = requestAnimationFrame(() => {
      setReturnPositionRestored(true);
      const card = detailReturn.focusId ? document.getElementById(detailReturn.focusId) : null;
      card?.focus({ preventScroll: true });
      const pane = document.querySelector('.place-list');
      if (pane) pane.scrollTop = detailReturn.listScrollTop;
      window.scrollTo(0, detailReturn.scrollY);
    });
    return () => cancelAnimationFrame(frame);
  }, [detailReturn, isMobile, page, data, isLoading, isError, attractions, baseKey, returnBaseKey, returnPositionRestored]);
  // 첫 화면 사진 두 장만 먼저 받는다 — 카드 순번이 아니라 사진 순번이다(사진 없는 카드는 받을 것이 없다)
  const eagerPhotoIds = useMemo(
    () => new Set(attractions.filter((a) => a.thumbnailUrl ?? a.imageUrl).slice(0, 2).map((a) => a.id)),
    [attractions],
  );

  // 센티널이 보이면 다음 페이지. 로딩 중에는 붙이지 않아 중복 요청이 없고,
  // 데이터가 오면 effect 가 다시 붙어 다음 구간을 기다린다.
  const hasIO = typeof IntersectionObserver !== 'undefined';
  const totalPages = data?.totalPages ?? 0;
  useEffect(() => {
    if (!isMobile || !hasIO || isLoading || (detailReturn && !returnPositionRestored)) return;
    const el = sentinelRef.current;
    if (!el || nextPage(page, totalPages) == null) return;
    const io = new IntersectionObserver(
      (entries, obs) => {
        if (!entries.some((e) => e.isIntersecting)) return;
        obs.disconnect(); // 한 번만 — 연타로 여러 페이지를 건너뛰지 않는다
        triggerRef.current = 'page';
        changedRef.current = ['page'];
        setPage((p) => nextPage(p, totalPages) ?? p);
      },
      { rootMargin: '480px 0px' },
    );
    io.observe(el);
    return () => io.disconnect();
  }, [isMobile, hasIO, isLoading, page, totalPages, baseKey, detailReturn, returnPositionRestored]);

  const { data: sidoRegions } = useQuery({
    queryKey: ['administrative-regions', 'SIDO', lang],
    queryFn: () => fetchAdministrativeRegions({ level: 'SIDO', lang }),
    staleTime: 30 * 60_000,
  });
  // 자료가 들어오면 지역 트리거로, 아직이면 이전 광역 선택으로. 두 축을 동시에 노출하지 않는다.
  const hasRegionAxis = (sidoRegions?.length ?? 0) > 0;

  // 시군구 이름 — 지역 트리거 라벨(두 폭 공통, "서울 · 강남구")과 0건 화면 문구가 쓴다.
  // RegionSheet 와 같은 캐시 키라 시트에서 시군구를 골랐으면 요청이 늘지 않는다
  const { data: sigunguRegions } = useQuery({
    queryKey: ['administrative-regions', 'SIGUNGU', sidoCode, lang],
    queryFn: () => fetchAdministrativeRegions({ level: 'SIGUNGU', parent: sidoCode!, lang }),
    enabled: sidoCode != null && (isMobile || sigunguCode != null),
    staleTime: 30 * 60_000,
  });
  const regionName = (r?: AdministrativeRegion | null) => (r ? (lang === 'en' && r.nameEn) || r.name : null);
  const selectedSidoName = regionName((sidoRegions ?? []).find((r) => r.code === sidoCode));
  const selectedSigunguName = sigunguCode
    ? regionName((sigunguRegions ?? []).find((r) => r.code.slice(2) === sigunguCode))
    : null;
  const regionTriggerLabel = selectedSidoName
    ? selectedSigunguName
      ? `${selectedSidoName} · ${selectedSigunguName}`
      : selectedSidoName
    : UI[lang].allRegions;
  /*
   * 시도를 아직 안 고른 첫 화면 (ADR-0071 §3 — 탐색의 축이 지역이다).
   *
   * 이 상태에서 전국 관광지 30건을 흩뿌리면 마커가 아무 의미도 없다 — 6만 곳 중 30개를
   * 무작위로 본 셈이라 고를 근거가 안 된다. 대신 **시도 자체를 마커로** 보여 "어디부터
   * 볼지"를 지도에서 고르게 한다. 검색어나 내 주변을 쓰면 그건 명시적 의도라 비켜준다.
   */
  const pickingRegion = hasRegionAxis && !sidoCode && !keyword && !geo;

  /*
   * 메타 — 허브는 고정 문구, 속성 랜딩은 landingMeta(프리렌더와 같은 함수). 랜딩의 지역 행은 프리셋 코드로
   * 찾는다(사람이 지역을 바꿔도 제목은 랜딩 그대로다). 행이 오기 전에는 빈 title 로 프리렌더 메타를 덮지 않는다.
   * noindex 는 프리렌더와 같은 규칙이고, 첫 결과 전에는 모르는 값이라 통과로 세지 않는다.
   */
  const { data: landingSigungus } = useQuery({
    queryKey: ['administrative-regions', 'SIGUNGU', preset?.sidoCode ?? null, lang],
    queryFn: () => fetchAdministrativeRegions({ level: 'SIGUNGU', parent: preset!.sidoCode, lang }),
    enabled: preset != null,
    staleTime: 30 * 60_000,
  });
  const landingSido = preset ? (sidoRegions ?? []).find((r) => r.code === preset.sidoCode) : undefined;
  const landingSigungu = preset ? (landingSigungus ?? []).find((r) => r.code === preset.seo.code) : undefined;
  const landingCopy =
    preset && landingSido && landingSigungu
      ? landingMeta(lang, landingSido, landingSigungu, preset.seo.attr, landingFirst ?? {})
      : null;
  const landingNoindex =
    !PLACE_LANDINGS_INDEXABLE || preset?.retired === true || landingFirst == null || landingFirst.count < PLACE_LANDING_MIN_RESULTS;
  const seoMeta = placeHubMeta(lang);
  const seoCanonical = placeUrl(lang);
  useSeo(
    preset
      ? {
          title: landingCopy?.title ?? '',
          description: landingCopy?.description,
          canonical: preset.seo.canonical,
          image: ogCardUrl(PLACE_ORIGIN, 'place'),
          lang,
          noindex: landingNoindex,
        }
      : {
          title: seoMeta.title,
          description: seoMeta.description,
          canonical: seoCanonical,
          lang,
          alternates: placeHreflangAlternates(''),
          feeds: [placeFeed(lang)],
          jsonLd: [collectionPageJsonLd(lang, seoMeta, seoCanonical, { name: placeBrand(lang), url: PLACE_ORIGIN })],
        },
  );

  /**
   * 지역 선택 — 지역 시트와 지도의 시도 마커가 같은 경로를 쓴다.
   * `trigger` 는 첫 진입 자동 선택(`initial`)과 사람의 선택(`region`)을 가른다 — 기준선은 전자를 필터 적용에 넣지 않는다.
   */
  const selectRegion = useCallback(
    (
      next: { sidoCode: string | null; sigunguCode: string | null; region?: AdministrativeRegion } | AdministrativeRegion,
      trigger: 'initial' | 'region',
    ) => {
      const region = 'level' in next ? next : next.region;
      const nextSido = 'level' in next ? next.code : next.sidoCode;
      const nextSigungu = 'level' in next ? null : next.sigunguCode;
      triggerRef.current = trigger;
      changedRef.current = ['sidoCode', 'sigunguCode'];
      autoRegionRef.current = trigger === 'initial';
      setSidoCode(nextSido);
      setSigunguCode(nextSigungu);
      setAreaCode(null);
      setGeo(null);
      setPage(0);
      selectDetail(null);
      // 고른 레벨이 화면의 축이다 — 그 레벨의 줌으로 옮긴다 (ADR-0071 §4)
      const map = mapRef.current;
      if (map && region?.latitude != null && region.longitude != null) {
        map.setView({ lat: region.latitude, lng: region.longitude }, region.level === 'SIDO' ? MAX_ZOOM_BY_LEVEL.SIDO : MAX_ZOOM_BY_LEVEL.SIGUNGU);
        setMapMoved(false);
      }
    },
    [selectDetail],
  );

  /*
   * 첫 진입은 **시도 하나를 고른 상태**로 시작한다 (ADR-0071 §3).
   * 좌표를 얻으면 그 위치의 시도로, 못 얻으면 서울로.
   *
   * 한 번만 돈다 — 사용자가 "전체"로 되돌린 뒤 다시 낚아채면 조작을 빼앗는 셈이다.
   * 검색어를 들고 들어온 경우(공유 링크 등)도 비켜준다. 그건 이미 명시된 의도다.
   */
  // 되살린 화면·랜딩 프리셋은 이미 정해진 조건이다 — 자동 선택이 덮지 않는다
  const autoPickedRef = useRef(restored != null || preset != null);
  // 위치 권한 창에 답하기 전에 검색하거나 지역을 고를 수 있다 — 늦게 온 위치가 그 조건을 덮지 않게 그 순간의 값을 본다
  const hasConditionRef = useRef(false);
  useEffect(() => {
    hasConditionRef.current = Boolean(sidoCode || keyword || geo);
  }, [sidoCode, keyword, geo]);
  useEffect(() => {
    if (autoPickedRef.current || !hasRegionAxis || sidoCode || keyword || geo) return;
    const regions = sidoRegions ?? [];
    if (regions.length === 0) return;
    autoPickedRef.current = true;

    const pick = (region?: AdministrativeRegion | null) => {
      if (hasConditionRef.current) return;
      const target = region ?? regions.find((r) => r.code === DEFAULT_SIDO_CODE) ?? regions[0];
      if (target) selectRegion(target, 'initial');
    };
    if (!navigator.geolocation) {
      pick(null);
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => pick(nearestRegion(regions, pos.coords.latitude, pos.coords.longitude)),
      () => pick(null),                       // 거부·실패는 정상 경로다 — 기본 시도로 간다
      { timeout: GEO_TIMEOUT_MS, maximumAge: 10 * 60_000 },
    );
  }, [hasRegionAxis, sidoCode, keyword, geo, sidoRegions, selectRegion]);

  /*
   * 0건 화면의 조건 해제. 후보는 상태가 아니라 실제 질의에 실린 사용자 조건(relaxConditions)이다.
   * 지역 해제는 selectRegion 을 쓰지 않는다 — 그 함수는 반경까지 풀고 trigger 를 region 으로 덮는다.
   * 상태를 바꾸기 전에 autoPickedRef 를 세운다: 해제로 시도가 비면 첫 진입 자동 선택이 다시 돌아
   * 시도를 고르고 trigger 를 initial 로 덮는다.
   */
  const relaxable = relaxConditions({
    keyword, category, listEventStatus, attributes, areaCode, sidoCode, sigunguCode, geo, interpreted,
  });
  /** 조건 하나를 풀고 바꾼 상태 필드 이름(계측 changed)을 돌려준다. */
  const releaseCondition = (c: RelaxCondition): string[] => {
    switch (c.kind) {
      case 'keyword':
        setKeyword('');
        setKeywordInput('');
        setExactFor(null);
        return ['keyword'];
      case 'category':
        // 분류 칩과 같다 — 행사에서 풀면 남아 있던 속성 칩이 다시 질의에 붙는다
        setCategory(null);
        setListEventStatus(null);
        return ['category', 'listEventStatus'];
      case 'eventStatus':
        setListEventStatus(null);
        return ['listEventStatus'];
      case 'attribute':
        setAttributes((prev) => {
          const next = new Set(prev);
          next.delete(c.id);
          return next;
        });
        return ['attributes'];
      case 'interpreted':
        skipInterpreted(c.param);
        return ['skipCondition', 'attributes'];
      case 'region':
        // 한 단계 위로 — 반경(geo)과 지도는 그대로 둔다
        if (c.level === 'sigungu') {
          setSigunguCode(null);
          return ['sigunguCode'];
        }
        if (c.level === 'sido') {
          setSidoCode(null);
          setSigunguCode(null);
          setAreaCode(null);
          return ['sidoCode', 'sigunguCode', 'areaCode'];
        }
        setAreaCode(null);
        return ['areaCode'];
      case 'geo':
        setGeo(null);
        return ['geo'];
    }
  };
  /** 「모두 해제」는 후보를 하나씩 같은 규칙으로 풀고, 질의에 안 실리던 속성(행사 분류)까지 비운다. */
  const relax = (targets: RelaxCondition[], clearAllAttributes = false) => {
    autoPickedRef.current = true;
    const changed = targets.flatMap(releaseCondition);
    if (clearAllAttributes && attributes.size > 0) {
      setAttributes(new Set());
      changed.push('attributes');
    }
    triggerRef.current = 'relax';
    changedRef.current = [...new Set(changed), 'page'];
    setPage(0);
  };
  const searchExact = () => {
    autoPickedRef.current = true;
    triggerRef.current = 'relax';
    changedRef.current = ['exact', 'page'];
    setCorrectedBeforeExact(data?.correctedKeyword ? { for: keyword, corrected: data.correctedKeyword } : null);
    setExactFor(keyword);
    setPage(0);
  };
  /** 원래 검색어가 근거 없음으로 0건일 때 — exact 를 풀어 서버가 다시 교정하게 한다 */
  const searchCorrected = () => {
    autoPickedRef.current = true;
    triggerRef.current = 'relax';
    changedRef.current = ['exact', 'page'];
    setExactFor(null);
    setPage(0);
  };
  const keepConditionWords = () => {
    autoPickedRef.current = true;
    triggerRef.current = 'relax';
    changedRef.current = ['keepConditionWords', 'attributes', 'page'];
    setKeepWordsFor(keyword);
    setPage(0);
  };
  const interpretedLine = interpretedNotice(lang, interpretedConditions);
  const zeroByKeyword = data?.zeroReason === 'NO_EVIDENCE' || data?.zeroReason === 'NO_CONTENT';
  const relaxedSearch =
    data?.zeroReason === 'NO_MATCH_IN_CATEGORY' && data.relaxedKeyword && data.relaxedTotal
      ? { keyword: data.relaxedKeyword, total: data.relaxedTotal }
      : null;
  const searchRelaxed = (next: string) => {
    autoPickedRef.current = true;
    triggerRef.current = 'relax';
    changedRef.current = ['keyword', 'page'];
    setKeywordInput(next);
    setKeyword(next);
    setPage(0);
  };
  const correctedLink =
    query.exact && data?.zeroReason === 'NO_EVIDENCE' && correctedBeforeExact?.for === keyword
      ? correctedBeforeExact.corrected
      : null;
  const relaxLabel = (c: RelaxCondition): string => {
    switch (c.kind) {
      case 'keyword':
        return L.relaxKeyword;
      case 'category':
        return L.relaxCategory(L.categories[c.category] ?? c.category);
      case 'eventStatus':
        return L.relaxEventStatus(L.eventStatuses[c.status as ListEventStatus] ?? c.status);
      case 'attribute': {
        const chip = ATTRIBUTE_CHIPS.find((a) => a.id === c.id);
        return L.relaxAttribute(chip ? chip[lang] : c.id);
      }
      case 'interpreted': {
        const chip = ATTRIBUTE_CHIPS.find((a) => a.id === c.ids[0]);
        return L.relaxAttribute(chip ? chip[lang] : c.param);
      }
      case 'region':
        if (c.level === 'sigungu') return L.relaxRegion(selectedSigunguName ?? L.sigunguFallback);
        if (c.level === 'sido') return L.relaxRegion(selectedSidoName ?? L.sidoFallback);
        return L.relaxRegion(AREAS.find((a) => a.code === c.code)?.[lang] ?? c.code);
      case 'geo':
        return L.relaxGeo(String(Math.round(c.radiusKm * 10) / 10));
    }
  };

  const { data: selected } = useQuery({
    queryKey: ['place-attraction', selectedId],
    queryFn: () => fetchAttraction(selectedId!),
    enabled: selectedId != null,
  });

  /*
   * 선택한 지점의 좌표. 목록에 있으면 목록에서, 없으면 상세 응답에서 가져온다 —
   * 오버레이(음식·쇼핑) 마커를 누르면 그 장소는 목록에 없어서, 목록만 보면 지도가
   * 따라가지도 강조되지도 않았다. 팬과 강조가 같은 좌표를 봐야 둘이 어긋나지 않는다.
   */
  const selectedTarget = useMemo(() => {
    if (!selectedId) return null;
    const inList = attractions.find((a) => a.id === selectedId);
    if (inList) return { lat: inList.latitude, lng: inList.longitude };
    if (selected?.id === selectedId) return { lat: selected.latitude, lng: selected.longitude };
    return null;
  }, [selectedId, attractions, selected]);

  const retryFree = useRef(false);
  const mapIntent = useMapIntent();
  const mapNeeded = useMapNeeded(mapDivRef, hasMapKey && mapRequested && !mapFailed, mapIntent.requested);
  // 지도 초기화 (키 있을 때만 — 미설정이면 리스트-only). 좁은 화면 listFirst 는 「지도 보기」를 누른 뒤에
  useEffect(() => {
    if (!mapNeeded || mapFailed || !mapDivRef.current) return;
    const dispose = mountPlaceMap(mapDivRef.current, {
      lang,
      center: savedCameraRef.current ?? { lat: 36.5, lng: 127.8 },
      zoom: savedCameraRef.current?.zoom ?? 7,
      freeOnly: retryFree.current,
      onReady: (map) => {
        map.onUserMove(() => { setMapMoved(true); const view = map.view(); if (view) savedCameraRef.current = { lat: view.lat, lng: view.lng, zoom: map.zoom() }; });
        mapRef.current = map;
        setMapReady(true);
      },
      onError: () => { setMapFailed(true); setMobileView('list'); },
    });
    return () => {
      captureCamera();
      dispose();
      mapRef.current = null;
      clustererRef.current = null;
      markersRef.current = new Map();
      overlayMarkersRef.current = [];
      setMapReady(false);
    };
  }, [mapNeeded, mapFailed, lang]);

  // 클러스터 최대 줌에서 카드 목록으로 안내 — 지도가 더는 쪼개 주지 못하는 것을 목록이 보여준다
  const scrollCardIntoView = useCallback((id: string) => {
    setListOpen(true); // 접힌 목록(데스크톱)으로는 안내할 수 없다
    requestAnimationFrame(() => {
      document.getElementById(`place-card-${id}`)?.scrollIntoView({
        behavior: prefersReducedMotion() ? 'auto' : 'smooth',
        block: 'center',
      });
    });
  }, []);

  /*
   * 마커 동기화가 읽을 현재 선택. selectedId 를 그 effect 의 의존성에 넣으면 관광지를 고를
   * 때마다 마커를 전부 다시 만들고 클러스터가 새로 계산된다. 그래서 ref 로 넘긴다 —
   * 이 effect 를 **먼저** 선언해 같은 커밋에서 마커 동기화보다 앞서 돌게 한다.
   */
  useEffect(() => {
    selectedIdRef.current = selectedId;
  }, [selectedId]);
  // 숨긴 지도에는 맞추지 않는다 — 크기 0 으로 줌을 계산한다. 마커 동기화의 의존성에 넣지 않으려고 ref 로 넘긴다
  const mapHiddenRef = useRef(mapHidden);
  useEffect(() => {
    mapHiddenRef.current = mapHidden;
  }, [mapHidden]);

  // 결과 → 마커 동기화. 관광지 마커는 줌에 따라 클러스터로 묶는다 —
  // 모바일 무한 스크롤이 마커를 수백 개까지 쌓아 개별 핀만으로는 지도가 덮인다.
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;
    clustererRef.current?.set([]);
    markersRef.current.forEach((m) => m.remove());
    markersRef.current = new Map();

    // 지역 선택 화면 — 관광지 대신 시도를 찍는다. 클릭하면 그 시도로 들어간다.
    // 시도 카운트 원은 이미 묶은 수라 다시 묶지 않는다.
    if (pickingRegion) {
      const points: { lat: number; lng: number }[] = [];
      (sidoRegions ?? []).forEach((r) => {
        if (r.latitude == null || r.longitude == null) return;
        const position = { lat: r.latitude, lng: r.longitude };
        markersRef.current.set(r.code, map.addPin({
          position,
          title: `${(lang === 'en' && r.nameEn) || r.name} (${r.attractionCount ?? 0})`,
          text: String(r.attractionCount ?? 0),
          className: 'place-pin--count is-large',
          box: PIN_BOX,
          onClick: () => selectRegion(r, 'region'),
        }));
        points.push(position);
      });
      if (points.length > 0 && !mapHiddenRef.current) {
        if (savedCameraRef.current) map.setView(savedCameraRef.current, savedCameraRef.current.zoom);
        else map.fit(points, 56, MAX_SELECT_ZOOM);
        setMapMoved(false);
      }
      return;
    }

    if (attractions.length === 0) return;

    const pins: { id: string; position: { lat: number; lng: number }; pin: MapPin }[] = [];
    attractions.forEach((a) => {
      // 원천이 한반도 밖 좌표를 주는 레코드가 있다 (39/59,735). 그냥 찍으면 핀이 바다에
      // 서는 것으로 끝나지 않는다 — 화면 맞춤이 그 점까지 품어 **지도 전체가
      // 태평양까지 넓어진다.** 목록에는 남기고 지도에만 안 올린다.
      if (!isPlottable(a.latitude, a.longitude)) return;
      // 선택된 곳은 **강조된 채로 태어난다** — 마커를 다시 만든 뒤 강조를 덧입히면
      // 그 사이 한 프레임 동안 선택이 사라지고, 강조 effect 가 다시 돌 이유도 없다.
      const isSelected = a.id === selectedIdRef.current;
      const position = { lat: a.latitude, lng: a.longitude };
      const pin = map.addPin({
        position,
        title: a.title,
        className: isSelected ? PIN_ACTIVE : PIN,
        box: PIN_BOX,
        anchor: 'bottom',
        zIndex: isSelected ? 999 : 1,
        // 목록 핀 선택 — 노출 없는 클릭. viewId 는 ref 로 읽는다(이 effect 는 view 마다 돌지 않는다)
        onClick: () => {
          track(
            'CLICK',
            {
              entityType: 'ATTRACTION',
              entityId: a.id,
              screenType: 'PLACE_HUB',
              screenRef: screenRefRef.current,
              sectionId: 'ATTRACTION_LIST',
              payload: { source: 'map' },
            },
            viewIdRef.current,
          );
          selectDetail(a.id, `place-card-${a.id}`);
        },
      });
      markersRef.current.set(a.id, pin);
      pins.push({ id: a.id, position, pin });
    });

    clustererRef.current ??= createPinClusterer(map, {
      title: (count) => (lang === 'en' ? `${count} places` : `관광지 ${count}곳`),
      onClick: (members) => {
        // 최대 줌에서는 더 쪼개지지 않는다 — 지도 대신 카드 목록으로 안내한다
        if (map.zoom() >= MAX_SELECT_ZOOM) scrollCardIntoView(members[0].id);
        else {
          map.fit(members.map((m) => m.position), 48, MAX_SELECT_ZOOM);
          setMapMoved(true);
        }
      },
    });
    clustererRef.current.set(pins);

    // 새 검색(0페이지)만 화면을 다시 맞춘다 — 무한 스크롤로 페이지가 붙을 때마다
    // 맞추면 읽고 있던 지도가 계속 튄다.
    if (savedCameraRef.current && !mapHiddenRef.current) {
      map.setView(savedCameraRef.current, savedCameraRef.current.zoom);
    } else if ((!isMobile || page === 0) && !mapHiddenRef.current) {
      // 시도를 고른 상태면 그 레벨보다 더 당기지 않는다
      map.fit(pins.map((p) => p.position), 48, areaCode ? MAX_ZOOM_BY_LEVEL.SIDO : MAX_SELECT_ZOOM);
      setMapMoved(false);
    }
  }, [attractions, mapReady, areaCode, pickingRegion, sidoRegions, lang, selectRegion, selectDetail, scrollCardIntoView, isMobile, page]);

  /*
   * 지도 상태로 들어갈 때마다(첫 진입 포함) 지금 결과에 한 번 맞춘다 — 쪽 번호와 무관하다.
   * 지도 div 가 보이게 된 뒤 레이아웃이 끝나도록 다음 프레임에서 한다. 지역 고르기면 시도 마커에 맞춘다.
   */
  const fittedEntryRef = useRef(0);
  useEffect(() => {
    const map = mapRef.current;
    if (mapEntry === 0 || fittedEntryRef.current === mapEntry || mapHidden || !mapReady || !map) return;
    const raf = requestAnimationFrame(() => {
      fittedEntryRef.current = mapEntry;
      if (savedCameraRef.current) { map.setView(savedCameraRef.current, savedCameraRef.current.zoom); return; }
      const points = pickingRegion
        ? (sidoRegions ?? []).flatMap((r) => (r.latitude != null && r.longitude != null ? [{ lat: r.latitude, lng: r.longitude }] : []))
        : attractions.filter((a) => isPlottable(a.latitude, a.longitude)).map((a) => ({ lat: a.latitude, lng: a.longitude }));
      if (points.length === 0) return;
      map.fit(points, pickingRegion ? 56 : 48, !pickingRegion && areaCode ? MAX_ZOOM_BY_LEVEL.SIDO : MAX_SELECT_ZOOM);
      setMapMoved(false);
    });
    return () => cancelAnimationFrame(raf);
  }, [mapEntry, mapHidden, mapReady, pickingRegion, sidoRegions, attractions, areaCode]);

  /*
   * 오버레이가 켜져 있을 때만 지도 이동을 따라간다. 꺼져 있으면 상태를 건드리지 않는다 —
   * 지도를 움직일 때마다 setState 를 하면 오버레이를 안 쓰는 사람까지 리렌더 비용을 낸다.
   */
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady || !overlay) return;
    const sync = () => {
      const view = map.view();
      if (view) setMapView(view);
    };
    sync();
    return map.on('idle', sync);
  }, [overlay, mapReady]);

  const { data: overlayData } = useQuery({
    queryKey: ['place-overlay', overlay, mapView, lang],
    queryFn: () =>
      searchAttractions({
        lang,
        category: overlay!,
        lat: mapView!.lat,
        lng: mapView!.lng,
        radiusKm: mapView!.radiusKm,
        sort: 'distance',
        size: OVERLAY_SIZE,
      }),
    enabled: overlay != null && mapView != null,
    staleTime: 60_000,
  });

  /*
   * 오버레이 마커는 관광지 핀과 **모양으로** 구분한다. 색만 다르면 색각 이상에서 같아 보이고,
   * 이 지도는 두 종류가 항상 겹쳐 있는 화면이다.
   */
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;
    overlayMarkersRef.current.forEach((m) => m.remove());
    overlayMarkersRef.current = [];
    if (!overlay) return;
    (overlayData?.attractions ?? []).forEach((a) => {
      // 오버레이 핀 선택 — 목록 밖·노출 없는 클릭이지만 인기 집계에는 들어간다(MAP_OVERLAY)
      const onClick = () => {
        track(
          'CLICK',
          {
            entityType: 'ATTRACTION',
            entityId: a.id,
            screenType: 'PLACE_HUB',
            screenRef: screenRefRef.current,
            sectionId: 'MAP_OVERLAY',
            payload: { source: 'map' },
          },
          viewIdRef.current,
        );
        selectDetail(a.id, `place-card-${a.id}`);
      };
      overlayMarkersRef.current.push(map.addPin({
        position: { lat: a.latitude, lng: a.longitude }, title: a.title, className: 'place-pin--small', box: 24, zIndex: 0, onClick,
      }));
    });
  }, [overlay, overlayData, mapReady, selectDetail]);

  // 선택 → 지도가 **한 번의 팬**으로 따라간다. 이전의 fitBounds(주변 프레임) 뒤 1.5초 BOUNCE 는
  // 화면을 다시 맞춘 다음 마커가 또 움직이는 두 박자라 부자연스러웠다. 줌을 바꾸지 않고
  // panTo 만 하면 "여기가 어디 옆인지"의 맥락(현재 축척)도 그대로 남는다.
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady || !selectedTarget) return;
    if (map.zoom() > MAX_SELECT_ZOOM) map.setView(selectedTarget, MAX_SELECT_ZOOM);
    else map.moveTo(selectedTarget, !prefersReducedMotion());
    setMapMoved(false);
  }, [selectedTarget, mapReady]);

  /*
   * 선택 표시는 **다음 선택까지 남는다.** 잠깐 커졌다 돌아오는 강조는 시선을 옮기는 신호일
   * 뿐이라, 목록을 읽고 지도로 눈을 돌린 순간엔 이미 없다.
   *
   * 세 가지가 동시에 다르다 — 연지(인장) 색 / 1.4배 크기 / 발밑의 고리. 색만으로 말하지
   * 않는 이유는 색각 이상(2형)에서 정경 액션색(소나무·청자)과 연지가 붙어 보이기 때문이다.
   *
   * 고리는 클러스터러가 관리하지 않는 별도 마커다 — 선택한 핀이 무리에 삼켜져도 "그 자리"는
   * 지도에 남고, 줌인해 무리가 풀리면 핀이 강조된 채로 다시 나타난다. 목록이 바뀌어 마커가
   * 새로 만들어지는 경우는 동기화 쪽이 강조된 채로 만들고(selectedIdRef), 여기서는 매번
   * 선택 아닌 마커를 기본으로 되돌려 놓아 남은 강조가 없게 한다.
   */
  const stampedRef = useRef<string | null>(null);
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !mapReady) return;
    // 시도 선택 화면의 마커는 카운트 원이다 — 여기서 모양을 건드리면 그 원이 지워진다
    if (pickingRegion) return;

    // 찍힘은 **선택이 바뀔 때만** 재생한다 — 무한 스크롤로 마커가 다시 그려질 때마다
    // 도장을 다시 찍으면 가만히 있는 지도에서 핀 하나가 계속 튄다.
    // 선택이 풀린 것도 기록해야 같은 곳을 다시 고를 때 도장이 찍힌다.
    const lastStamped = stampedRef.current;
    stampedRef.current = selectedId;

    markersRef.current.forEach((marker, id) => {
      if (id === selectedId) return;
      marker.setZIndex(1);
      marker.setClassName(PIN);
    });
    if (!selectedId || !selectedTarget) return;

    // 누를 수 없는 핀이라 다른 핀·묶음의 클릭을 가로채지 않는다. 묶음(500+) 아래에 두어 테두리만 비친다
    const halo = map.addPin({ position: selectedTarget, title: '', className: 'place-pin--halo', box: 44, zIndex: 400 });

    const marker = markersRef.current.get(selectedId);
    if (marker) {
      marker.setZIndex(999);
      marker.setClassName(lastStamped !== selectedId ? `${PIN_ACTIVE} is-stamped` : PIN_ACTIVE);
    }
    return () => {
      halo.remove();
      if (marker) {
        marker.setClassName(PIN);
        marker.setZIndex(1);
      }
    };
  }, [selectedId, selectedTarget, pickingRegion, mapReady]);

  // 통합 자동완성 — 200ms 디바운스, 실패는 조용히 무시 (shop suggest 패턴)
  useEffect(() => {
    const q = keywordInput.trim();
    if (!q) {
      setSuggestions([]);
      return;
    }
    let current = true;
    setActiveSuggestion(-1);
    const timer = setTimeout(() => {
      suggestPlaces(q, lang, 8)
        .then((items) => { if (current) setSuggestions(items); })
        .catch(() => { if (current) setSuggestions([]); });
    }, 200);
    return () => { current = false; clearTimeout(timer); };
  }, [keywordInput, lang]);

  // 지역 레벨별 반경(km) — 선택 시 지도 이동 + 반경 검색 (서버 캡 50km)
  const REGION_RADIUS: Record<string, number> = { CITY: 15, REGION: 50, COUNTRY: 50, CONTINENT: 50 };

  const pickSuggestion = useCallback((s: Suggestion) => {
    setShowSuggest(false);
    setKeywordInput(s.title);
    if (s.latitude == null || s.longitude == null) return;
    triggerRef.current = 'suggestion';
    changedRef.current = ['geo'];
    setKeyword('');
    setCategory(null);
    // 고른 곳의 좌표가 새 범위다 — 사람이 고른 지역도 남기면 「서울」을 둔 채 경주 불국사를 고를 때 0건이 된다
    autoRegionRef.current = false;
    if (sidoCode) changedRef.current.push('sidoCode', 'sigunguCode');
    setSidoCode(null);
    setSigunguCode(null);
    setAreaCode(null);
    selectDetail(s.type === 'REGION' ? null : s.id);
    if (s.type === 'REGION') {
      setGeo({ lat: s.latitude, lng: s.longitude, radiusKm: REGION_RADIUS[s.regionLevel ?? 'CITY'] ?? 15 });
    } else {
      setGeo({ lat: s.latitude, lng: s.longitude, radiusKm: 5 });
    }
    setPage(0);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sidoCode, selectDetail]);

  const pointMatches = searchTourPoints(keywordInput).slice(0, 8);
  const runKeywordSearch = useCallback(() => {
    savedCameraRef.current = null;
    if (composing.current) return;
    const exactPoints = searchTourPoints(keywordInput).filter(({ point }) => [point.title, point.titleEn ?? ''].some(name => tourNameExact(name, keywordInput)));
    const exactPoint = exactPoints.length === 1 ? exactPoints[0] : undefined;
    if (exactPoint) { openTourPoint(exactPoint.site, exactPoint.point.id); setShowSuggest(false); return; }
    setShowSuggest(false);
    triggerRef.current = 'submit';
    changedRef.current = ['keyword'];
    const mayInfer = !sidoCode || autoRegionRef.current;
    if (keywordInput.trim()) changedRef.current.push(...releaseAutoRegion());
    const inferred = activityRegion(keywordInput);
    const targetName = inferred === '경주' ? '경상북도' : inferred;
    const region = targetName && sidoRegions?.find(r => r.name.startsWith(targetName) || r.name === targetName);
    if (mayInfer && region && !(lang === 'ko' && category == null && itineraryRegion(keywordInput))) {
      setSidoCode(region.code); setSigunguCode(inferred === '경주' ? '130' : null); setAreaCode(null);
      autoRegionRef.current = true;
      changedRef.current.push('sidoCode');
    }
    setCourseNameFallbackFor(null);
    setKeyword(keywordInput.trim());
    setGeo(null);
    setPage(0);
  }, [keywordInput, releaseAutoRegion, sidoCode, sidoRegions, category, lang]);

  const searchThisArea = useCallback(() => {
    const map = mapRef.current;
    if (!map) return;
    const view = map.view();
    if (!view) return;
    triggerRef.current = 'area';
    changedRef.current = ['geo'];
    setGeo(view);
    setPage(0);
    setMapMoved(false);
  }, []);

  const nearMe = useCallback(() => {
    navigator.geolocation?.getCurrentPosition((pos) => {
      triggerRef.current = 'nearMe';
      changedRef.current = ['geo'];
      setGeo({ lat: pos.coords.latitude, lng: pos.coords.longitude, radiusKm: 5 });
      setPage(0);
    });
  }, []);

  // 분류 칩 — 필터 한 줄과 필터 시트(두 폭 공통)가 같은 핸들러를 쓴다
  const pickAllCategories = () => {
    triggerRef.current = 'category';
    changedRef.current = ['category', 'listEventStatus', 'page'];
    setCategory(null);
    setPage(0);
  };
  const pickCategory = (c: string) => {
    triggerRef.current = 'category';
    changedRef.current = ['category', 'listEventStatus', 'page'];
    setCategory(category === c ? null : c);
    setListEventStatus(null);
    setPage(0);
  };
  // 「필터 N」과 요약 줄 — 같은 조건 목록에서 센다(검색어·지역·반경은 세지 않는다)
  const activeFilters = activeFilterConditions({
    keyword, category, listEventStatus, attributes, areaCode, sidoCode, sigunguCode, geo, interpreted,
  });
  const activeFilterNames = activeFilters.map((c) => {
    if (c.kind === 'category') return L.categories[c.category] ?? c.category;
    if (c.kind === 'eventStatus') return L.eventStatuses[c.status as ListEventStatus] ?? c.status;
    const id = c.kind === 'interpreted' ? c.ids[0] : c.id;
    const chip = ATTRIBUTE_CHIPS.find((a) => a.id === id);
    return chip ? chip[lang] : id;
  });

  const isPlaceHost = window.location.hostname.split('.')[0] === 'place';
  const switchLang = (next: PlaceLang) => {
    if (next === lang) return;
    triggerRef.current = 'lang';
    changedRef.current = ['lang'];
    const base = isPlaceHost ? '' : '/place';
    navigate(next === 'en' ? `/en${base}` : base || '/');
  };

  const gyeongjuContext = isGyeongjuContext({ keyword, sidoCode, sigunguCode })
    || (geo != null && isGyeongjuContext({ keyword: keywordInput }) && Math.abs(geo.lat - 35.856) < .025 && Math.abs(geo.lng - 129.225) < .025);
  const jejuContext = !gyeongjuContext && isJejuContext({keyword:keyword || (geo ? keywordInput : ''),sidoCode,sigunguCode,areaCode,geo,autoRegion:autoRegionRef.current});
  // Automatic first-visit region selection must not hide the directory. It also
  // stays available before API responses and outside the collapsible list.
  const showDioramaDirectory = !preset && !keyword && !category && !listEventStatus
    && attributes.size === 0 && !geo && !areaCode && !gyeongjuContext && !jejuContext;

  return (
    <div className={listFirst && hasMapKey ? 'place-page place-hub has-view-toggle' : 'place-page place-hub'}>
      <header className="place-header">
        <h1 className="place-title">
          {landingCopy ? <span>{landingCopy.heading}</span> : L.title}
          <span className="place-header-actions">
            <TripPlanner lang={lang} />
            <TravelLanguages lang={lang} onLanguageChange={switchLang} />
            <AppInstallMenu /><ThemeToggle />
          </span>
        </h1>
        {preset ? (
          landingCopy?.sentence && <p className="place-landing-sentence">{landingCopy.sentence}</p>
        ) : (
          <p className="place-subtitle">{placeHubIntro(lang)}</p>
        )}
      </header>

      <div className="place-toolbar" ref={toolbarRef}>
        {(courseIntent || (category === 'course' && !sidoCode && !areaCode && !sigunguCode && keyword)) && <div className="place-course-intent" role="status">
          <span>{courseTextRegion || keyword}{courseArea ? ' 지역의 여행코스' : ' 이름으로 찾은 여행코스'}{courseIntent && requestedDuration(keyword) ? ' · 안내 일정이 같은 코스를 이 목록에서 먼저 표시합니다. 다른 일정도 함께 나옵니다.' : ' · 행정구역이나 일정 일치 여부는 코스별 안내를 확인해 주세요.'}</span>{' '}
          {courseArea && !isLoading && data?.attractions.length === 0 && <button type="button" className="place-btn" onClick={() => { setCourseNameFallbackFor(keyword); setPage(0); }}>지역명으로 다시 찾기</button>}
          <button type="button" className="place-btn" onClick={() => { setKeepWordsFor(keyword); if (category === 'course') setCategory(null); setPage(0); }}>일반 검색으로 보기</button>
        </div>}
        <form
          className="place-search"
          onSubmit={(e) => {
            e.preventDefault();
            runKeywordSearch();
          }}
        >
          {/* 지역은 검색어의 범위라 입력 바로 앞에 둔다 — 고르면 시트(넓은 화면은 다이얼로그)가 열린다 */}
          {hasRegionAxis && (
            <button
              type="button"
              className="place-region-trigger"
              aria-haspopup="dialog"
              aria-label={`${L.regionTrigger}: ${regionTriggerLabel}`}
              onClick={() => setRegionSheetOpen(true)}
            >
              <span className="place-region-trigger-label">
                {selectedSidoName && selectedSigunguName ? (
                  <>
                    <span className="place-region-trigger-sido">{selectedSidoName}</span>
                    {` · ${selectedSigunguName}`}
                  </>
                ) : (
                  regionTriggerLabel
                )}
              </span>
              <span aria-hidden="true">▾</span>
            </button>
          )}
          <div className="place-search-box">
            <input
              className="place-search-input"
              value={keywordInput}
              onChange={(e) => {
                setKeywordInput(e.target.value);
                setActiveSuggestion(-1);
                setSuggestions([]);
                setShowSuggest(true);
              }}
              onFocus={() => setShowSuggest(true)}
              onBlur={() => setTimeout(() => setShowSuggest(false), 150)}
              placeholder={L.searchPlaceholder}
              aria-label={L.searchPlaceholder}
              role="combobox"
              aria-autocomplete="list"
              aria-expanded={showSuggest && (suggestions.length + pointMatches.length > 0)}
              aria-controls="place-suggestions"
              aria-activedescendant={activeSuggestion >= 0 ? `place-suggestion-${activeSuggestion}` : undefined}
              onCompositionStart={() => { composing.current = true; }}
              onCompositionEnd={() => { composing.current = false; }}
              onKeyDown={(event) => {
                if (event.nativeEvent.isComposing || composing.current) return;
                const count = pointMatches.length + suggestions.length;
                if (event.key === 'Escape') { setShowSuggest(false); setActiveSuggestion(-1); }
                if (count && ['ArrowDown', 'ArrowUp'].includes(event.key)) {
                  event.preventDefault(); setShowSuggest(true);
                  setActiveSuggestion(i => (i + (event.key === 'ArrowDown' ? 1 : -1) + count) % count);
                }
                if (event.key === 'Enter' && showSuggest && activeSuggestion >= 0) {
                  event.preventDefault();
                  const match = pointMatches[activeSuggestion];
                  if (match) { openTourPoint(match.site, match.point.id); setShowSuggest(false); }
                  else { const suggestion = suggestions[activeSuggestion - pointMatches.length]; if (suggestion) pickSuggestion(suggestion); }
                }
              }}
              autoComplete="off"
            />
            {showSuggest && (suggestions.length + pointMatches.length > 0) && (
              <ul id="place-suggestions" className="place-suggest" role="listbox">
                {pointMatches.map(({ site, point }, index) => <li key={`${site.id}-${point.id}`} id={`place-suggestion-${index}`} className="place-suggest-item" role="option" aria-selected={activeSuggestion === index} onPointerDown={event => event.preventDefault()} onClick={() => { openTourPoint(site, point.id); setShowSuggest(false); }}>
                  <span className="place-suggest-title">{lang === 'en' ? point.titleEn || point.title : point.title}</span>
                  <span className="place-suggest-local">{lang === 'en' ? site.titleEn || site.title : site.title}</span>
                </li>)}
                {suggestions.map((s, index) => (
                  <li
                    key={`${s.type}-${s.id}`}
                    className="place-suggest-item"
                    role="option"
                    id={`place-suggestion-${pointMatches.length + index}`}
                    aria-selected={activeSuggestion === pointMatches.length + index}
                    onPointerDown={(e) => e.preventDefault()}
                    onClick={() => pickSuggestion(s)}
                  >
                    <span className={`place-suggest-type ${s.type === 'REGION' ? 'region' : ''}`}>
                      {s.type === 'REGION'
                        ? (L.regionLevels[s.regionLevel ?? ''] ?? L.regionLabel)
                        : (s.category ? L.categories[s.category] ?? s.category : L.attractionLabel)}
                    </span>
                    <span className="place-suggest-title">{s.title}</span>
                    {titleParts(s).secondary && (
                      <span className="place-suggest-local">{titleParts(s).secondary}</span>
                    )}
                  </li>
                ))}
              </ul>
            )}
          </div>
          <button type="submit" className="place-btn primary">
            {lang === 'ko' ? '검색' : 'Search'}
          </button>
          <button type="button" className="place-btn" onClick={nearMe}>
            {L.nearMe}
          </button>
        </form>

        {/* 필터 한 줄(두 폭 공통) — 핵심 분류 칩 셋 + 「필터 N」. 나머지 칩은 시트 안에 있다 */}
        <div className="place-filter-bar">
          <div className="place-filter-row">
            {QUICK_CATEGORIES.map((c) => (
              <button
                key={c ?? 'all'}
                type="button"
                className={`place-chip ${category === c ? 'active' : ''}`}
                onClick={() => (c == null ? pickAllCategories() : pickCategory(c))}
              >
                {c == null ? L.all : L.categories[c]}
              </button>
            ))}
            <button
              type="button"
              className="place-btn place-filter-open"
              aria-haspopup="dialog"
              onClick={() => setFilterSheetOpen(true)}
            >
              {activeFilters.length > 0 ? `${L.filters} ${activeFilters.length}` : L.filters}
            </button>
          </div>
          {activeFilters.length > 0 && <p className="place-filter-summary">{activeFilterNames.join(' · ')}</p>}
        </div>
        {regionSheetOpen && (
          <RegionSheet
            lang={lang}
            sidoCode={sidoCode}
            sigunguCode={sigunguCode}
            origin={geo ? { lat: geo.lat, lng: geo.lng } : null}
            className={isMobile ? undefined : 'kh-sheet--dialog'}
            onChange={(next) => selectRegion(next, 'region')}
            onClose={closeRegionSheet}
          />
        )}

        {/* 분류·행사 상태·속성·지도 오버레이 칩 묶음 — 「필터」를 눌렀을 때만. 좁은 화면은 바텀시트,
            넓은 화면은 가운데 다이얼로그다. 칩·핸들러·계측은 한 벌이다 */}
        {filterSheetOpen && (
          <KhSheet
            label={L.filters}
            onClose={closeFilterSheet}
            className={isMobile ? 'place-filter-sheet' : 'place-filter-sheet kh-sheet--dialog'}
          >
            <div className="place-filter-sheet-body">
              <div className="place-filters">
                <button
                  className={`place-chip ${category == null ? 'active' : ''}`}
                  onClick={pickAllCategories}
                >
                  {L.all}
                </button>
                {/* 행사·전통시장은 모든 언어, 여행코스는 국문만 — 영문 서비스에는 코스 유형이 없어 0건 칩이 된다 */}
                {[...SIGHT_CATEGORIES, EVENT_CATEGORY, MARKET_CATEGORY, ...(lang === 'ko' ? [COURSE_CATEGORY] : [])].map((c) => (
                  <button
                    key={c}
                    className={`place-chip ${category === c ? 'active' : ''}`}
                    data-category={c}
                    onClick={() => pickCategory(c)}
                  >
                    {L.categories[c]}
                  </button>
                ))}
                <span className="place-filter-sep" aria-hidden="true" />
                <span className="place-filter-label">{L.onMap}</span>
                {OVERLAY_CATEGORIES.map((c) => (
                  <button
                    key={c}
                    type="button"
                    className={`place-chip overlay ${overlay === c ? 'active' : ''}`}
                    aria-pressed={overlay === c}
                    onClick={() => toggleOverlay(c)}
                  >
                    {L.categories[c]}
                  </button>
                ))}
                {!hasRegionAxis && (
                  <select
                    className="place-area-select"
                    value={areaCode ?? ''}
                    onChange={(e) => {
                      triggerRef.current = 'region';
                      changedRef.current = ['areaCode'];
                      setAreaCode(e.target.value || null);
                      setGeo(null);
                      setPage(0);
                    }}
                    aria-label="Area"
                  >
                    <option value="">{L.all}</option>
                    {AREAS.map((a) => (
                      <option key={a.code} value={a.code}>
                        {lang === 'ko' ? a.ko : a.en}
                      </option>
                    ))}
                  </select>
                )}
              </div>

              {/* 행사 상태 칩 — 행사 칩을 골랐을 때만. 안 고르면 끝나지 않은 행사 전부, 고른 칩을 다시 누르면 풀린다. */}
              {category === EVENT_CATEGORY && (
                <div className="place-event-filter" role="group" aria-label={L.eventStatusGroup}>
                  {LIST_EVENT_STATUSES.map((s) => (
                    <button
                      key={s}
                      type="button"
                      className={`place-chip ${listEventStatus === s ? 'active' : ''}`}
                      aria-pressed={listEventStatus === s}
                      data-event-filter={s}
                      onClick={() => {
                        triggerRef.current = 'eventStatus';
                        changedRef.current = ['listEventStatus', 'page'];
                        setListEventStatus(listEventStatus === s ? null : s);
                        setPage(0);
                      }}
                    >
                      {L.eventStatuses[s]}
                    </button>
                  ))}
                </div>
              )}

              {/* 속성 칩 — 분류 칩과 다른 축이라 따로 한 묶음(모바일은 한 줄 가로 스크롤).
                  칩은 숨기지 않는다: 안 고른 칩이 0 이면 흐리게 두고 자리를 지킨다 — 빠지면 옆 칩이
                  밀려 누르려던 자리에 다른 칩이 온다. 고른 칩은 0 이어도 활성이다(풀 수 있어야 한다).
                  행사 칩을 골랐을 때만 줄째 뺀다 — 관광지 속성이라 행사에는 전부 0 이다. */}
              {category !== EVENT_CATEGORY && (
                <div className="place-attr-group" role="group" aria-label={lang === 'en' ? 'Visitor info filters' : '방문 정보 필터'}>
                  {lang === 'ko' && !courseIntent && (category == null || SIGHT_CATEGORIES.some(value => value === category)) && (
                    <div className="place-attr-shortcuts" role="group" aria-label="함께 고르는 방문 조건">
                      {ATTRIBUTE_SHORTCUTS.map(shortcut => {
                        const active = attributeShortcutSelected(shownAttributes, shortcut);
                        return (
                          <button
                            key={shortcut.id}
                            type="button"
                            className={`place-chip ${active ? 'active' : ''}`}
                            aria-label={`함께 고르기: ${shortcut.label}`}
                            aria-pressed={active}
                            onClick={() => toggleAttributeShortcut(shortcut)}
                          >
                            {shortcut.label}
                          </button>
                        );
                      })}
                    </div>
                  )}
                  <div className="place-attr-chips">
                    {attributeChips(lang, shownAttributes).map((chip) => {
                      // 검색어에서 읽은 조건도 켜진 칩으로 그린다 — 끄면 그 해석만 풀린다
                      const selected = shownAttributes.has(chip.id);
                      const count = chipCount(facets, chip.id);
                      const empty = !selected && count === 0;
                      return (
                        <button
                          key={chip.id}
                          type="button"
                          className={['place-chip', 'place-attr-chip', selected ? 'active' : '', empty ? 'is-empty' : '']
                            .filter(Boolean)
                            .join(' ')}
                          aria-pressed={selected}
                          data-attr={chip.id}
                          onClick={() => toggleAttribute(chip.id)}
                        >
                          {chip[lang]}
                          {count != null && (
                            <span className="place-attr-count">{count.toLocaleString(lang === 'en' ? 'en' : 'ko')}</span>
                          )}
                        </button>
                      );
                    })}
                  </div>
                  <p className="place-attr-caption">{ATTRIBUTE_CAPTION[lang]}</p>
                </div>
              )}
            </div>
          </KhSheet>
        )}
      </div>


      {showDioramaDirectory && <RegionDioramaMap lang={lang} />}
      <main
        className={[
          'place-body',
          isMobile || listOpen ? '' : 'list-collapsed',
          selected && !isMobile ? 'has-detail' : '',
          // 배치 클래스는 파싱된 값에서 고른 고정 문자열이다 — 주소의 원문을 넣지 않는다
          !isMobile ? '' : !listFirst ? 'is-map-split' : mobileView === 'map' ? 'is-map-view' : 'is-list-view',
        ].filter(Boolean).join(' ')}
        style={listFirst && mobileView === 'map' ? ({ '--place-map-top': `${mapTop}px` } as CSSProperties) : undefined}
      >
        {/* 지도 상태의 결과 패널은 같은 목록 칸을 지도 아래쪽에 앉힌 것이다 — 목록을 두 번 그리지 않는다 */}
        <div className={listFirst && mobileView === 'map' ? 'place-list-col place-results-panel' : 'place-list-col'}>
          {(isMobile || listOpen) && !(listFirst && mobileView === 'map') && <div className="place-hub-discoveries">
            <VisitPassport lang={lang} />
            <SeasonDiscovery lang={lang} region={sidoCode ?? ''} free={shownAttributes.has('admissionFree')} onFree={!courseIntent && (category == null || SIGHT_CATEGORIES.some(value => value === category)) ? () => toggleAttribute('admissionFree') : undefined} onBeforeNavigate={() => saveDetailReturn()} />
            <CourseDiscoveryDisclosure lang={lang} keyword={keyword} sidoCode={sidoCode} />
            {!courseIntent && (category == null || SIGHT_CATEGORIES.some(value => value === category)) && <VisitConditionDiscovery lang={lang} selected={shownAttributes} onToggle={toggleAttribute} onShortcut={toggleAttributeShortcut} />}
          </div>}
          <TourDirectory lang={lang} sidoCode={sidoCode || undefined} visible={!showDioramaDirectory && !keyword && Boolean(sidoCode)} />
          {/* 접기 토글은 데스크톱 전용 — 모바일 목록은 지도 아래에 항상 있다 */}
          {!isMobile && (
            <button
              type="button"
              className="place-list-toggle"
              aria-expanded={listOpen}
              aria-label={listOpen ? L.hideList : L.showList}
              onClick={() => setListOpen((open) => !open)}
            >
              {listOpen ? `‹ ${L.hideList}` : '›'}
            </button>
          )}
          {(isMobile || listOpen) && pickingRegion && (
            <section className="place-list" aria-label={L.pickRegion}>
              <h2 className="place-subtitle">{L.pickRegion}</h2>
              <p className="place-region-hint">{L.pickRegionHint}</p>
              {(sidoRegions ?? []).map((r) => (
                <button key={r.code} className="place-card" onClick={() => selectRegion(r, 'region')}>
                  <div className="place-card-body">
                    <h3 className="place-card-title">{(lang === 'en' && r.nameEn) || r.name}</h3>
                    <p className="place-card-addr">
                      {(r.attractionCount ?? 0).toLocaleString(lang === 'en' ? 'en' : 'ko')} {L.countSuffix}
                    </p>
                  </div>
                </button>
              ))}
            </section>
          )}
          {/* 주사위 보드 — 목록 맨 위에 접어 둔 한 줄. 누르면 그 자리에 펼쳐진다. 지도 상태의 좁은 결과 패널에서는 그리지 않는다 */}
          {(isMobile || listOpen) && !pickingRegion && !(listFirst && mobileView === 'map') && hasRegionAxis && (
            <PlaceDrawFold
              regions={sidoRegions ?? []}
              lang={lang}
              categoryLabel={(category) => L.categories[category] ?? category}
              tracking={{ screenType: 'PLACE_HUB', screenRef, viewId }}
              onBeforeLogin={saveHubState}
              onOpen={(a) => { saveDetailReturn(null); navigate(attractionPath(lang, a.id)); }}
            />
          )}
          {(isMobile || listOpen) && !pickingRegion && (
            <section className="place-list" aria-busy={isLoading}>
              {gyeongjuContext && <GyeongjuRegionDiorama lang={lang} />}
              {jejuContext && <JejuRegionDiorama lang={lang} />}
              {/* 시장은 목록 분류(관광)에서 빠져 있다 — 검색어가 시장 이름과 맞으면 위에 따로 띄운다 */}
              {keyword && <PlaceMarketMatches keyword={keyword} lang={lang} />}
              {/* 교정 안내는 0건에도 — 고친 검색어로 0건이면 무엇으로 찾았는지가 곧 0건의 이유다 */}
              {data?.correctedKeyword && (
                <p className="place-corrected" role="status">
                  {L.corrected(data.correctedKeyword)}{' '}
                  <button type="button" className="place-chip" onClick={searchExact}>
                    {L.searchExact(keyword)}
                  </button>
                </p>
              )}
              {/* 조건어 해석 안내 — 교정 안내 아래. 원문은 사용자 입력이라 텍스트 노드로만 넣는다 */}
              {interpretedLine && (
                <p className="place-corrected place-interpreted" role="status">
                  {interpretedLine}{' '}
                  <button type="button" className="place-chip" onClick={keepConditionWords}>
                    {L.keepConditionWords}
                  </button>
                </p>
              )}
              {isError && (
                  // 실패는 조건 탓이 아니다 — 해제를 권하지 않는다
                  <div className="place-empty" role="alert">
                    <p>{L.failed}</p>
                    <button type="button" className="place-btn" disabled={isFetching} onClick={() => void refetch()}>
                      {isFetching ? (lang === 'en' ? 'Retrying search…' : '다시 검색하는 중…') : (lang === 'en' ? 'Retry search' : '검색 다시 시도')}
                    </button>
                  </div>
              )}
              {attractions.length === 0 && !isLoading && !isError && (
                  <div className="place-empty">
                    <p>{L.empty}</p>
                    <p>
                      {relaxedSearch
                        ? L.emptyInCategory(relaxedSearch.keyword)
                        : zeroByKeyword ? L.emptyNoMatch : relaxable.length > 0 ? L.emptyReason : L.emptyNoFilter}
                    </p>
                    {(category === 'course' || courseIntent) && (sidoCode || areaCode) && selectedSidoName && <button type="button" className="place-chip" onClick={() => {
                      const name = (selectedSigunguName || selectedSidoName).replace(/특별자치도|특별자치시|특별시|광역시|도$/g, '');
                      setSidoCode(null); setSigunguCode(null); setAreaCode(null); setGeo(null); autoRegionRef.current = false;
                      setCategory('course'); setKeyword(name); setKeywordInput(name); setPage(0);
                    }}>{lang === 'en' ? 'Search courses by region name' : '지역명으로 코스 검색 (지역 범위 해제)'}</button>}
                    {relaxedSearch && (
                      <button type="button" className="place-chip" onClick={() => searchRelaxed(relaxedSearch.keyword)}>
                        {L.searchRelaxed(relaxedSearch.keyword, relaxedSearch.total)}
                      </button>
                    )}
                    {correctedLink && (
                      <button type="button" className="place-chip" onClick={searchCorrected}>
                        {L.searchCorrected(correctedLink)}
                      </button>
                    )}
                    {relaxable.length > 0 && (
                      <div role="group" aria-label={L.relaxGroup}>
                        {relaxable.map((c) => (
                          <button
                            key={`${c.kind}:${relaxLabel(c)}`}
                            type="button"
                            className="place-chip"
                            onClick={() => relax([c])}
                          >
                            {relaxLabel(c)}
                          </button>
                        ))}
                        {relaxable.length >= 2 && (
                          <button type="button" className="place-chip" onClick={() => relax(relaxable, true)}>
                            {L.relaxAll}
                          </button>
                        )}
                      </div>
                    )}
                  </div>
              )}
              {attractions.map((a, i) => (
                <PlaceCard
                  key={a.id}
                  attraction={a}
                  lang={lang}
                  index={i}
                  eager={eagerPhotoIds.has(a.id)}
                  viewId={viewId}
                  screenRef={screenRef}
                  onSelect={() => selectDetail(a.id, `place-card-${a.id}`)}
                  onBeforeLogin={saveHubState}
                />
              ))}
              {/* 다음 페이지를 기다리는 자리 — 정경 톤 opacity pulse (shimmer 금지) */}
              {isMobile && isLoading && (
                <div className="place-card place-card-loading kh-skeleton" aria-hidden="true" />
              )}
              {!isMobile && data && data.totalPages > 1 && (
                <div className="place-paging">
                  <button
                    className="place-btn"
                    disabled={page === 0}
                    onClick={() => {
                      triggerRef.current = 'page';
                      changedRef.current = ['page'];
                      setPage(page - 1);
                    }}
                  >
                    {L.prev}
                  </button>
                  <span className="place-paging-info">
                    {data.currentPage + 1} / {data.totalPages}
                  </span>
                  <button
                    className="place-btn"
                    disabled={page + 1 >= data.totalPages}
                    onClick={() => {
                      triggerRef.current = 'page';
                      changedRef.current = ['page'];
                      setPage(page + 1);
                    }}
                  >
                    {L.next}
                  </button>
                </div>
              )}
              {/* 모바일은 무한 스크롤 — IO 가 없는 브라우저만 버튼으로 대신한다 */}
              {isMobile && data && nextPage(page, data.totalPages) != null && (
                hasIO ? (
                  <div ref={sentinelRef} className="place-list-sentinel" aria-hidden="true" />
                ) : (
                  <button
                    className="place-btn place-load-more"
                    onClick={() => {
                      triggerRef.current = 'page';
                      changedRef.current = ['page'];
                      setPage((p) => nextPage(p, data.totalPages) ?? p);
                    }}
                  >
                    {L.loadMore}
                  </button>
                )
              )}
            </section>
          )}
        </div>

        <section className="place-map-wrap">
          {hasMapKey && !mapFailed ? (
            <>
              <div ref={mapDivRef} className="place-map" role="application" aria-label={L.title} />
              <MapWaitHint onSelect={place => { if (place.id) selectDetail(place.id, `place-card-${place.id}`); }} places={attractions.map(place => ({ ...place, current: place.id === selectedId }))} lang={lang} requested={mapIntent.requested} onRequest={event => {
                if (!canRequestMap(event)) return;
                const focus = attractions.find(place => place.id === selectedId) ?? attractions[0];
                if (!savedCameraRef.current && focus && isPlottable(focus.latitude, focus.longitude) && !previewLayout(attractions.map(place => ({ ...place, current: place.id === selectedId }))).national) savedCameraRef.current = { lat: focus.latitude, lng: focus.longitude, zoom: 14 };
                mapIntent.request(event);
              }} />
              {mapMoved && (
                <button className="place-btn primary place-search-area" onClick={searchThisArea}>
                  {L.searchArea}
                </button>
              )}
            </>
          ) : (
            <div className="place-map place-map-placeholder">{L.mapKeyMissing}{mapFailed && <button type="button" className="place-btn" onClick={event => { if (!canRequestMap(event)) return; retryFree.current = true; setMapFailed(false); }}>{lang === 'ko' ? '지도 다시 불러오기' : 'Retry map'}</button>}</div>
          )}

          {/* 캐로셀은 정보 패널의 부속이 아니라 장소에 딸린 것이다 — 데스크톱은 지도 하단.
              모바일은 상세 시트 안이다: 시트가 화면을 덮는 동안 지도 아래 캐로셀은 보이지 않는다. */}
          {selected && !isMobile && <AttractionLinks links={selected.links} lang={lang} />}
        </section>

        {selected && !isMobile && (
          <aside className="place-detail" aria-label={selected.title}>
            <button className="place-detail-close" onClick={closeDetail}>
              {L.close}
            </button>
            <AttractionDetailBody
              attraction={selected}
              lang={lang}
              viewId={viewId}
              screenRef={screenRef}
              onBeforeLogin={saveHubState}
              onOpenDetail={saveDetailReturn}
            />
          </aside>
        )}
        {/* 지도 보기 / 목록 보기 — 좁은 화면 listFirst 전용. 계측하지 않는다(대상 없는 전환이라 「지도 열기」가 아니다).
            main 안에 두는 이유: 바닥글 바로 앞 형제는 Footer.css 가 아래 여백을 주는데, 고정 버튼이 그 자리면 여백만큼 떠오른다 */}
        {listFirst && hasMapKey && (
          <button
            type="button"
            className="place-btn primary place-view-toggle"
            onClick={(event) => { if (mobileView === 'map') leaveMapView(); else { if (mapFailed && canRequestMap(event)) { retryFree.current = true; setMapFailed(false); } enterMapView(); } }}
          >
            {mobileView === 'map' ? L.showListView : L.showMap}
          </button>
        )}
      </main>

      {/* 모바일 상세 — 세 번째 열 대신 바텀시트. 포커스·Escape·드래그 닫기는 KhSheet 가 담당하고,
          선택이 화면 아래로 흘러가 못 보는 일이 없다. */}
      {selected && isMobile && (
        <KhSheet label={L.attractionLabel} onClose={closeDetail}>
          <div className="place-detail place-detail-sheet" aria-label={selected.title}>
            <button type="button" className="place-btn" onClick={closeDetail}>{lang === 'ko' ? '탐색 화면으로 돌아가기' : 'Back to explore'}</button>
            <AttractionDetailBody
              attraction={selected}
              lang={lang}
              viewId={viewId}
              screenRef={screenRef}
              onBeforeLogin={saveHubState}
              onOpenDetail={saveDetailReturn}
            />
            <AttractionLinks links={selected.links} lang={lang} />
          </div>
        </KhSheet>
      )}

      {resumeNotice && (
        <p className="favorite-resume-notice" role="status">
          {resumeNotice}
        </p>
      )}

      {/* 출처 고지는 공통 푸터의 슬롯으로 — TourAPI(공공누리)·GeoNames(CC BY 4.0) 는
          출처표시 의무가 있다 (docs/architecture/data-sources.md §0). */}
      <Footer lang={lang}>
        <p>
          {L.source} · GeoNames (CC BY 4.0)
        </p>
      </Footer>
    </div>
  );
}

/** 상세 본문 — 데스크톱 세 번째 열과 모바일 바텀시트가 같은 내용을 그린다. 계측 한 벌(viewId·지역 코드)은 허브가 넘긴다. */
function AttractionDetailBody({
  attraction,
  lang,
  viewId,
  screenRef,
  onBeforeLogin,
  onOpenDetail,
}: {
  attraction: Attraction;
  lang: PlaceLang;
  viewId: string;
  screenRef: string;
  /** 게스트 별이 로그인으로 가기 직전 — 허브 화면 상태를 남긴다 */
  onBeforeLogin: () => void;
  onOpenDetail?: () => void;
}) {
  const L = UI[lang];
  const { primary, secondary } = titleParts(attraction);
  const overview = overviewText(attraction.overview);
  return (
    <>
      {attraction.imageUrl && (
        <img className="place-detail-img" src={secureImageUrl(attraction.imageUrl)} alt={primary} loading="lazy" />
      )}
      {/* 찜 (ADR-0074) — 제목 오른쪽 별. 데스크톱 열·모바일 시트가 이 본문을 공유하므로 여기 한 번만 둔다 */}
      <div className="favorite-title-row">
        <h2 className="place-detail-title">{primary}</h2>
        <FavoriteButton
          type="ATTRACTION"
          targetKey={attraction.id}
          lang={lang}
          tracking={{ screenType: 'PLACE_HUB', screenRef, viewId }}
          onBeforeLogin={onBeforeLogin}
        />
      </div>
      {secondary && <p className="place-detail-local">{secondary}</p>}
      <div className="place-quick-detail-actions">
        <TripPlanner lang={lang} attraction={attraction} />
        {attraction.category && (
          <span className="place-chip active">{L.categories[attraction.category] ?? attraction.category}</span>
        )}
        <AttractionDiorama attraction={attraction} lang={lang} />
      </div>
      <EventLine attraction={attraction} lang={lang} />
      {attraction.address && <p className="place-detail-addr">{attraction.address}</p>}
      {attraction.tel && <p className="place-detail-tel">{attraction.tel}</p>}
      <a className="place-btn" href={attractionPath(lang, attraction.id)} onClick={(event) => {
        if (!event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey && event.button === 0) onOpenDetail?.();
      }}>
        {lang === 'en' ? 'Open detail page' : '상세 페이지 열기'}
      </a>
      {/* 지도 열기 — 선택 뒤 후속 행동이라 노출은 보내지 않는다(TrackedLink 를 쓰지 않는다).
          기본 동작(새 탭)은 그대로고, 계측이 이동을 막지 않는다 */}
      <a
        className="place-btn primary"
        href={googleMapsSearchUrl(attraction)}
        target="_blank"
        rel="noreferrer"
        onClick={() =>
          track(
            'CLICK',
            {
              entityType: 'ATTRACTION',
              entityId: attraction.id,
              screenType: 'PLACE_HUB',
              screenRef,
              sectionId: 'MAP_LINK',
              payload: { kind: 'google_maps_search' },
            },
            viewId,
          )
        }
      >
        {L.openInGoogleMaps}
      </a>
      {overview && <PanelOverview key={`${attraction.id}:${lang}`} text={overview} lang={lang} />}
      <MarketPanelPreview contentId={attraction.contentId} attractionId={attraction.id} lang={lang} />
    </>
  );
}

function PlaceCard({
  attraction,
  lang,
  index,
  eager,
  viewId,
  screenRef,
  onSelect,
  onBeforeLogin,
}: {
  attraction: Attraction;
  lang: PlaceLang;
  /** 목록 순서 — 노출·클릭의 itemIndex */
  index: number;
  /** 첫 화면 사진 — lazy 로 두면 화면 안인데도 배치 계산 뒤에야 받기 시작한다 */
  eager: boolean;
  viewId: string;
  screenRef: string;
  onSelect: () => void;
  /** 게스트 별이 로그인으로 가기 직전 — 허브 화면 상태를 남긴다 */
  onBeforeLogin: () => void;
}) {
  const L = UI[lang];
  const { primary, secondary } = titleParts(attraction);
  // 오늘은 렌더마다 읽는다(메모하지 않는다) — 자정을 넘겨 다시 그리면 휴무 배지가 새 날짜로 판정된다
  const facts = cardFacts(attraction, lang, todayKst());
  // 배지별 CTR 을 볼 수 있게 노출·클릭 모두 배지 code 를 싣는다(한 줄에서 넘쳐 숨은 것 포함)
  const badgeCodes = facts.badges.map((b) => b.code);
  // 노출은 그려진 것이 아니라 보인 것(면적 50%·1초)만 — 기준은 useImpression 하나다 (ADR-0095)
  const impressionRef = useImpression<HTMLAnchorElement>(
    {
      entityType: 'ATTRACTION',
      entityId: attraction.id,
      screenType: 'PLACE_HUB',
      screenRef,
      sectionId: 'ATTRACTION_LIST',
      itemIndex: index,
      payload: { badges: badgeCodes },
    },
    viewId,
  );
  return (
    // 실주소를 가진 링크로 둔다 — 크롤러는 onClick 을 따라가지 못하고, 사용자는 새 탭/공유가 된다.
    // 평범한 좌클릭만 가로채 기존 사이드 패널 UX 를 유지한다.
    // id 는 클러스터 최대 줌에서 "이 무리의 목록 보기" 스크롤 목적지다.
    <div className="place-card-entry">
      <a
        ref={impressionRef}
        id={`place-card-${attraction.id}`}
        className="place-card"
        href={attractionPath(lang, attraction.id)}
        onClick={(e) => {
          // 수정키 클릭은 기본 동작(새 탭)을 두되 선택으로는 센다 — 가운데 클릭은 click 이 아니라 세지 않는다
          const newTab = e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0;
          track(
            'CLICK',
            {
              entityType: 'ATTRACTION',
              entityId: attraction.id,
              screenType: 'PLACE_HUB',
              screenRef,
              sectionId: 'ATTRACTION_LIST',
              itemIndex: index,
              payload: newTab ? { source: 'card', newTab: true, badges: badgeCodes } : { source: 'card', badges: badgeCodes },
            },
            viewId,
          );
          if (newTab) return;
          e.preventDefault();
          onSelect();
        }}
      >
        {/* 목록 카드는 88px 정사각 — 300×200 썸네일이면 충분하고 원본은 장당 130~550KB 다.
            상세(place-detail-img)는 폭을 다 쓰므로 그대로 원본을 쓴다 */}
        {(attraction.thumbnailUrl ?? attraction.imageUrl) ? (
          <img
            className="place-card-img"
            src={secureImageUrl(attraction.thumbnailUrl ?? attraction.imageUrl ?? '')}
            alt=""
            width={88}
            height={88}
            loading={eager ? 'eager' : 'lazy'}
            fetchPriority={eager ? 'high' : undefined}
          />
        ) : (
          <div className="place-card-img place-card-img-empty" aria-hidden />
        )}
        {/* 찜 — 실주소 <a> 안에 앉지만 클릭은 버튼이 삼켜 카드 이동으로 번지지 않는다 (ADR-0074) */}
        <span className="place-card-favorite">
          <FavoriteButton
            type="ATTRACTION"
            targetKey={attraction.id}
            compact
            lang={lang}
            tracking={{ screenType: 'PLACE_HUB', screenRef, viewId }}
            onBeforeLogin={onBeforeLogin}
          />
        </span>
        <div className="place-card-body">
          <h3 className="place-card-title">{primary}</h3>
          <MarketMapBadge contentId={attraction.contentId} lang={lang} />
          {secondary && <p className="place-card-local">{secondary}</p>}
          {/* 지역 라벨 칸만 줄어든다 — 분류·거리·찜은 줄지 않는다. 주소 줄은 두지 않는다(지역 라벨이 대신한다) */}
          <p className="place-card-meta">
            {attraction.category && <span>{L.categories[attraction.category] ?? attraction.category}</span>}
            {facts.regionLabel && <span className="place-card-region">{facts.regionLabel}</span>}
            {facts.distance && <span>{facts.distance}</span>}
            {facts.saved && (
              <>
                <span className="place-card-saved" aria-hidden="true">{facts.saved.label}</span>
                <span className="place-sr-only">{facts.saved.srLabel}</span>
              </>
            )}
          </p>
          <EventLine attraction={attraction} lang={lang} />
          <CoursePreview attraction={attraction} lang={lang} />
          {facts.badges.length > 0 && (
            <ul className="place-card-badges">
              {facts.badges.map((b) => (
                <li key={b.code} className={b.code === 'closedToday' ? 'is-closed-today' : undefined}>
                  {b.srText ? (
                    <>
                      <span aria-hidden="true">{b.text}</span>
                      <span className="place-sr-only">{b.srText}</span>
                    </>
                  ) : (
                    b.text
                  )}
                </li>
              ))}
            </ul>
          )}
          {attraction.overview && <p className="place-card-overview">{attraction.overview}</p>}
        </div>
      </a>
      <AttractionDiorama attraction={attraction} lang={lang} compact />
    </div>
  );
}

function CourseDiscoveryDisclosure({ lang, keyword, sidoCode }: { lang: PlaceLang; keyword: string; sidoCode: string | null }) {
  const [opened, setOpened] = useState(false);
  return <details name="place-hub-discovery" className="place-detail-info place-containing-courses place-hub-disclosure" onToggle={event => setOpened(event.currentTarget.open)}>
    <summary aria-label={lang === 'en' ? 'Explore trip ideas' : '반나절·지역별 여행 코스 보기'}>{lang === 'en' ? 'Trip ideas' : '여행 코스'}</summary>
    {opened && <div className="place-hub-disclosure-content"><Suspense fallback={null}>{lang === 'en' ? <CuratedCourses keyword={keyword} lang={lang} /> : <CourseDiscovery key={sidoCode ?? ''} initialRegion={sidoCode ?? ''} stateScope="hub" suggested />}</Suspense></div>}
  </details>;
}
