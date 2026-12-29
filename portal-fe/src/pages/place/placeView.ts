import { photoRights, type PhotoRights } from './photoRights';
import type {
  AttractionDeepLink,
  AttractionLinks,
  CollectedLink,
} from '../../api/placeApi';
import { EVENT_CATEGORY } from '../../api/placeApi';
import { secureImageUrl } from '../../seo/copy.mjs';
import type { AttributeChipId } from './placeAttributes';

/**
 * PlacePage 의 화면 로직 중 DOM/지도 없이 검증 가능한 순수 함수.
 * 무한 스크롤 페이지 전개와 표시명 분리는 조건이 미묘해 컴포넌트 밖으로 꺼내 테스트한다.
 */

/** 다음 페이지 번호 — 더 없으면 null. IO 센티널과 '더 보기' 버튼이 같은 판정을 쓴다. */
export function nextPage(current: number, totalPages: number): number | null {
  return current + 1 < totalPages ? current + 1 : null;
}

/**
 * 무한 스크롤 누적 (모바일 전용). page 0 은 새 검색이라 통째로 교체하고,
 * 이후 페이지는 뒤에 붙인다. 검색 도중 문서가 밀리면 같은 id 가 두 페이지에
 * 걸칠 수 있어 — React key 중복 경고와 중복 카드를 막기 위해 — id 로 걸러낸다.
 */
export function mergePages<T extends { id: string }>(prev: T[], incoming: T[], page: number): T[] {
  if (page === 0) return incoming;
  const seen = new Set(prev.map((item) => item.id));
  const fresh = incoming.filter((item) => !seen.has(item.id));
  return fresh.length === 0 ? prev : [...prev, ...fresh];
}

/** 0건 화면이 풀어 줄 수 있는 사용자 조건 하나. */
export type RelaxCondition =
  | { kind: 'keyword'; keyword: string }
  | { kind: 'category'; category: string }
  | { kind: 'eventStatus'; status: string }
  | { kind: 'attribute'; id: AttributeChipId }
  /** 서버가 검색어에서 읽은 속성 조건 — 풀면 칩을 끄는 것이 아니라 그 param 의 해석을 끈다 */
  | { kind: 'interpreted'; param: string; ids: AttributeChipId[] }
  | { kind: 'region'; level: 'sigungu' | 'sido' | 'area'; code: string }
  | { kind: 'geo'; radiusKm: number };

/** 허브 질의를 만드는 사용자 상태 — 목록 질의와 같은 입력이다. */
export interface HubFilterState {
  keyword: string;
  category: string | null;
  listEventStatus: string | null;
  attributes: ReadonlySet<AttributeChipId>;
  areaCode: string | null;
  sidoCode: string | null;
  sigunguCode: string | null;
  geo: { radiusKm: number } | null;
  /** 응답에서 파생한 해석 조건(표시 상태) — `attributes` 와 따로 둔다 */
  interpreted?: ReadonlyArray<{ param: string; ids: AttributeChipId[] }>;
}

/**
 * 0건 화면의 해제 후보 — **실제 질의에 실린 사용자 조건**만 낸다. 화면이 대신 붙인 조건(분류를 안 골랐을 때의
 * 기본 분류, 행사 기본 상태, 검색어가 있을 때의 자동 NOT_ENDED)은 사용자가 풀 수 있는 것이 아니라서 뺀다.
 * 규칙은 PlacePage 의 목록 질의와 같아야 한다: 행사 분류에서는 속성이 질의에 실리지 않고,
 * `areaCode` 는 시도가 없을 때만 실린다. 지역은 가장 아래 단계 하나만 낸다.
 */
export function relaxConditions(s: HubFilterState): RelaxCondition[] {
  const out: RelaxCondition[] = [];
  if (s.keyword) out.push({ kind: 'keyword', keyword: s.keyword });
  if (s.category != null) out.push({ kind: 'category', category: s.category });
  if (s.category === EVENT_CATEGORY && s.listEventStatus != null) {
    out.push({ kind: 'eventStatus', status: s.listEventStatus });
  }
  if (s.category !== EVENT_CATEGORY) {
    for (const id of s.attributes) out.push({ kind: 'attribute', id });
    for (const c of s.interpreted ?? []) out.push({ kind: 'interpreted', param: c.param, ids: c.ids });
  }
  if (s.sigunguCode) out.push({ kind: 'region', level: 'sigungu', code: s.sigunguCode });
  else if (s.sidoCode) out.push({ kind: 'region', level: 'sido', code: s.sidoCode });
  else if (s.areaCode) out.push({ kind: 'region', level: 'area', code: s.areaCode });
  if (s.geo) out.push({ kind: 'geo', radiusKm: s.geo.radiusKm });
  return out;
}

/** 「필터 N」이 세는 조건 — 분류·행사 상태·속성(검색어에서 읽은 속성 포함). 검색어·지역·반경은 툴바·지역 트리거가 이미 보여 주고, 지도 오버레이는 조건이 아니다. */
export type ActiveFilterCondition = Extract<RelaxCondition, { kind: 'category' | 'eventStatus' | 'attribute' | 'interpreted' }>;

/** 좁은 화면 「필터 N」과 요약 줄이 같이 쓰는 목록 — 실제 질의에 실린 조건(relaxConditions)에서 고른다. */
export function activeFilterConditions(s: HubFilterState): ActiveFilterCondition[] {
  return relaxConditions(s).filter(
    (c): c is ActiveFilterCondition =>
      c.kind === 'category' || c.kind === 'eventStatus' || c.kind === 'attribute' || c.kind === 'interpreted',
  );
}

export function activeFilterCount(s: HubFilterState): number {
  return activeFilterConditions(s).length;
}

/**
 * 좁은 화면 허브의 배치 — `listFirst` 는 목록이 먼저이고 지도는 전환, `mapSplit` 은 지도 아래 목록.
 * 실험 배정이 아니라 화면 배치라서 주소의 `layout` 으로만 고른다. 두 값 밖은 기본값으로 떨어뜨려
 * 쿼리 원문이 화면에 들어갈 길을 막는다.
 */
export type MobileLayout = 'listFirst' | 'mapSplit';
export const DEFAULT_MOBILE_LAYOUT: MobileLayout = 'listFirst';

export function parseMobileLayout(search: string): MobileLayout {
  const value = new URLSearchParams(search).get('layout');
  return value === 'listFirst' || value === 'mapSplit' ? value : DEFAULT_MOBILE_LAYOUT;
}

/**
 * 관광지 표시명 분리 — title 이 정제된 주 표시명, titleLocal 이 괄호에서 분리된 원어명.
 * 필드가 없는 구 응답, 빈 문자열, 주 표시명과 같은 값이면 보조명을 내지 않는다.
 * 두 이름을 다시 한 문자열로 합치는 소비처를 만들지 않는다 (백엔드가 분리한 이유가 사라진다).
 */
export function titleParts(doc: { title: string; titleLocal?: string | null }): {
  primary: string;
  secondary: string | null;
} {
  const local = (doc.titleLocal ?? '').trim();
  return { primary: doc.title, secondary: local && local !== doc.title ? local : null };
}

/**
 * 진짜 "없는 자원"과 일시적 장애를 가른다.
 *
 * 둘을 뭉뚱그려 "찾을 수 없습니다"를 띄우면, 게이트웨이가 잠깐 흔들린 사이 크롤러가
 * 본 페이지가 **200 인데 '찾을 수 없음' 문구**를 담게 된다 — 구글이 정의하는 Soft 404 다
 * (2026-08-22 /attractions/1 실측). 404 일 때만 "없음"이라고 말한다.
 */
export function isNotFoundError(error: unknown): boolean {
  const status = (error as { response?: { status?: number } } | null)?.response?.status;
  return status === 404 || status === 410;
}

/**
 * 유형별로 묶되 **한 줄로** 이어 붙인다 — 유형마다 캐로셀을 만들면 관광지 하나에
 * 가로 스크롤러가 셋 생겨 화면이 스크롤러 더미가 된다.
 *
 * 유형 순서는 그 자리에 실제로 많은 쪽이 앞이다 — 관광지마다 상점가인지 먹자골목인지 다르고,
 * 순서를 고정해 두면 해운대에서도 쇼핑이 음식 앞에 온다.
 * 각 유형은 거리순 앞에서부터 `perKind` 개만 가져간다.
 */
export function groupByCategory<T extends { category?: string | null }>(items: T[], perKind: number): T[] {
  const byCategory = new Map<string, T[]>();
  for (const item of items) {
    const key = item.category ?? '';
    const bucket = byCategory.get(key);
    if (bucket) bucket.push(item);
    else byCategory.set(key, [item]);
  }
  return [...byCategory.values()]
    .sort((a, b) => b.length - a.length)
    .map((bucket) => bucket.slice(0, perKind))
    .flat();
}

/**
 * 지도에 찍어도 되는 좌표인지.
 *
 * **원천이 틀린 좌표를 준다.** TourAPI 의 `계남근린공원`(contentId 2611568)은 주소가
 * 서울 양천구인데 mapx/mapy 가 117.99 / 19.69 로 온다 — 대만·필리핀 사이 바다다.
 * 같은 이름·같은 주소의 정상 레코드(3428372)가 따로 있는 중복이고, 원천에서 그렇게 준다.
 * 2026-09-05 기준 59,735건 중 39건(0.065%)이 이 범위 밖이고 2건은 0,0 이다.
 *
 * **값은 지우지 않는다** — 원천이 준 것은 그대로 두고 노출에서만 거른다
 * (data-sources.md §0 ②). 언젠가 원천이 고치면 그때부터 저절로 정상이 된다.
 *
 * 범위는 대한민국 극점 기준으로 조금 넉넉히: 남 마라도 33.06 · 북 고성 38.6 ·
 * 서 백령도 124.61 · 동 독도 131.87.
 */
export function isPlottable(lat: number | null | undefined, lng: number | null | undefined): boolean {
  if (lat == null || lng == null) return false;
  if (!Number.isFinite(lat) || !Number.isFinite(lng)) return false;
  return lat >= 33.0 && lat <= 38.7 && lng >= 124.5 && lng <= 132.0;
}

/* ─── detailIntro2 원문 펼치기 ───────────────────────────────────────────────
 * 원천은 같은 개념을 관광 타입마다 다른 키로 준다: `usetime` / `usetimeculture` /
 * `usetimeleports` / `opentimefood` …. 접미사를 떼고 개념 하나로 모으면 라벨 표를
 * 20개쯤으로 줄일 수 있고, **원천이 새 타입을 추가해도 따라간다.**
 */

/** 관광 타입 접미사 — 길이 내림차순으로 지워야 `food` 가 `lodging` 앞을 먹지 않는다. */
const TYPE_SUFFIXES = ['babycarriage', 'creditcard', 'festival', 'lodging', 'shopping',
                       'culture', 'leports', 'food'] as const;

export function introBaseKey(key: string): string {
  const lower = key.toLowerCase();
  // chk* 는 접미사가 개념의 일부다 (chkbabycarriage = 유모차) — 그것만 먼저 통과시킨다
  for (const concept of ['chkbabycarriage', 'chkcreditcard', 'chkpet']) {
    if (lower.startsWith(concept)) return concept;
  }
  for (const suffix of TYPE_SUFFIXES) {
    if (lower.endsWith(suffix) && lower.length > suffix.length) return lower.slice(0, -suffix.length);
  }
  return lower;
}

/** 화면에 낼 값이 아닌 것 — 식별자와 내부 번호. */
const INTRO_SKIP = new Set(['contentid', 'contenttypeid', 'lcnsno']);

/**
 * 파생 컬럼이 이미 보여 주는 개념 — 여기에 라벨을 달면 같은 값이 두 줄로 나온다.
 * 별도 제외 목록을 두지 않는 이유: 라벨이 없으면 어차피 안 나오므로 그 목록은 한 번도
 * 걸리지 않는 죽은 가드가 된다(실제로 그렇게 만들었다가 회귀가 안 물려서 걷어냈다).
 * 대신 **아래 표에 이 개념이 없다는 것**을 테스트가 지킨다.
 */
export const INTRO_DERIVED_CONCEPTS = ['usetime', 'opentime', 'restdate', 'usefee',
                                       'parking', 'parkingfee', 'infocenter'] as const;

export const INTRO_LABELS: Record<string, { ko: string; en: string }> = {
  expguide: { ko: '체험 안내', en: 'Programs' },
  expagerange: { ko: '체험 가능 연령', en: 'Age range' },
  spendtime: { ko: '소요시간', en: 'Time needed' },
  useseason: { ko: '이용 시기', en: 'Season' },
  accomcount: { ko: '수용 인원', en: 'Capacity' },
  chkbabycarriage: { ko: '유모차 대여', en: 'Stroller rental' },
  chkcreditcard: { ko: '신용카드', en: 'Credit cards' },
  chkpet: { ko: '반려동물 동반', en: 'Pets' },
  kidsfacility: { ko: '어린이 놀이방', en: 'Kids area' },
  restroom: { ko: '화장실', en: 'Restrooms' },
  firstmenu: { ko: '대표 메뉴', en: 'Signature dish' },
  treatmenu: { ko: '취급 메뉴', en: 'Menu' },
  saleitem: { ko: '판매 품목', en: 'Items sold' },
  fairday: { ko: '장서는 날', en: 'Market days' },
  opendate: { ko: '개장일', en: 'Opened' },
  scale: { ko: '규모', en: 'Scale' },
  heritage: { ko: '문화재 지정', en: 'Designated heritage' },
};

export interface IntroRow {
  key: string;
  label: string;
  value: string;
}

/**
 * 원문 JSON → 화면에 낼 줄 목록. 파생 컬럼이 이미 보여 주는 것과 식별자는 뺀다.
 *
 * **라벨이 없는 키는 내지 않는다** — 원천 키 이름(`chkcreditcardleports`)을 그대로
 * 라벨로 쓰면 안 보여 주느니만 못하다. 원천이 새 필드를 늘리면 여기 한 줄을 더한다.
 */
export function introRows(raw: string | null | undefined, lang: 'ko' | 'en'): IntroRow[] {
  if (!raw) return [];
  let parsed: unknown;
  try {
    parsed = JSON.parse(raw);
  } catch {
    return [];   // 원문이 깨져 있어도 화면은 살아야 한다
  }
  if (!parsed || typeof parsed !== 'object') return [];

  const rows: IntroRow[] = [];
  const used = new Set<string>();
  for (const [key, rawValue] of Object.entries(parsed as Record<string, unknown>)) {
    const value = String(rawValue ?? '').trim();
    if (!value) continue;
    const base = introBaseKey(key);
    if (INTRO_SKIP.has(base)) continue;

    // heritage1~3 은 지정 여부 플래그다 — 0 은 "아님" 이지 정보가 아니고, 1 이면 한 줄로 합친다
    const concept = /^heritage\d$/.test(base) ? 'heritage' : base;
    if (concept === 'heritage') {
      if (value !== '1' || used.has('heritage')) continue;
    }
    const label = INTRO_LABELS[concept];
    if (!label || used.has(concept)) continue;
    used.add(concept);
    rows.push({
      key: concept,
      label: lang === 'en' ? label.en : label.ko,
      value: concept === 'heritage' ? (lang === 'en' ? 'Yes' : '지정') : value,
    });
  }
  return rows;
}

/* ─── 개요 본문 정리 ────────────────────────────────────────────────────────
 * 원천(TourAPI)의 텍스트는 평문이 아니라 `<br />`·`&rsquo;` 가 섞인 문자열이다.
 * 정리 규칙은 **`seo/copy.mjs` 가 단일 원본**이다 — 화면만 정리하고 프리렌더가 안 거치면
 * 크롤러가 보는 본문에 태그가 글자로 남는다 (2026-09-10 실측: 프리렌더 3/800 에
 * `It&rsquo;s` 가 그대로). 빌드 스크립트는 .ts 를 로드하지 못해 .mjs 에 둔다.
 */
export { sourceText } from '../../seo/copy.mjs';

/** 개요 전용 별칭 — 호출부의 뜻이 드러나게 남긴다. */
export { sourceText as overviewText } from '../../seo/copy.mjs';

/** 원천 사진 주소 → 표시용(tong http 만 https). 원본은 copy.mjs — 빌드 스크립트·서버 렌더와 같은 규칙. */
export { secureImageUrl } from '../../seo/copy.mjs';


/** 갤러리 한 장. `name` 은 원천이 준 캡션인데 비어 있거나 엉뚱할 때가 있다. */
export interface GalleryImage {
  url: string;
  name: string;
  rights?: PhotoRights;
}

/**
 * 부가 사진 목록 (detailImage2 원문 → 화면용).
 *
 * 대표사진을 **맨 앞에 두고** 원문의 나머지를 잇는다 — 대표가 원문에도 들어 있으면
 * 중복되므로 URL 로 걸러낸다. 원천이 http/https 를 섞어 주므로 프로토콜은 비교에서 뺀다.
 * 내보내는 주소는 [secureImageUrl] 을 거친 표시용이다 — 중복 판정 키는 원천 값으로 만든다.
 */
export function galleryImages(
  raw: string | null | undefined,
  primaryUrl?: string | null,
  primaryCopyright?: string | null,
  source?: string | null,
  expectedContentId?: string | null,
): GalleryImage[] {
  const out: GalleryImage[] = [];
  const seen = new Map<string, GalleryImage>();
  const trackRights = source !== undefined || primaryCopyright !== undefined;
  const keyOf = (url: string) => url.replace(/^https?:/, '');

  const push = (url: unknown, name: unknown, code?: unknown, imageSource = source) => {
    const u = String(url ?? '').trim();
    if (!u) return;
    const rights = photoRights(u, imageSource, code);
    const existing = seen.get(keyOf(u));
    if (existing) {
      if (!existing.name) existing.name = String(name ?? '').trim();
      if (!existing.rights && code !== undefined) existing.rights = rights;
      if (existing.rights) {
        existing.rights.codes = [...new Set([...existing.rights.codes, ...rights.codes])];
        if (rights.source === 'unknown') existing.rights.source = 'unknown';
      }
      return;
    }
    const image: GalleryImage = { url: secureImageUrl(u), name: String(name ?? '').trim(),
      ...(trackRights || code !== undefined ? { rights } : {}) };
    seen.set(keyOf(u), image);
    out.push(image);
  };

  push(primaryUrl, '', primaryCopyright);
  if (!raw) return out;
  let parsed: unknown;
  try {
    parsed = JSON.parse(raw);
  } catch {
    return out;   // 원문이 깨져 있어도 화면은 살아야 한다
  }
  if (!Array.isArray(parsed)) return out;
  for (const item of parsed) {
    if (!item || typeof item !== 'object') continue;
    const row = item as Record<string, unknown>;
    // A row from a different/missing content binding cannot authorize this image.
    const matchedContent = expectedContentId == null ||
      (['string', 'number'].includes(typeof row.contentid) &&
       String(row.contentid) === expectedContentId && expectedContentId !== '');
    push(row.originimgurl ?? row.smallimageurl, row.imgname, row.cpyrhtDivCd,
      matchedContent ? source : null);
  }
  return out;
}

/**
 * 반복정보 (detailInfo2 원문 → 이용 안내 줄).
 *
 * **라벨을 우리가 만들지 않는다** — 원천이 `infoname` 으로 준다(「내국인예약안내」·「코스안내」).
 * 유형마다 항목이 달라 번역표를 두면 원천이 늘 때마다 화면에서 사라진다.
 * 표시 순서도 원천의 `serialnum` 을 따른다.
 */
export function repeatInfoRows(raw: string | null | undefined): IntroRow[] {
  if (!raw) return [];
  let parsed: unknown;
  try {
    parsed = JSON.parse(raw);
  } catch {
    return [];
  }
  if (!Array.isArray(parsed)) return [];

  const rows: { row: IntroRow; order: number }[] = [];
  parsed.forEach((item, i) => {
    if (!item || typeof item !== 'object') return;
    const r = item as Record<string, unknown>;
    const label = String(r.infoname ?? '').trim();
    const value = String(r.infotext ?? '').trim();
    if (!label || !value) return;
    const serial = Number(r.serialnum);
    rows.push({ row: { key: `info:${serial}:${label}`, label, value }, order: Number.isFinite(serial) ? serial : i });
  });
  rows.sort((a, b) => a.order - b.order);
  return rows.map((r) => r.row);
}


/**
 * 색인에 실린 링크 원문(`{ collected, deepLinks }`)을 화면 모양으로 푼다 (ADR-0095).
 *
 * 예전에는 상세를 열 때마다 `/api/places/attractions/{id}/links` 를 불렀는데, 그 호출은
 * **읽기가 아니라 쓰기**였다 — 수집 큐에 행을 올리는 부수효과가 있었다. 이제 링크는 색인이
 * 들고 있고, 큐는 인기 집계를 아는 수집기가 채운다.
 */
export function parseLinks(raw: string | null | undefined): AttractionLinks | null {
  if (!raw) return null;
  let parsed: unknown;
  try {
    parsed = JSON.parse(raw);
  } catch {
    return null;   // 원문이 깨져 있어도 화면은 살아야 한다
  }
  if (!parsed || typeof parsed !== 'object') return null;
  const row = parsed as Record<string, unknown>;
  return {
    collected: Array.isArray(row.collected) ? (row.collected as CollectedLink[]) : [],
    deepLinks: Array.isArray(row.deepLinks) ? (row.deepLinks as AttractionDeepLink[]) : [],
    // 색인 시점에는 대기 여부를 알 수 없다 — 화면은 이 값으로 스켈레톤을 그리지 않는다.
    pending: false,
  };
}

/** 보드 칸에 쓰는 시도의 짧은 이름 — 「강원특별자치도」→「강원」, 「충청북도」→「충북」, 「전남광주통합특별시」→「전남광주」 */
export function shortRegionName(name: string): string {
  const base = name.replace(/(특별자치도|특별자치시|통합특별시|특별시|광역시|도)$/, '');
  // 방위가 붙은 세 글자(충청북 · 전라남 · 경상북)는 첫 글자와 방위만 남긴다
  return /^(충청|전라|경상)[남북]$/.test(base) ? base[0] + base[2] : base;
}
