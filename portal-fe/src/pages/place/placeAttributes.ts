import type {
  Attraction,
  AttractionQuery,
  AttributeFacets,
  BarrierFreeFilterCode,
  InterpretedCondition,
  PlaceLang,
} from '../../api/placeApi';
import {
  PLACE_COURSE_TYPES,
  PLACE_EVENT_TYPES,
  PLACE_STAY_TYPES,
  attractionSourceName,
  placeIntroText,
  sourceText,
} from '../../seo/copy.mjs';
import { FREQUENTLY_CLICKED_MIN, SAVED_MIN } from './visitSignals';

/*
 * 속성 패싯 — 검색 화면의 속성 칩과 상세의 방문 정보 배지.
 *
 * 배지·지역 문구·섹션 제목은 서버 렌더(search `AttractionPageRenderer` 의 badges · regionSection · similarSection)와
 * **같은 문구·같은 순서**다. 크롤러가 읽은 본문과 하이드레이션 뒤 화면이 달라지지 않게 한다 —
 * 한쪽 문구를 고치면 다른 쪽도 고친다.
 */

export type AttributeChipId =
  | 'openToday'
  | 'parking'
  | 'creditCard'
  | 'strollerRental'
  | 'petAllowed'
  | 'petPartial'
  | 'admissionFree'
  | 'bfWheelchair'
  | 'bfElevator'
  | 'bfRestroom'
  | 'wellness';

/** 무장애 칩 → 서버 코드. 라벨 정밀도 95% 이상인 키만 연다(search `BarrierFreeInfo.FILTER_CODES`). */
const BARRIER_FREE_CHIPS: ReadonlyArray<[AttributeChipId, BarrierFreeFilterCode]> = [
  ['bfWheelchair', 'WHEELCHAIR'],
  ['bfElevator', 'ELEVATOR'],
  ['bfRestroom', 'RESTROOM'],
];

/**
 * `only` 가 있으면 그 언어 목록에만 칩을 둔다 — 그 언어 원천에 값이 없어 늘 0 인 칩은 두지 않는다.
 * 근거는 원천 값 실측 `docs/specs/2026-09-29-place-ssr-enrichment/implementation/attr-raw-values.json`:
 * 영문은 반려동물(`petAcmpyType`) 채움 0, 신용카드·유모차 대여는 영문 introKeys 에 키가 없고,
 * 무장애 원천은 국문뿐이다. 그래서 영문 칩은 정기휴무·주차·입장 무료·웰니스 넷이다.
 * 「오늘 정기휴무일 아님」은 요일 규칙만 보고 명절 휴무는 판정하지 않으므로 문구에 그 한계를 적는다.
 */
export const ATTRIBUTE_CHIPS: ReadonlyArray<{ id: AttributeChipId; ko: string; en: string; only?: PlaceLang }> = [
  { id: 'openToday', ko: '오늘 정기휴무일 아님(명절 제외)', en: 'Not a regular closing day today (holidays excluded)' },
  { id: 'parking', ko: '주차 가능', en: 'Parking' },
  { id: 'creditCard', ko: '신용카드', en: 'Credit cards', only: 'ko' },
  { id: 'strollerRental', ko: '유모차 대여', en: 'Stroller rental', only: 'ko' },
  { id: 'petAllowed', ko: '반려동물 동반', en: 'Pets allowed', only: 'ko' },
  { id: 'petPartial', ko: '반려동물 일부 구역', en: 'Pets in some areas', only: 'ko' },
  { id: 'admissionFree', ko: '입장 무료', en: 'Free admission' },
  { id: 'bfWheelchair', ko: '휠체어', en: 'Wheelchairs', only: 'ko' },
  { id: 'bfElevator', ko: '엘리베이터', en: 'Elevator', only: 'ko' },
  { id: 'bfRestroom', ko: '장애인 화장실', en: 'Accessible restroom', only: 'ko' },
  { id: 'wellness', ko: '웰니스 관광', en: 'Wellness tourism' },
];

export type AttributeShortcut = {
  id: string;
  label: string;
  ids: readonly AttributeChipId[];
  excludes: readonly AttributeChipId[];
};

/** Combinations of existing visitor-info filters; counts and availability remain server-owned. */
export const ATTRIBUTE_SHORTCUTS: readonly AttributeShortcut[] = [
  { id: 'stroller', label: '입장 무료·유모차 대여', ids: ['admissionFree', 'strollerRental'], excludes: [] },
  { id: 'pets', label: '입장 무료·반려동물 동반·주차', ids: ['admissionFree', 'petAllowed', 'parking'], excludes: ['petPartial'] },
  { id: 'facilities', label: '휠체어·엘리베이터·장애인 화장실', ids: ['bfWheelchair', 'bfElevator', 'bfRestroom'], excludes: [] },
];

export const attributeShortcutSelected = (selected: ReadonlySet<AttributeChipId>, shortcut: AttributeShortcut): boolean =>
  shortcut.ids.every(id => selected.has(id)) && shortcut.excludes.every(id => !selected.has(id));

/** No separate shortcut state: individual chips, clear actions and restored filters stay in sync. */
export function applyAttributeShortcut(selected: ReadonlySet<AttributeChipId>, shortcut: AttributeShortcut, enable: boolean): ReadonlySet<AttributeChipId> {
  const next = new Set(selected);
  shortcut.ids.forEach(id => { if (enable) next.add(id); else next.delete(id); });
  if (enable) shortcut.excludes.forEach(id => next.delete(id));
  return next;
}

/**
 * 그 언어의 칩 목록. 고른 칩(`selected`)은 그 언어 목록에 없어도 끝에 붙인다 — 국문에서 고른 국문 전용 칩이
 * 언어를 바꾼 뒤에도 질의에 걸려 있으므로 화면에서 보이고 풀 수 있어야 한다.
 */
export function attributeChips(lang: PlaceLang, selected: ReadonlySet<AttributeChipId> = new Set()) {
  const listed = ATTRIBUTE_CHIPS.filter((chip) => chip.only == null || chip.only === lang);
  const extra = ATTRIBUTE_CHIPS.filter((chip) => selected.has(chip.id) && !listed.includes(chip));
  return [...listed, ...extra];
}

export const ATTRIBUTE_CAPTION: Record<PlaceLang, string> = {
  ko: '정보가 있는 곳만 거릅니다',
  en: 'Filters only places that list this information',
};

/** 고른 칩 → 검색 파라미터. 반려동물 두 칩은 한 파라미터(CSV, OR)로 합친다. */
export function attributeQuery(selected: ReadonlySet<AttributeChipId>): Pick<
  AttractionQuery,
  'openToday' | 'parking' | 'creditCard' | 'strollerRental' | 'pet' | 'admission' | 'barrierFree' | 'wellness'
> {
  const barrierFree = BARRIER_FREE_CHIPS.filter(([chip]) => selected.has(chip)).map(([, code]) => code);
  const pet: Array<'ALLOWED' | 'PARTIAL'> = [];
  if (selected.has('petAllowed')) pet.push('ALLOWED');
  if (selected.has('petPartial')) pet.push('PARTIAL');
  return {
    openToday: selected.has('openToday') || undefined,
    parking: selected.has('parking') ? 'YES' : undefined,
    creditCard: selected.has('creditCard') ? 'YES' : undefined,
    strollerRental: selected.has('strollerRental') ? 'YES' : undefined,
    pet: pet.length > 0 ? pet : undefined,
    admission: selected.has('admissionFree') ? 'FREE' : undefined,
    barrierFree: barrierFree.length > 0 ? barrierFree : undefined,
    wellness: selected.has('wellness') || undefined,
  };
}

type AttributeParams = ReturnType<typeof attributeQuery>;

/** 칩 하나를 켰을 때 실리는 (param, 값 목록) — 역변환이 같은 변환을 쓰도록 여기서만 만든다 */
function chipParams(id: AttributeChipId): Array<[string, string[]]> {
  return Object.entries(attributeQuery(new Set([id])) as AttributeParams)
    .filter(([, v]) => v != null)
    .map(([param, v]) => [param, Array.isArray(v) ? v.map(String) : [String(v)]]);
}

/** 속성 칩이 만드는 param 이름 전부 — 저장값 검증이 쓴다 */
export const ATTRIBUTE_PARAMS: readonly string[] = [
  ...new Set(ATTRIBUTE_CHIPS.flatMap((chip) => chipParams(chip.id).map(([param]) => param))),
];

/**
 * 서버가 해석한 조건(`param=value`) → 켜진 것으로 그릴 칩. `attributeQuery` 를 거꾸로 쓴다 —
 * 칩 하나가 내는 값이 해석 값 안에 다 들어 있으면 그 칩이다(`pet=ALLOWED,PARTIAL` 은 두 칩).
 */
export function interpretedChipIds(condition: Pick<InterpretedCondition, 'param' | 'value'>): AttributeChipId[] {
  const values = condition.value.split(',').map((v) => v.trim());
  return ATTRIBUTE_CHIPS.map((chip) => chip.id).filter((id) =>
    chipParams(id).some(([param, vs]) => param === condition.param && vs.every((v) => values.includes(v))),
  );
}


/**
 * 해석 안내 줄 — 「‘주차 되는’·‘반려견 동반’을 주차 가능·반려동물 동반 조건으로 읽었습니다. 정보가 있는 곳만 거릅니다」.
 * 칩 이름은 해석이 켠 첫 칩(PET 은 「반려동물 동반」), 뒷문장은 칩 묶음의 고지(`ATTRIBUTE_CAPTION`)를 그대로 쓴다.
 * 원문은 사용자 입력이라 이 문자열은 텍스트 노드로만 넣는다.
 */
export function interpretedNotice(lang: PlaceLang, conditions: ReadonlyArray<InterpretedCondition>): string | null {
  const named = conditions
    .map((c) => ({ phrase: c.phrase, chip: ATTRIBUTE_CHIPS.find((chip) => chip.id === interpretedChipIds(c)[0]) }))
    .filter((c): c is { phrase: string; chip: (typeof ATTRIBUTE_CHIPS)[number] } => c.chip != null);
  if (named.length === 0) return null;
  const names = named.map((c) => c.chip[lang]);
  if (lang === 'en') {
    return `Read ${named.map((c) => `‘${c.phrase}’`).join(' · ')} as ${names.join(' · ')}. ${ATTRIBUTE_CAPTION.en}`;
  }
  const phrases = named.map((c) => `‘${c.phrase}’`).join('·');
  return `${phrases} 표현은 ${names.join('·')} 조건으로 적용했습니다. ${ATTRIBUTE_CAPTION.ko}`;
}

/** 칩의 건수. 건수를 못 받았으면(null) null — 0 과 다른 뜻이다(모름 ≠ 없음). */
export function chipCount(facets: AttributeFacets | null | undefined, id: AttributeChipId): number | null {
  if (!facets) return null;
  switch (id) {
    case 'openToday': return facets.openToday ?? 0;
    case 'parking': return facets.parking?.YES ?? 0;
    case 'creditCard': return facets.creditCard?.YES ?? 0;
    case 'strollerRental': return facets.strollerRental?.YES ?? 0;
    case 'petAllowed': return facets.pet?.ALLOWED ?? 0;
    case 'petPartial': return facets.pet?.PARTIAL ?? 0;
    case 'admissionFree': return facets.admission?.FREE ?? 0;
    case 'bfWheelchair': return facets.barrierFree?.WHEELCHAIR ?? 0;
    case 'bfElevator': return facets.barrierFree?.ELEVATOR ?? 0;
    case 'bfRestroom': return facets.barrierFree?.RESTROOM ?? 0;
    case 'wellness': return facets.wellness ?? 0;
  }
}

/*
 * 접근성 정보(원천: 무장애 여행) — 서버 렌더(search `AttractionPageRenderer.barrierFreeSection`)와 같은 표 · 같은 순서 · 같은 문구.
 * 키 표는 search `BarrierFreeInfo.KEYS` 와 같다(원천 키 이름의 오타 `braile` 은 원천 그대로).
 */
const BARRIER_FREE_KEYS: ReadonlyArray<{ key: string; ko: string; en: string }> = [
  { key: 'parking', ko: '주차', en: 'Parking' },
  { key: 'publictransport', ko: '대중교통', en: 'Public transport' },
  { key: 'route', ko: '접근로', en: 'Access route' },
  { key: 'ticketoffice', ko: '매표소', en: 'Ticket office' },
  { key: 'promotion', ko: '홍보물', en: 'Brochures' },
  { key: 'wheelchair', ko: '휠체어', en: 'Wheelchairs' },
  { key: 'exit', ko: '출입통로', en: 'Entrance' },
  { key: 'elevator', ko: '엘리베이터', en: 'Elevator' },
  { key: 'restroom', ko: '화장실', en: 'Restrooms' },
  { key: 'auditorium', ko: '관람석', en: 'Seating' },
  { key: 'room', ko: '객실', en: 'Rooms' },
  { key: 'handicapetc', ko: '지체장애 기타', en: 'Mobility, other' },
  { key: 'braileblock', ko: '점자블록', en: 'Tactile paving' },
  { key: 'helpdog', ko: '보조견 동반', en: 'Assistance dogs' },
  { key: 'guidehuman', ko: '안내요원', en: 'Guide staff' },
  { key: 'audioguide', ko: '오디오가이드', en: 'Audio guide' },
  { key: 'bigprint', ko: '큰활자 홍보물', en: 'Large print' },
  { key: 'brailepromotion', ko: '점자 홍보물', en: 'Braille materials' },
  { key: 'guidesystem', ko: '유도안내설비', en: 'Guidance system' },
  { key: 'blindhandicapetc', ko: '시각장애 기타', en: 'Vision, other' },
  { key: 'signguide', ko: '수어 안내', en: 'Sign language' },
  { key: 'videoguide', ko: '자막 영상 안내', en: 'Captioned video' },
  { key: 'hearingroom', ko: '청각장애 객실', en: 'Rooms for hearing impaired' },
  { key: 'hearinghandicapetc', ko: '청각장애 기타', en: 'Hearing, other' },
  { key: 'stroller', ko: '유모차', en: 'Strollers' },
  { key: 'lactationroom', ko: '수유실', en: 'Nursing room' },
  { key: 'babysparechair', ko: '유아용 의자', en: 'Baby chairs' },
  { key: 'infantsfamilyetc', ko: '영유아 가족 기타', en: 'Families with infants, other' },
];

/** 상세 위쪽 아이콘 줄 — 긍정 코드만, 이 순서(search `BarrierFreeInfo.ICONS`) */
const BARRIER_FREE_ICONS: ReadonlyArray<{ code: string; ko: string; en: string }> = [
  { code: 'WHEELCHAIR', ko: '휠체어', en: 'Wheelchairs' },
  { code: 'ELEVATOR', ko: '엘리베이터', en: 'Elevator' },
  { code: 'RESTROOM', ko: '장애인 화장실', en: 'Accessible restroom' },
  { code: 'PARKING', ko: '장애인 주차', en: 'Accessible parking' },
  { code: 'STROLLER', ko: '유모차', en: 'Strollers' },
  { code: 'LACTATION_ROOM', ko: '수유실', en: 'Nursing room' },
];

export const BARRIER_FREE_TITLE: Record<PlaceLang, string> = { ko: '접근성 정보', en: 'Accessibility' };
/** 원천 문장을 펼치는 줄 — 몇 항목인지 미리 보인다 */
export const BARRIER_FREE_DETAILS: Record<PlaceLang, (n: number) => string> = {
  ko: (n) => `접근성 상세 ${n}항목`,
  en: (n) => `Accessibility details (${n})`,
};

export function barrierFreeIcons(a: Attraction, lang: PlaceLang): string[] {
  const flags = a.barrierFree ?? [];
  return BARRIER_FREE_ICONS.filter((i) => flags.includes(i.code)).map((i) => i[lang]);
}

/** 원천 키 순서대로, 값이 있는 줄만 (라벨, 원문 평문) — 문장은 고치지 않는다 */
export function barrierFreeRows(a: Attraction, lang: PlaceLang): Array<{ key: string; label: string; value: string }> {
  const detail = a.barrierFreeDetail ?? {};
  return BARRIER_FREE_KEYS
    .map((k) => ({ key: k.key, label: k[lang], value: detail[k.key] == null ? '' : sourceText(String(detail[k.key])) }))
    .filter((r) => r.value.length > 0);
}

/** 「웰니스 관광 · {테마 이름}」 — 테마가 없으면 null, 이름을 모르면 앞말만 */
export function wellnessLine(a: Attraction, lang: PlaceLang): string | null {
  if (!a.wellnessTheme) return null;
  const head = lang === 'en' ? 'Wellness tourism' : '웰니스 관광';
  const name = a.wellnessThemeName?.trim();
  return name ? `${head} · ${name}` : head;
}

/**
 * 출처 — TourAPI 에 이 관광지가 실제로 쓴 관광공사 원천 이름을 잇는다(서버 렌더 `sourceLine` 과 같은 문구).
 * 출처표시 의무 문구라 원천(`source`)을 몰라도 비우지 않는다 — 첫 항목은 고캠핑 원천일 때만 고캠핑이고 그 밖은
 * 고정 문구다. 첫 항목이 고캠핑이면 뒤에 덧붙는 「고캠핑」은 빼서 한 번만 낸다.
 */
export function placeSourceLine(a: Attraction | null | undefined, lang: PlaceLang): string {
  const en = lang === 'en';
  const hasBarrierFree = (a?.barrierFree?.length ?? 0) > 0 || Object.keys(a?.barrierFreeDetail ?? {}).length > 0;
  const fromGoCamping = a?.source === 'GOCAMPING';
  return [
    fromGoCamping
      ? `${en ? 'Source' : '출처'}: ${attractionSourceName('GOCAMPING', lang)}`
      : en ? 'Source: Korea Tourism Organization TourAPI' : '출처: 한국관광공사 TourAPI',
    hasBarrierFree ? (en ? 'Barrier-free travel' : '무장애 여행 정보') : null,
    a?.wellnessTheme ? (en ? 'Wellness tourism' : '웰니스관광 정보') : null,
    a?.camping && !fromGoCamping ? (en ? 'GoCamping' : '고캠핑') : null,
    (a?.relatedPlaces?.length ?? 0) > 0 ? (en ? 'Big Data (related attractions)' : '빅데이터 서비스(연관 관광지)') : null,
  ].filter((s): s is string => s != null).join(' · ');
}

/** 고캠핑 사이트 수 키 — (원문 키, 국문, 영문). 서버 렌더 `CAMPING_SITES` 와 같은 순서 */
const CAMPING_SITES: Array<[string, string, string]> = [
  ['gnrlSiteCo', '일반', 'Tent'],
  ['autoSiteCo', '자동차', 'Auto'],
  ['glampSiteCo', '글램핑', 'Glamping'],
  ['caravSiteCo', '카라반', 'Caravan'],
  ['indvdlCaravSiteCo', '개인 카라반', 'Own caravan'],
];

/**
 * 「캠핑장 정보」 줄 — 고캠핑 원문 중 place 가 고른 키(JSON 객체 문자열). 서버 렌더 `campingSection` 과 같은 줄·순서·문구.
 * 사이트 수는 0 인 종류를 뺀다. 원문을 못 읽으면 빈 목록.
 */
export function campingRows(raw: string | null | undefined, lang: PlaceLang): Array<{ label: string; value: string }> {
  if (!raw) return [];
  let node: Record<string, unknown>;
  try {
    const parsed: unknown = JSON.parse(raw);
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return [];
    node = parsed as Record<string, unknown>;
  } catch {
    return [];
  }
  const en = lang === 'en';
  const v = (key: string) => (typeof node[key] === 'string' ? (node[key] as string).trim() : '') || null;
  const sites = CAMPING_SITES.flatMap(([key, ko, enLabel]) => {
    const n = Number.parseInt(v(key) ?? '', 10);
    return Number.isFinite(n) && n > 0 ? [`${en ? enLabel : ko} ${n}`] : [];
  }).join(' · ');
  const comma = (s: string) => s.replace(/,/g, ', ');
  const rows: Array<[string, string | null]> = [
    [en ? 'Type' : '업종', v('induty') && comma(v('induty')!)],
    [en ? 'Sites' : '사이트', sites || null],
    [en ? 'Facilities' : '부대시설', v('sbrsCl') && comma(v('sbrsCl')!)],
    [en ? 'Pets' : '반려동물 동반', v('animalCmgCl')],
    [en ? 'Season' : '운영 기간', v('operPdCl') && comma(v('operPdCl')!)],
    [en ? 'Days' : '운영일', v('operDeCl')],
    [en ? 'Status' : '운영 상태', v('manageSttus')],
  ];
  return rows.flatMap(([label, value]) => (value ? [{ label, value }] : []));
}

const KO_DAY: Record<string, string> = { MON: '월', TUE: '화', WED: '수', THU: '목', FRI: '금', SAT: '토', SUN: '일' };
const EN_DAY: Record<string, string> = {
  MON: 'Monday', TUE: 'Tuesday', WED: 'Wednesday', THU: 'Thursday', FRI: 'Friday', SAT: 'Saturday', SUN: 'Sunday',
};
const WEEK_ORDER = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN'];
/** 카드처럼 좁은 자리의 영문 요일 — 세 글자 */
const EN_DAY_SHORT: Record<string, string> = {
  MON: 'Mon', TUE: 'Tue', WED: 'Wed', THU: 'Thu', FRI: 'Fri', SAT: 'Sat', SUN: 'Sun',
};

function closureBadge(a: Attraction, en: boolean): string | null {
  switch (a.closureState) {
    case 'ALWAYS_OPEN': return en ? 'Open every day' : '연중무휴';
    case 'NO_WEEKLY': return en ? 'No weekly closing day' : '매주 쉬는 요일 없음';
    case 'WEEKLY': {
      // 요일 없는 WEEKLY 는 서버도 「모름」으로 읽는다 — 배지를 내지 않는다
      const days = WEEK_ORDER.filter((d) => (a.closedWeekdays ?? []).includes(d));
      if (days.length === 0) return null;
      return en
        ? 'Closed on ' + days.map((d) => `${EN_DAY[d]}s`).join(', ')
        : '매주 ' + days.map((d) => KO_DAY[d]).join('·') + '요일 휴무';
    }
    default: return null;
  }
}

function availability(value: string | null | undefined, yes: string, no: string): string | null {
  if (value === 'YES') return yes;
  if (value === 'NO') return no;
  return null;
}

/** 「많이 클릭한 곳」 최소 표본 — 원본은 방문 근거 모듈(`visitSignals.ts`)이다. 여기서는 다시 내보내기만 한다. */
export { FREQUENTLY_CLICKED_MIN };

/**
 * 방문 정보 배지 — 해석된 값만. `UNKNOWN` 은 그리지 않는다(「모른다」가 「아니다」로 읽히지 않게).
 * 순서: 정기휴무 · 주차 · 반려동물 · 신용카드 · 유모차 대여 · 입장료 · 많이 클릭한 곳.
 */
export function visitorBadges(a: Attraction, lang: PlaceLang): string[] {
  const en = lang === 'en';
  const pet =
    a.petPolicy === 'ALLOWED' ? (en ? 'Pets allowed' : '반려동물 동반 가능')
      : a.petPolicy === 'PARTIAL' ? (en ? 'Pets allowed in some areas' : '반려동물 일부 구역 동반 가능')
        : null;
  const admission =
    a.attrAdmission === 'FREE' ? (en ? 'Free admission' : '입장 무료')
      : a.attrAdmission === 'PAID' ? (en ? 'Paid admission' : '입장 유료')
        : null;
  return [
    closureBadge(a, en),
    availability(a.attrParking, en ? 'Parking available' : '주차 가능', en ? 'No parking' : '주차 불가'),
    pet,
    availability(a.attrCreditCard, en ? 'Credit cards accepted' : '신용카드 가능', en ? 'Credit cards not accepted' : '신용카드 불가'),
    availability(a.attrStrollerRental, en ? 'Stroller rental' : '유모차 대여', en ? 'No stroller rental' : '유모차 대여 없음'),
    admission,
    (a.uniqueClickers14d ?? 0) >= FREQUENTLY_CLICKED_MIN ? (en ? 'Frequently clicked' : '많이 클릭한 곳') : null,
  ].filter((s): s is string => s != null);
}

/** 값이 없는 칸 — 「불가」「아니오」로 바꾸지 않는다(모름 ≠ 없음) */
export const NOT_PROVIDED: Record<PlaceLang, string> = { ko: '정보 없음', en: 'Not provided' };

const VISIT_SUMMARY_LABELS: Record<PlaceLang, readonly string[]> = {
  ko: ['요금', '이용시간', '쉬는 날', '주차', '반려동물', '무장애', '확인 상태'],
  en: ['Admission', 'Hours', 'Closed', 'Parking', 'Pets', 'Accessibility', 'Data status'],
};

export interface VisitSummary {
  /** 칸 — 표 순서 그대로. 값이 없는 칸은 빼고 「확인 상태」는 늘 마지막에 둔다. 값이 두 줄이면 `\n` 으로 잇는다. */
  rows: Array<{ label: string; value: string }>;
  /** 칸이 없는 배지(신용카드 · 유모차 대여 · 많이 클릭한 곳)를 「 · 」로 이은 줄. 없으면 null */
  badgeLine: string | null;
}

/** `yyyy-MM-ddTHH:mm:ss` → `yyyy-MM-dd`. 날짜 모양이 아니면 null */
function sourceDate(value: string | null | undefined): string | null {
  return value?.match(/^\d{4}-\d{2}-\d{2}/)?.[0] ?? null;
}

/**
 * 방문 요약 칸 값의 빈 줄을 한 줄바꿈으로 줄인다 — 원천은 「<br>」 뒤에 줄바꿈을 또 붙여 보내는 곳이 많아
 * 평문화하면 줄마다 빈 줄이 끼고, 칸이 길어져 첫 화면의 길찾기를 밀어낸다. 표시 값에만 거는 규칙이다
 * (원천·색인 원문과 「이용 안내」 등 다른 절은 그대로). 서버 렌더 `visitSummaryValue` 와 같은 규칙.
 */
function visitSummaryValue(value: string): string {
  return value.replace(/\n(?:[ \t]*\n)+/g, '\n');
}

/**
 * 방문 요약 — 상세 첫 화면의 칸 목록과 배지 줄. 행사·숙박·코스가 아닌 유형에 붙는다.
 *
 * 서버 렌더(search `AttractionPageRenderer` 의 `visit-summary`·`visit-badges` 절)가 같은 칸·같은 문구를 내고
 * `VisitSummaryParityTest` 가 이 함수의 출력(`visit-summary-golden.json`)과 비교한다 — 한쪽 문구를 고치면 골든이 바뀐다.
 * 원문 값은 `sourceText` 를 한 번 거친다(칸 안의 빈 줄은 `visitSummaryValue` 가 한 줄바꿈으로 줄인다). `feeText` 는 색인이 이미 정규화한 평문이라 다시 거치지 않는다
 * (두 번 걸면 디코드된 「<어린이>」가 태그로 지워진다).
 */
export function visitSummary(a: Attraction, lang: PlaceLang): VisitSummary {
  const en = lang === 'en';
  const na = NOT_PROVIDED[lang];
  const lines = (...values: Array<string | null | undefined>) => [...new Map(values.filter((v): v is string => !!v).map((value) => [value.replace(/\s+/g, ''), value])).values()].join('\n');
  const pet =
    a.petPolicy === 'ALLOWED' ? (en ? 'Pets allowed' : '반려동물 동반 가능')
      : a.petPolicy === 'PARTIAL' ? (en ? 'Pets allowed in some areas' : '반려동물 일부 구역 동반 가능')
        : sourceText(a.petAcmpyType);
  const source = attractionSourceName(a.source, lang);
  const fee = sourceText(a.parkingFee);
  const parkingFee = ['-', 'n/a', '정보 없음', 'not provided'].includes(fee.toLowerCase()) ? '' : fee;
  const updated = sourceDate(a.modifiedAt);
  const status = en
    ? `Source: ${source ?? na} · Source updated: ${updated ?? na} · Collected: ${na}`
    : `출처: ${source ?? na} · 원천 갱신일: ${updated ?? na} · 수집일: ${na}`;
  const values = [
    a.feeText != null ? a.feeText : sourceText(a.useFee),
    sourceText(a.useTime),
    lines(closureBadge(a, en), sourceText(a.restDate)),
    lines(availability(a.attrParking, en ? 'Parking available' : '주차 가능', en ? 'No parking' : '주차 불가'), sourceText(a.parking),
      parkingFee ? `${en ? 'Parking fee' : '주차요금'}: ${parkingFee}` : null),
    pet,
    barrierFreeIcons(a, lang).join(' · '),
    status,
  ];
  const badges = [
    availability(a.attrCreditCard, en ? 'Credit cards accepted' : '신용카드 가능', en ? 'Credit cards not accepted' : '신용카드 불가'),
    availability(a.attrStrollerRental, en ? 'Stroller rental' : '유모차 대여', en ? 'No stroller rental' : '유모차 대여 없음'),
    (a.uniqueClickers14d ?? 0) >= FREQUENTLY_CLICKED_MIN ? (en ? 'Frequently clicked' : '많이 클릭한 곳') : null,
  ].filter((s): s is string => s != null);
  return {
    // 값 없는 칸은 줄째 뺀다 — 「정보 없음」 줄이 여럿이면 화면이 비고 검색엔진에는 템플릿만 남은 얇은 페이지로 읽힌다.
    // 「불가」로 채우지 않는 규칙(모름 ≠ 없음)은 그대로다
    rows: VISIT_SUMMARY_LABELS[lang]
      .map((label, i) => ({ label, value: values[i] ? visitSummaryValue(values[i]) : '' }))
      .filter((row) => row.value !== ''),
    badgeLine: badges.length > 0 ? badges.join(' · ') : null,
  };
}

/**
 * 원천 관광 유형(contentTypeId) 이름 — 서버 렌더의 CONTENT_TYPE_KO · CONTENT_TYPE_EN 과 같은 표.
 * 국문·영문 서비스의 코드 체계가 다르다 (place-ingest `sync_tour.py` CONTENT_TYPES).
 */
const CONTENT_TYPE_KO: Record<string, string> = {
  '12': '관광지', '14': '문화시설', '15': '축제·행사', '25': '여행코스',
  '28': '레포츠', '32': '숙박', '38': '쇼핑', '39': '음식점',
};
const CONTENT_TYPE_EN: Record<string, string> = {
  '76': 'attractions', '78': 'cultural sites', '85': 'festivals', '75': 'leisure spots',
  '80': 'places to stay', '79': 'shopping spots', '82': 'restaurants', '77': 'transport hubs',
};

/**
 * 「{시군구} {유형} N곳 중 {분류} M곳」 / 「{분류} {M} of {N} {유형} in {시군구}」.
 *
 * 유형을 모르면 null 이다. 서버는 문서의 유형 코드를 알지만 화면이 받는 상세 응답에는 아직 없다 —
 * 「관광지」로 짐작해 넣으면 문화시설 문서에서 N 이 무엇을 센 수인지가 틀린다.
 */
export function regionPhrase(a: Attraction, lang: PlaceLang): string | null {
  const region = a.region;
  if (!region) return null;
  const en = lang === 'en';
  const type = a.contentTypeId ? (en ? CONTENT_TYPE_EN : CONTENT_TYPE_KO)[a.contentTypeId] : undefined;
  if (!type) return null;
  // 끝난 행사 자기 문서는 후보에서 빠져 건수가 0 일 수 있다 — 「0곳」은 그리지 않는다(서버 렌더와 같은 규칙)
  if (region.typeCount <= 0) return null;
  const place = regionPlaceName(a, lang);
  const category = region.categoryName?.trim() || null;
  if (category != null && region.categoryCount != null && region.categoryCount > 0) {
    return en
      ? `${category} ${region.categoryCount} of ${region.typeCount} ${type} in ${place}`
      : `${place} ${type} ${region.typeCount}곳 중 ${category} ${region.categoryCount}곳`;
  }
  return en ? `${region.typeCount} ${type} in ${place}` : `${place} ${type} ${region.typeCount}곳`;
}

export function regionPlaceName(a: Attraction, lang: PlaceLang): string {
  return a.region?.sigunguName?.trim() || (lang === 'en' ? 'this district' : '이 지역');
}

/** 시군구 허브 코드(시도 2자리 + 시군구). 둘 중 하나라도 없으면 null — 링크를 걸지 않는다. */
export function regionHubCode(a: Attraction): string | null {
  const sido = a.sidoCode?.trim();
  const sigungu = a.region?.ldongSignguCd?.trim();
  return sido && sigungu ? sido + sigungu : null;
}

/** 서버 렌더 `distance` 와 같은 표기 — 1km 미만은 m, 이상은 소수 한 자리 km. */
export function distanceLabel(meters: number): string {
  return meters < 1000 ? `${meters}m` : `${(meters / 1000).toFixed(1)}km`;
}

/*
 * 허브 결과 카드 — 「어디 · 오늘 가도 되는지 · 무엇이 되는지」. 카드는 이 결과만 그린다.
 * 카드 상태 배지는 확인된 값만, 최대 3개, 순서는 휴무 → 무료 → 반려 → 무장애 → 주차다 — 반려·무장애 동반
 * 방문자의 조건이 상한에서 먼저 잘리지 않게 주차를 맨 뒤에 둔다. 상세의 「배지 줄」과 다른 것이고,
 * 배지가 없다는 것은 「아니다」가 아니다(부정값·UNKNOWN 은 그리지 않는다 — 상세의 「정보 없음」이 그 몫이다).
 * 「영업 중」은 쓰지 않는다 — 원천에 시각이 없고 명절 휴무를 모른다.
 */
export type CardBadgeCode =
  | 'closedToday'
  | 'weeklyClosed'
  | 'alwaysOpen'
  | 'free'
  | 'pet'
  | 'petPartial'
  | 'barrierFree'
  | 'parking';

export interface CardBadge {
  code: CardBadgeCode;
  text: string;
  /** 읽기 도구용 문구 — 보이는 글자가 줄임말일 때만(오늘 휴무는 「규칙 기준」임을 말한다) */
  srText?: string;
}

export interface CardFacts {
  regionLabel: string | null;
  badges: CardBadge[];
  distance: string | null;
  /** 보이는 「찜 n」(label)과 읽기 문구(srLabel) — 카드가 통째로 링크라 aria-label 은 읽히지 않는다 */
  saved: { count: number; label: string; srLabel: string } | null;
}

const CARD_BADGE_MAX = 3;

/** 'YYYY-MM-DD' 의 요일 — 기기 시간대와 무관하게 그 날짜 자체의 요일 */
function weekdayOf(date: string): string {
  return WEEK_ORDER[(new Date(`${date}T00:00:00Z`).getUTCDay() + 6) % 7];
}

function closureCardBadge(a: Attraction, en: boolean, today: string): CardBadge | null {
  if (a.closureState === 'ALWAYS_OPEN') return { code: 'alwaysOpen', text: en ? 'Open every day' : '연중무휴' };
  if (a.closureState !== 'WEEKLY') return null;
  // 요일 없는 WEEKLY 는 「모름」이다 — closureBadge 와 같은 판정
  const days = WEEK_ORDER.filter((d) => (a.closedWeekdays ?? []).includes(d));
  if (days.length === 0) return null;
  const ko = days.map((d) => KO_DAY[d]).join('·');
  const enDays = days.map((d) => EN_DAY_SHORT[d]).join(', ');
  if (days.includes(weekdayOf(today))) {
    return en
      ? { code: 'closedToday', text: 'Regular closing day today', srText: `Regular closing day today (weekly rule: ${enDays})` }
      : { code: 'closedToday', text: '오늘은 정기휴무일', srText: `오늘은 정기휴무일(매주 ${ko} 휴무 규칙 기준)` };
  }
  return { code: 'weeklyClosed', text: en ? `Closed ${enDays}` : `${ko} 휴무` };
}

/**
 * @param today 오늘 KST 날짜(`YYYY-MM-DD`) — 호출부가 렌더마다 `todayKst()` 로 넘긴다. 여기서는 시계를 읽지 않는다.
 */
export function cardFacts(a: Attraction, lang: PlaceLang, today: string): CardFacts {
  const en = lang === 'en';
  const sido = a.sidoName?.trim() || null;
  const sigungu = a.sigunguName?.trim() || null;
  const regionLabel =
    sido && sigungu && sigungu !== sido ? (en ? `${sigungu}, ${sido}` : `${sido} ${sigungu}`) : (sido ?? sigungu);

  const badges: CardBadge[] = [];
  if (placeKind(a.contentTypeId) !== 'event') {
    const closure = closureCardBadge(a, en, today);
    if (closure) badges.push(closure);
    if (a.attrAdmission === 'FREE') badges.push({ code: 'free', text: en ? 'Free admission' : '입장 무료' });
    if (a.petPolicy === 'ALLOWED') badges.push({ code: 'pet', text: en ? 'Pets allowed' : '반려동물 동반' });
    if (a.petPolicy === 'PARTIAL') badges.push({ code: 'petPartial', text: en ? 'Pets in some areas' : '반려동물 일부 구역' });
    // 목록 필터와 같은 정밀 코드로만 — 원천에는 홍보·수유실 같은 저정밀·비시설 코드도 있다
    if ((a.barrierFree ?? []).some((c) => BARRIER_FREE_CHIPS.some(([, code]) => code === c))) {
      badges.push({ code: 'barrierFree', text: en ? 'Accessible facilities' : '무장애 시설' });
    }
    if (a.attrParking === 'YES') badges.push({ code: 'parking', text: en ? 'Parking' : '주차 가능' });
  }

  const n = a.savedCount;
  return {
    regionLabel,
    badges: badges.slice(0, CARD_BADGE_MAX),
    distance: a.distanceKm != null ? distanceLabel(Math.round(a.distanceKm * 1000)) : null,
    saved:
      n != null && n >= SAVED_MIN
        ? { count: n, label: en ? `Saved ${n}` : `찜 ${n}`, srLabel: en ? `Saved by ${n} members of this site` : `이 사이트 회원 ${n}명이 찜` }
        : null,
  };
}

/*
 * 유형별 본문 — 행사 · 숙박 · 여행코스는 일반 「이용 안내」 대신 자기 절을 그린다(서버 렌더 `typeSection` 과
 * 같은 제목·라벨·순서). 원문 키는 허용 목록으로만 고른다 — 숙박의 예약 URL·예약 안내는 목록에 없어 나가지 않는다.
 */
export type PlaceKind = 'event' | 'stay' | 'course';

export function placeKind(contentTypeId: string | null | undefined): PlaceKind | null {
  if (contentTypeId == null) return null;
  if ((PLACE_EVENT_TYPES as string[]).includes(contentTypeId)) return 'event';
  if ((PLACE_STAY_TYPES as string[]).includes(contentTypeId)) return 'stay';
  if ((PLACE_COURSE_TYPES as string[]).includes(contentTypeId)) return 'course';
  return null;
}

export const KIND_SECTION_TITLE: Record<PlaceKind, Record<PlaceLang, string>> = {
  event: { ko: '행사 정보', en: 'Event info' },
  stay: { ko: '숙박 정보', en: 'Stay info' },
  course: { ko: '코스 구성', en: 'Course' },
};

export const EVENT_PERIOD_LABEL: Record<PlaceLang, string> = { ko: '기간', en: 'Dates' };

const KIND_INTRO: Record<PlaceKind, ReadonlyArray<{ key: string; ko: string; en: string }>> = {
  event: [
    { key: 'eventplace', ko: '행사 장소', en: 'Venue' },
    { key: 'playtime', ko: '공연 시간', en: 'Hours' },
    { key: 'usetimefestival', ko: '이용 요금', en: 'Admission' },
    { key: 'sponsor1', ko: '주최', en: 'Organizer' },
  ],
  stay: [
    { key: 'checkintime', ko: '입실', en: 'Check-in' },
    { key: 'checkouttime', ko: '퇴실', en: 'Check-out' },
    { key: 'roomcount', ko: '객실 수', en: 'Rooms' },
    { key: 'roomtype', ko: '객실 유형', en: 'Room types' },
    { key: 'parkinglodging', ko: '주차', en: 'Parking' },
    { key: 'subfacility', ko: '부대시설', en: 'Facilities' },
  ],
  course: [
    { key: 'distance', ko: '총 거리', en: 'Total distance' },
    { key: 'taketime', ko: '소요 시간', en: 'Time needed' },
  ],
};

/** 허용 목록 순서대로, 원문에 값이 있는 키만 (라벨, 평문) */
export function kindIntroRows(
  introRaw: string | null | undefined,
  kind: PlaceKind,
  lang: PlaceLang,
): Array<{ key: string; label: string; value: string }> {
  return KIND_INTRO[kind]
    .map((k) => ({ key: k.key, label: k[lang], value: placeIntroText(introRaw ?? null, k.key) }))
    .filter((r) => r.value.length > 0);
}
