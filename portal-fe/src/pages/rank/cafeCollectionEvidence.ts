import type { CafeCollectionOption, CafeFilters } from '../../api/rankingApi';
import { cafeMilkLabels, type CafeMilkOption } from './cafeMilkOptions';

export const statuses: Record<string, string> = { ok: '확인 완료', partial: '일부 확인', review: '검토 중', failed: '확인하지 못함', unknown: '미확인' };
export const optionNames = (option: CafeCollectionOption) => option.options.map(type => cafeMilkLabels[type as CafeMilkOption]).filter(Boolean).join(' · ');
export const collectionOptionScope = (option: CafeCollectionOption) => {
  if (option.availability === 'historical-campaign-statement') return `${option.sourcePublishedAt} 당시 공식 안내 · 현재 제공 여부 미확인`;
  if (option.availability === 'historical-named-product') return `${option.menuName} · ${option.sourcePublishedAt} 당시 안내 · 현재 제공 여부 미확인`;
  if (option.scope === 'product') return `${option.menuName} · ${option.sourcePublishedAt} 공식 안내 · 온도·크기별 변경 여부 미확인`;
  if (option.scope === 'store') return `${option.storeName ?? `매장 #${option.storeId}`} 안내 · 다른 매장 미확인`;
  if (option.coverage === 'crown-order-selected-drinks') return '크라운오더 일부 음료 안내';
  return '브랜드 공식 안내';
};

export const groupOptions = (options: CafeCollectionOption[]) => {
  const groups = new Map<string, CafeCollectionOption>();
  for (const option of options) {
    const key = [option.sourceUrl, option.scope, option.availability, option.storeId, option.checkedAt, option.sourcePublishedAt, option.availability.startsWith('historical') ? '' : option.menuName].join(':');
    const prior = groups.get(key);
    groups.set(key, prior ? { ...prior, options: [...new Set([...prior.options, ...option.options])], menuName: [...new Set([prior.menuName, option.menuName].filter(Boolean))].join(' / ') } : option);
  }
  return [...groups.values()].sort((a, b) => Number(a.availability.startsWith('historical')) - Number(b.availability.startsWith('historical')));
};

const compact = (value: string) => value.normalize('NFKC').toLocaleLowerCase('ko').replace(/\s+/g, '').replace(/녹차|그린티/g, '말차').replace(/라테/g, '라떼');
// Matches the service's green-tea name aliases for display; eligibility stays source-scoped.
export const namedMatches = (menuName: string, brandName: string, filters?: CafeFilters) => {
  const queries = [filters?.drinkName, filters?.q].filter((query): query is string => !!query?.trim());
  const name = compact(`${brandName} ${menuName}`);
  return queries.every(query => query.normalize('NFKC').trim().split(/\s+/).every(term => name.includes(compact(term))));
};


/** Stable insertion order keeps the best sorted recipe first, then evidence-only brands. */
export function groupCafeMilkCards<T extends { brandSlug: string }>(rows: T[], evidence: T[] = []) {
  const groups = new Map<string, T[]>();
  for (const row of [...rows, ...evidence]) {
    const prior = groups.get(row.brandSlug) ?? [];
    prior.push(row);
    groups.set(row.brandSlug, prior);
  }
  return groups;
}
