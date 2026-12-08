import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { fetchCafeBrands, fetchCafeCollection, type CafeCollectionOption, type CafeFilters } from '../../api/rankingApi';
import { statuses, optionNames, collectionOptionScope, groupOptions, namedMatches } from './cafeCollectionEvidence';

/** Shared by updates and both national/nearby filters, independently of recipe results. */
export default function CafeCollection({ filters, updates = false, nearby = false, onNavigate }: { filters?: CafeFilters; updates?: boolean; nearby?: boolean; onNavigate?: () => void }) {
  const collection = useQuery({ queryKey: ['cafe', 'collection'], queryFn: fetchCafeCollection, staleTime: 300000, retry: false });
  const brands = useQuery({ queryKey: ['cafe', 'brands'], queryFn: fetchCafeBrands, staleTime: 300000 });
  const names = new Map(brands.data?.map(brand => [brand.brandSlug, brand.brandName]));
  const rows = (collection.data ?? []).filter(brand => !filters?.brand?.length || filters.brand.includes(brand.brandSlug));
  const visible = rows.map(brand => ({ ...brand, options: groupOptions(brand.options.filter(option => !filters?.milkOption || option.options.includes(filters.milkOption))) })).filter(brand => updates || brand.options.length > 0);
  const named = visible.map(brand => ({ ...brand, options: brand.options.filter(option => option.availability === 'named-product-statement' && !!option.menuName && namedMatches(option.menuName, names.get(brand.brandSlug) ?? brand.brandSlug, filters)) })).filter(brand => brand.options.length > 0);
  const guidance = visible.map(brand => ({ ...brand, options: brand.options.filter(option => option.availability !== 'named-product-statement' && !option.availability.startsWith('historical')) })).filter(brand => brand.options.length > 0);
  const historical = visible.map(brand => ({ ...brand, options: brand.options.filter(option => option.availability.startsWith('historical')) })).filter(brand => brand.options.length > 0);
  const renderOption = (brandSlug: string, option: CafeCollectionOption, namedResult = false) => <CafeCollectionEvidence key={`${option.sourceUrl}:${option.availability}:${option.scope}:${option.storeId ?? option.menuName ?? ''}:${option.checkedAt}`} brandSlug={brandSlug} option={option} namedResult={namedResult} onNavigate={onNavigate} />;
  const renderGuidance = (items: typeof visible) => items.map(brand => <article key={brand.brandSlug}>
    <strong>{names.get(brand.brandSlug) ?? brand.brandSlug}</strong>
    {<CafeCollectionOptions brandSlug={brand.brandSlug} options={brand.options} onNavigate={onNavigate} />}
  </article>);
  return <div className="cafe-collection">
    {collection.isPending && <p className="cafe-note">공식 안내를 불러오는 중입니다.</p>}
    {collection.isError && <p className="cafe-note">최근 공식 안내를 불러오지 못했습니다.</p>}
    {updates ? <section aria-label="브랜드별 최근 확인">
      <h3>브랜드별 최근 확인</h3>
      {visible.map(brand => <article key={brand.brandSlug}>
        <strong>{names.get(brand.brandSlug) ?? brand.brandSlug}</strong>
        <p className="cafe-note">최근 확인 {brand.finishedAt.slice(0, 10)} · 메뉴 {statuses[brand.menuStatus] ?? '미확인'} · 우유 옵션 {statuses[brand.milkStatus] ?? '미확인'}{brand.changedRows > 0 ? ` · 메뉴 ${brand.changedRows}건 반영` : ''}{brand.publishedMilk > 0 ? ` · 메뉴별 우유 옵션 ${brand.publishedMilk}건 확인` : ''}</p>
        {<CafeCollectionOptions brandSlug={brand.brandSlug} options={brand.options} onNavigate={onNavigate} />}
      </article>)}
    </section> : <>
      {nearby && <p className="cafe-note">브랜드 공식 안내입니다. 현재 위치 주변 매장의 제공 여부와 재고는 확인되지 않았습니다.</p>}
      {named.length > 0 && <section aria-label="메뉴 이름으로 확인된 우유 변경">
        <h3>메뉴 이름으로 확인된 우유 변경</h3>
        {named.map(brand => <article key={brand.brandSlug}>
          <strong>{names.get(brand.brandSlug) ?? brand.brandSlug}</strong>
          {brand.options.map(option => renderOption(brand.brandSlug, option, true))}
        </article>)}
      </section>}
      {guidance.length > 0 && <section aria-label="브랜드·매장 우유 옵션 안내">
        <h3>브랜드·매장 우유 옵션 안내</h3>
        <p className="cafe-note">메뉴별 변경 가능 여부와 영양정보는 별도 확인이 필요합니다. 매장 재고는 확인되지 않았습니다.</p>
        {renderGuidance(guidance)}
      </section>}
      {historical.length > 0 && <section aria-label="지난 공식 안내">
        <h3>지난 공식 안내</h3>
        {renderGuidance(historical)}
      </section>}
    </>}
    {collection.isSuccess && (updates ? visible.length === 0 : named.length + guidance.length + historical.length === 0) && <p className="cafe-note">현재 조건에 맞는 브랜드·매장 우유 옵션 안내가 없습니다.</p>}
  </div>;
}

export function CafeCollectionEvidence({ brandSlug, option, namedResult = false, hideMenuName = false, onNavigate }: { brandSlug: string; option: CafeCollectionOption; namedResult?: boolean; hideMenuName?: boolean; onNavigate?: () => void }) {
  return <div key={`${option.sourceUrl}:${option.availability}:${option.scope}:${option.storeId ?? option.menuName ?? ""}:${option.checkedAt}`}>
    {option.coverage === 'brand-newsroom-linked-report' && <p className="cafe-note">이디야 뉴스룸에 소개된 보도</p>}
    {namedResult && !hideMenuName && <p><strong>{option.menuName}</strong></p>}
    <p>{optionNames(option)} <small>· {namedResult ? `${option.sourcePublishedAt} 공식 안내 · 온도·크기별 변경 여부 미확인` : collectionOptionScope(option)}</small></p>
    {option.availability === 'named-product-statement' && option.menuName && <Link onClick={onNavigate} to={`/cafe?${new URLSearchParams({ q: option.menuName, brand: brandSlug }).toString()}`}>{option.menuName} 기본 영양정보 비교 ›</Link>}
    <p className="cafe-note">확인일 {option.checkedAt} · <a href={option.sourceUrl} target="_blank" rel="noopener noreferrer">공식 안내 ↗</a></p>
  </div>;
}

/** Store metadata stays available without rendering one guidance card per store. */
export function CafeCollectionOptions({ brandSlug, options, onNavigate }: { brandSlug: string; options: CafeCollectionOption[]; onNavigate?: () => void }) {
  const [expanded, setExpanded] = useState(false);
  const stores = options.filter(option => option.scope === 'store');
  return <>
    {options.filter(option => option.scope !== 'store').map((option, index) => <CafeCollectionEvidence key={index} brandSlug={brandSlug} option={option} namedResult={option.availability === 'named-product-statement'} onNavigate={onNavigate} />)}
    {stores.length === 1 && <CafeCollectionEvidence brandSlug={brandSlug} option={stores[0]} onNavigate={onNavigate} />}
    {stores.length > 1 && <details onToggle={event => setExpanded(event.currentTarget.open)}>
      <summary>우유 옵션이 안내된 매장 {stores.length}곳 보기</summary>
      <p className="cafe-note">공식 매장 목록에서 일부 매장을 확인했습니다. 전체 매장 수가 아니며, 메뉴별 변경 가능 여부와 재고는 확인되지 않았습니다.</p>
      {expanded && <ul>{stores.map(option => <li key={option.storeId}>
        <strong>{option.storeName ?? `매장 #${option.storeId}`}</strong> · {optionNames(option)}
        <p className="cafe-note">확인일 {option.checkedAt} · <a href={option.sourceUrl} target="_blank" rel="noopener noreferrer">공식 안내 ↗</a>{option.storeUrl && <> · <a href={option.storeUrl} target="_blank" rel="noopener noreferrer">매장 정보 ↗</a></>}</p>
      </li>)}</ul>}
    </details>}
  </>;
}
