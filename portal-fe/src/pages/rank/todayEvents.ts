import { searchAttractions, type AttractionQuery, type AttractionSearchResult, type EventCategoryCode } from '../../api/placeApi';

// Original TourAPI categories, confirmed against /api/places/attractions/category-codes?lang=ko.
export const EVENT_KINDS = ['전체', '축제', '공연', '전시회', '박람회', '스포츠경기', '기타행사'] as const;
export type EventKind = typeof EVENT_KINDS[number];
const EVENT_CATEGORY_CODES: Record<Exclude<EventKind, '전체'>, EventCategoryCode> = {
  축제: 'EV01', 공연: 'EV02', 전시회: 'EV030100', 박람회: 'EV030200', 스포츠경기: 'EV030300', 기타행사: 'EV030400',
};

export const EVENT_PERIODS = [
  { value: 'today', label: '오늘', status: 'ONGOING' },
  { value: 'weekend', label: '이번 주말', status: 'WEEKEND' },
  { value: 'month', label: '이번 달', status: 'THIS_MONTH' },
] as const;
export type EventPeriod = typeof EVENT_PERIODS[number]['value'];

export function todayEventsQuery(sidoCode: string, kind: EventKind, period: EventPeriod = 'today', keyword = ''): AttractionQuery {
  return {
    lang: 'ko', category: 'festival', eventStatus: EVENT_PERIODS.find(item => item.value === period)!.status,
    ...(keyword.trim() ? { keyword: keyword.trim(), keepConditionWords: true } : {}),
    sidoCode: sidoCode || undefined,
    eventCategory: kind === '전체' ? undefined : EVENT_CATEGORY_CODES[kind],
  };
}

export type EventHighlights = {
  basis: 'clicked' | 'saved';
  unavailable: boolean;
  result: AttractionSearchResult;
} | { basis: 'schedule'; unavailable: boolean };

/** Signal sorts exclude rows below privacy thresholds. Never treat missing signals as zero.
 * Keep the complete, paginated schedule separate from this small evidence-based selection. */
export async function fetchEventHighlights(query: AttractionQuery): Promise<EventHighlights> {
  let unavailable = false;
  for (const sort of ['clicked', 'saved'] as const) {
    try {
      const result = await searchAttractions({ ...query, sort, page: 0, size: 6 });
      if (result.attractions.length) return { basis: sort, unavailable, result };
    } catch {
      unavailable = true;
    }
  }
  // The complete schedule already has its own query and pagination. Do not fetch or render it twice.
  return { basis: 'schedule', unavailable };
}
