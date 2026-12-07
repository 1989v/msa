import { Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { fetchCafeBrands, fetchCafeCollection, type CafeCollectionOption, type CafeFilters } from '../../api/rankingApi';
import { cafeMilkLabels, type CafeMilkOption } from './cafeMilkOptions';

const statuses: Record<string, string> = { ok: '확인 완료', partial: '일부 확인', review: '검토 중', failed: '확인하지 못함', unknown: '미확인' };
const optionNames = (option: CafeCollectionOption) => option.options.map(type => cafeMilkLabels[type as CafeMilkOption]).filter(Boolean).join(' · ');
const collectionOptionScope = (option: CafeCollectionOption) => {
  if (option.availability === 'historical-campaign-statement') return `${option.sourcePublishedAt} 당시 공식 안내 · 현재 제공 여부 미확인`;
  if (option.availability === 'historical-named-product') return `${option.menuName} · ${option.sourcePublishedAt} 당시 안내 · 현재 제공 여부 미확인`;
  if (option.scope === 'product') return `${option.menuName} · ${option.sourcePublishedAt} 공식 안내 · 온도·크기별 변경 여부 미확인`;
  if (option.scope === 'store') return `${option.storeName ?? `매장 #${option.storeId}`} 안내 · 다른 매장 미확인`;
  if (option.coverage === 'crown-order-selected-drinks') return '크라운오더 일부 음료 안내';
  return '브랜드 공식 안내';
};

const groupOptions = (options: CafeCollectionOption[]) => {
  const groups = new Map<string, CafeCollectionOption>();
  for (const option of options) {
    const key = [option.sourceUrl, option.scope, option.availability, option.storeId, option.checkedAt, option.sourcePublishedAt, option.availability.startsWith('historical') ? '' : option.menuName].join(':');
    const prior = groups.get(key);
    groups.set(key, prior ? { ...prior, options: [...new Set([...prior.options, ...option.options])], menuName: [...new Set([prior.menuName, option.menuName].filter(Boolean))].join(' / ') } : option);
  }
  return [...groups.values()].sort((a, b) => Number(a.availability.startsWith('historical')) - Number(b.availability.startsWith('historical')));
};

/** Shared by updates and both national/nearby filters, independently of recipe results. */
export default function CafeCollection({ filters, updates = false, onNavigate }: { filters?: CafeFilters; updates?: boolean; onNavigate?: () => void }) {
  const collection = useQuery({ queryKey: ['cafe', 'collection'], queryFn: fetchCafeCollection, staleTime: 300000, retry: false });
  const brands = useQuery({ queryKey: ['cafe', 'brands'], queryFn: fetchCafeBrands, staleTime: 300000 });
  const names = new Map(brands.data?.map(brand => [brand.brandSlug, brand.brandName]));
  const rows = (collection.data ?? []).filter(brand => !filters?.brand?.length || filters.brand.includes(brand.brandSlug));
  const visible = rows.map(brand => ({ ...brand, options: groupOptions(brand.options.filter(option => !filters?.milkOption || option.options.includes(filters.milkOption))) })).filter(brand => updates || brand.options.length > 0);
  return <section className="cafe-collection" aria-label={updates ? '브랜드별 최근 확인' : '브랜드·매장 우유 옵션 안내'}>
    <h3>{updates ? '브랜드별 최근 확인' : '브랜드·매장 우유 옵션 안내'}</h3>
    {!updates && <p className="cafe-note">메뉴별 변경 가능 여부와 영양정보는 별도 확인이 필요합니다. 매장 재고는 확인되지 않았습니다.</p>}
    {collection.isPending && <p className="cafe-note">공식 안내를 불러오는 중입니다.</p>}
    {collection.isError && <p className="cafe-note">최근 공식 안내를 불러오지 못했습니다.</p>}
    {collection.isSuccess && visible.length === 0 && <p className="cafe-note">현재 조건에 맞는 브랜드·매장 우유 옵션 안내가 없습니다.</p>}
    {visible.map(brand => <article key={brand.brandSlug}>
      <strong>{names.get(brand.brandSlug) ?? brand.brandSlug}</strong>
      {updates && <p className="cafe-note">최근 확인 {brand.finishedAt.slice(0, 10)} · 메뉴 {statuses[brand.menuStatus] ?? '미확인'} · 우유 옵션 {statuses[brand.milkStatus] ?? '미확인'}{brand.changedRows > 0 ? ` · 메뉴 ${brand.changedRows}건 반영` : ''}{brand.publishedMilk > 0 ? ` · 메뉴별 우유 옵션 ${brand.publishedMilk}건 확인` : ''}</p>}
      {brand.options.map(option => <div key={`${option.sourceUrl}:${option.availability}:${option.scope}:${option.storeId ?? option.menuName ?? ""}:${option.checkedAt}`}>
        <p>{optionNames(option)} <small>· {collectionOptionScope(option)}</small></p>
        {option.availability === 'named-product-statement' && option.menuName && <Link onClick={onNavigate} to={`/cafe?${new URLSearchParams({ q: option.menuName, brand: brand.brandSlug }).toString()}`}>{option.menuName} 기본 영양정보 비교 ›</Link>}
        <p className="cafe-note">확인일 {option.checkedAt} · <a href={option.sourceUrl} target="_blank" rel="noopener noreferrer">공식 안내 ↗</a></p>
      </div>)}
    </article>)}
  </section>;
}
