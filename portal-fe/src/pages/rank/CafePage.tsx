import { useEffect, useMemo, useRef, useState } from 'react';
import { Link, Navigate, useLocation, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { fetchCafeComparison, fetchCafeDrinkNames, fetchCafeBrands, fetchCafeDrink, fetchCafeNearbyCapability } from '../../api/rankingApi';
import type { CafeDrink, CafeFilters } from '../../api/rankingApi';
import ThemeToggle from '../../components/ThemeToggle';
import AppInstallMenu from '../../components/shell/AppInstallMenu';
import Footer from '../../components/Footer';
import { useHeritageSurface } from '../../hooks/useHeritageSurface';
import { useSeo } from '../../seo/useSeo';
import { CAFE_INDEX_MIN_BRANDS, cafeMeta } from '../../seo/copy.mjs';
import { cafeMetric, metricNames, volumeLabel, volumeExplanation, type CafeMetric } from './cafeView';
import { readCafeFilters, writeCafeFilters } from './cafeUrl';
import CafeNearby from './CafeNearby';
import CafeSaved from './CafeSaved';
import CafeQuickCompare from './CafeQuickCompare';
import CafeNearbyToggle from './CafeNearbyToggle';
import CompactRows from './CafeCompactRows';
import CafeSortControls from './CafeSortControls';
import { compareCafeRows, cafePriorities, cafeResultPositions as positions } from './cafeComparison';
export { cafeMinimumRows } from './cafeComparison';
import { CafeSources } from './CafeSources';
import { Heart, MapPin } from 'lucide-react';
import { useCafeFavorites } from './cafeFavorites';
import { CafeBrandBadge, CafeCup, CafeIcon } from './CafeArt';
import CafePopover from './CafePopover';
import CafeFilter from './CafeFilter';
import { useCafeViewport } from './useCafeViewport';
import './CafePage.css';

const metrics: CafeMetric[] = ['sugar', 'caffeine', 'kcal'];
const trademarkNote = '카페 상호와 로고는 각 권리자의 상표이며, 이 서비스는 해당 브랜드와 제휴 관계가 없습니다.';
const variantLabel = (drink: CafeDrink) => [drink.temperature, volumeLabel(drink), drink.caffeineStatus === 'DECAF' ? '디카페인' : undefined].filter(Boolean).join(' · ');
function Metric({ drink, metric, basis = 'serving' }: { drink: CafeDrink; metric: CafeMetric; basis?: 'serving' | '100ml' }) {
  const value = cafeMetric(drink, metric, basis);
  return <span className="cafe-metric" aria-label={`${metricNames[metric]} ${value.amount}${value.unit ?? ''}${basis === '100ml' ? ' / 100ml' : ''} ${value.status ?? ''}`}><b>{value.amount}</b>{value.unit && <small>{value.unit}</small>}{value.status && <small className="cafe-caffeine-state">{value.status}</small>}</span>;
}
function MetricCells({ drink, basis = 'serving', muted = false }: { drink: CafeDrink; basis?: 'serving' | '100ml'; muted?: boolean }) {
  return <div className={`cafe-metric-cells ${muted ? 'cafe-metric-cells--muted' : ''}`}>{metrics.map(metric => <section className={`cafe-metric-cell cafe-metric-cell--${metric}`} key={metric}><h2>{metricNames[metric]}</h2><Metric drink={drink} metric={metric} basis={basis} /></section>)}</div>;
}
function Basis({ value, onChange }: { value: 'serving' | '100ml'; onChange: (value: 'serving' | '100ml') => void }) {
  return <div className="cafe-basis" role="group" aria-label="영양정보 기준">{(['serving', '100ml'] as const).map(basis => <button key={basis} aria-pressed={value === basis} onClick={() => onChange(basis)}>{basis === 'serving' ? '1회 제공량 기준' : '100ml당 기준'}</button>)}</div>;
}
function BrandChips({ counts, selected, onChange, state }: { counts: import('../../api/rankingApi').CafeBrandFacet[]; selected: string[]; onChange: (brands: string[]) => void; state?: string }) {
  return <nav className="cafe-brand-tabs" aria-label="카페별 검색 결과"><button aria-pressed={!selected.length} onClick={() => onChange([])}>전체 {state ?? counts.length}</button>{counts.map(brand => <button key={brand.brandSlug} aria-pressed={selected.includes(brand.brandSlug)} onClick={() => onChange(selected.includes(brand.brandSlug) ? selected.filter(slug => slug !== brand.brandSlug) : [...selected, brand.brandSlug])}>{brand.brandName}</button>)}</nav>;
}

export default function CafePage({ nearbyEnabled, onNearbyOpen }: { nearbyEnabled?: boolean; onNearbyOpen?: () => void } = {}) {
  useHeritageSurface();
  const favorites = useCafeFavorites();
  const location = useLocation();
  const navigate = useNavigate();
  const { drinkKey, drinkName } = useParams();
  const [params, setParams] = useSearchParams();
  const filters = useMemo(() => readCafeFilters(params), [params]);
  const pathname = location.pathname.replace(/\/+$/, '');
  const root = useRef<HTMLElement>(null);
  useCafeViewport(root, pathname);
  const filterPage = pathname === '/cafe/filter';
  const conditionResults = pathname === '/cafe/results';
  const searchPage = pathname === '/cafe/search';
  const canonical = !drinkKey && !drinkName && !filterPage;
  const [nearbyOpen, setNearbyOpen] = useState(false);
  const [selected, setSelected] = useState<Record<string, string>>({});
  const [detailBasis, setDetailBasis] = useState<'serving' | '100ml'>(filters.basis ?? 'serving');
  const [detailTab, setDetailTab] = useState('nutrition');
  const [shareMessage, setShareMessage] = useState('');
  const identity = location.pathname + location.search;
  useEffect(() => { setShareMessage(''); }, [identity]);
  useEffect(() => { setSelected({}); }, [drinkName]);
  useEffect(() => { setDetailBasis(readCafeFilters(new URLSearchParams(location.search)).basis ?? 'serving'); setDetailTab('nutrition'); }, [drinkKey, location.search]);
  // 음료명 비교는 여러 카페가 함께 파는 메뉴만 색인한다(프리렌더·nginx 와 같은 기준). 모르는 동안은 막지 않는다 — 막힌 쪽은 nginx 가 이미 noindex 를 보냈다.
  const drinkNameInfo = useQuery({ queryKey: ['cafe', 'names', drinkName], queryFn: () => fetchCafeDrinkNames(drinkName!), enabled: !!drinkName, staleTime: 300000 });
  const drinkBrandCount = drinkNameInfo.data ? drinkNameInfo.data.find(name => name.drinkName === drinkName)?.brandCount ?? 0 : CAFE_INDEX_MIN_BRANDS;
  useSeo(cafeMeta({ detail: !!drinkKey, drinkKey, drinkName, brandCount: drinkBrandCount, filtered: !!location.search || filterPage || searchPage || conditionResults }));
  const capability = useQuery({ queryKey: ['cafe', 'capability'], queryFn: fetchCafeNearbyCapability, retry: false, staleTime: 60000 });
  const canNearby = nearbyEnabled ?? capability.data?.nearbyEnabled ?? false;
  const brands = useQuery({ queryKey: ['cafe', 'brands'], queryFn: fetchCafeBrands, staleTime: 300000 });
  const detail = useQuery({ queryKey: ['cafe', 'drink', drinkKey], queryFn: () => fetchCafeDrink(drinkKey!), enabled: !!drinkKey, retry: false });
  const comparison = useQuery({ queryKey: ['cafe', 'comparison', drinkName, filters], queryFn: () => fetchCafeComparison(drinkName!, filters), enabled: !!drinkName, retry: false });
  const comparisonFacets = useQuery({ queryKey: ['cafe', 'comparison-facets', drinkName, { ...filters, brand: [] }], queryFn: () => fetchCafeComparison(drinkName!, { ...filters, brand: [] }), enabled: !!drinkName && !!filters.brand?.length, retry: false });
  const comparisonAvailability = useQuery({ queryKey: ['cafe', 'comparison-availability', drinkName, { ...filters, brand: [], caffeine: undefined }], queryFn: () => fetchCafeComparison(drinkName!, { ...filters, brand: [], caffeine: undefined }), enabled: !!drinkName && filters.caffeine === 'decaf', retry: false });
  const excludedComparisonBrands = filters.caffeine === 'decaf' ? comparisonAvailability.data?.filter(brand => !brand.variants.some(variant => variant.caffeineStatus === 'DECAF')).length ?? 0 : 0;
  // Compare returns all same-name variants; detail choices never depend on one paginated search.
  const detailVariants = useQuery({ queryKey: ['cafe', 'variants', detail.data?.drinkName], queryFn: () => fetchCafeComparison(detail.data!.drinkName!, {}), enabled: !!drinkKey && !!detail.data?.drinkName, retry: false });
  const basis = filters.basis ?? 'serving';
  const rows = (comparison.data ?? []).map(brand => brand.variants.find(variant => variant.drinkKey === selected[brand.brandSlug]) ?? brand.representative).sort((a,b) => compareCafeRows(a,b,basis,cafePriorities(filters)));
  const update = (patch: Partial<CafeFilters>) => setParams(writeCafeFilters({ ...filters, ...patch, page: 0 }));
  const openSearch = () => navigate('/cafe');
  const comparisonContext = location.state as { comparisonDrinkKey?:string; comparisonBasis?:string; comparisonScope?:string; extrema?:string[] } | null;
  const returnTo = (location.state as { returnTo?: string } | null)?.returnTo;
  useEffect(() => {
    if (!drinkName || !comparison.isSuccess) return;
    const saved = positions.get(identity); if (!saved) return;
    const frame = requestAnimationFrame(() => { document.getElementById(saved.focus)?.focus({ preventScroll: true }); window.scrollTo(0, saved.scroll); });
    return () => cancelAnimationFrame(frame);
  }, [identity, drinkName, comparison.isSuccess]);
  async function share() {
    const data = { title: drinkName ? `${drinkName} 카페별 비교` : detail.data?.menuName ?? '카페 음료 비교', url: window.location.href };
    try { if (navigator.share) { await navigator.share(data); setShareMessage('공유했습니다.'); } else if (navigator.clipboard?.writeText) { await navigator.clipboard.writeText(data.url); setShareMessage('링크를 복사했습니다.'); } else setShareMessage('이 브라우저에서는 주소창의 링크를 복사해 주세요.'); }
    catch (error) { if (!(error instanceof DOMException && error.name === 'AbortError')) setShareMessage('공유하지 못했습니다. 주소창의 링크를 복사해 주세요.'); }
  }
  const detailOptions = detailVariants.data?.find(brand => brand.brandSlug === detail.data?.brandSlug)?.variants ?? (detail.data ? [detail.data] : []);
  const temperatureOptions = detailOptions.filter(variant => variant.sizeLabel === detail.data?.sizeLabel && variant.caffeineStatus === detail.data?.caffeineStatus && variant.menuName.replace(/아이스|따뜻한|핫|\b(?:ICE|ICED|HOT)\b/gi,'').replace(/[\s()]/g,'') === detail.data?.menuName.replace(/아이스|따뜻한|핫|\b(?:ICE|ICED|HOT)\b/gi,'').replace(/[\s()]/g,'')).filter((variant,index,all) => all.findIndex(item => item.temperature === variant.temperature) === index);
  const nearby = <CafeNearbyToggle checked={nearbyOpen} onChange={checked => { setNearbyOpen(checked); if (checked) onNearbyOpen?.(); }} />;
  const nearbySelection = useMemo(() => {
    if (drinkKey && detail.data) return { [detail.data.brandSlug]: drinkKey };
    if (drinkName) return Object.fromEntries((comparison.data ?? []).map(brand => [brand.brandSlug, selected[brand.brandSlug] ?? brand.representative.drinkKey]));
    return {};
  }, [drinkKey, detail.data, drinkName, comparison.data, selected]);
  const nearbySource = drinkKey ? detail : comparison;
  const nearbyResults = canNearby ? <>{nearbySource.isPending && <p role="status">비교 자료를 불러오는 중…</p>}{nearbySource.isError && <p role="alert">비교 자료를 불러오지 못했습니다. <button onClick={() => void nearbySource.refetch()}>다시 시도</button></p>}<CafeNearby embedded selectionError={nearbySource.isError} onSelectionChange={(brandSlug, key) => { setSelected(previous => ({ ...previous, [brandSlug]: key })); }} filters={drinkKey ? { ...filters, basis: detailBasis, brand: detail.data ? [detail.data.brandSlug] : filters.brand } : filters} drinkName={drinkName ?? (drinkKey ? detail.data?.drinkName ?? detail.data?.menuName : undefined)} initialSelection={nearbySelection} quickRanking={filters.sort ?? 'sugar'} selectionReady={nearbySource.isSuccess} close={() => setNearbyOpen(false)} /></> : <p role="status">주변 매장 정보를 준비하고 있습니다. <button onClick={() => setNearbyOpen(false)}>전체 음료 비교</button></p>;
  const toolbar = (title: string, back = '/cafe', sharing = false) => <header className="cafe-toolbar"><Link to={back} className="cafe-icon-button" aria-label="뒤로"><CafeIcon kind="back" /></Link><h1>{title}</h1>{sharing && <button className="cafe-icon-button" aria-label="공유" onClick={() => void share()}><CafeIcon kind="share" /></button>}</header>;
  if (searchPage || conditionResults) return <Navigate replace to={`/cafe${location.search}`} />;
  return <main ref={root} className={`cafe-page ${canonical ? 'cafe-landing' : ''} ${drinkName ? 'cafe-drink-page' : ''} ${conditionResults ? 'cafe-condition-results' : ''} ${searchPage ? 'cafe-search-page' : ''}`}>
    {filterPage ? <CafeFilter filters={filters} /> : canonical ? <>
      <header className={`cafe-home-header ${params.size && !['saved','home'].includes(params.get('view') ?? '') ? 'cafe-home-header--compact' : ''}`}><span className="cafe-title-icon"><CafeIcon kind="cup" /></span><div><h1>카페 음료 비교</h1></div><AppInstallMenu /><ThemeToggle /></header>
      {params.get('view')==='saved'?<CafeSaved />:<CafeQuickCompare nearbyEnabled={canNearby} onNearbyOpen={onNearbyOpen} />}
      <details className="cafe-source-card"><summary>공식 영양정보 · 출처 안내</summary><p>공식 기본 레시피 기준 · 미공개는 0이 아닙니다. 디카페인은 0mg와 다릅니다.</p><p className="cafe-note">{trademarkNote}</p>{brands.data?.map(brand => <p key={brand.brandSlug}>{brand.brandName} · <time>{brand.checkedAt}</time> · {brand.sourceUrls[0] && <><a href={`${new URL(brand.sourceUrls[0]).origin}/`} target="_blank" rel="noopener noreferrer">공식 사이트 ↗</a> · </>}메뉴 {new Set(brand.sourceUrls).size}개 페이지에서 확인</p>)}{brands.isError && <button onClick={() => void brands.refetch()}>출처 다시 시도</button>}</details>
    </> : drinkName ? <>
      {toolbar(`${drinkName} 비교`, '/cafe', true)}
      <form role="search" className="cafe-search cafe-named-search" onSubmit={event => { event.preventDefault(); const query = new FormData(event.currentTarget).get('q')?.toString().trim();navigate(`/cafe?${writeCafeFilters({...filters,q:query,drinkName:undefined,page:0})}`); }}><CafeIcon kind="search" /><label className="cafe-sr-only" htmlFor="cafe-named-query">메뉴 검색</label><input id="cafe-named-query" key={drinkName} name="q" type="search" defaultValue={drinkName} /><button type="submit">검색</button></form>
      <BrandChips counts={(filters.brand?.length ? comparisonFacets.data : comparison.data)?.map(brand => ({ brandSlug: brand.brandSlug, brandName: brand.brandName, count: 1 })) ?? []} selected={filters.brand ?? []} onChange={brand => update({ brand })} state={comparison.isPending ? '…' : comparison.isError ? '조회 실패' : undefined} />
      <div className="cafe-controls"><div className="cafe-radius" role="group" aria-label="비교 온도">{['ICE', 'HOT'].map(temperature => <button key={temperature} aria-pressed={(filters.temperature ?? 'ICE') === temperature} onClick={() => { setSelected({}); update({ temperature }); }}>{temperature}</button>)}</div><button className="cafe-decaf-toggle" aria-pressed={filters.caffeine === 'decaf'} onClick={() => { setSelected({}); update({ caffeine: filters.caffeine === 'decaf' ? undefined : 'decaf', caffeineStatus: [], category: undefined }); }}>디카페인</button></div>
      <Basis value={basis} onChange={value => update({ basis: value })} />
      <div className="cafe-controls"><CafeSortControls filters={filters} nearby={false} onChange={update} /></div>
      {comparison.data && <div className="cafe-comparison-size"><span>사이즈 기준:</span><CafePopover label={Object.keys(selected).length ? '선택한 사이즈' : '기본 사이즈'}>{close => <><button onClick={() => { setSelected({}); close(); }}>기본 사이즈로 초기화</button>{comparison.data?.map(brand => <section key={brand.brandSlug} aria-label={`${brand.brandName} 사이즈`}><h3>{brand.brandName}</h3>{brand.variants.map(variant => <button key={variant.drinkKey} aria-pressed={(selected[brand.brandSlug] ?? brand.representative.drinkKey) === variant.drinkKey} onClick={() => { setSelected(previous => ({ ...previous, [brand.brandSlug]: variant.drinkKey })); close(); }}>{variantLabel(variant)}</button>)}</section>)}</>}</CafePopover></div>}
      {nearby}
      {nearbyOpen ? nearbyResults : <>
      {excludedComparisonBrands > 0 && <p className="cafe-note">디카페인 없는 카페 {excludedComparisonBrands}곳 제외</p>}
      {comparison.isPending ? <p role="status">음료 비교 자료 불러오는 중…</p> : comparison.isError ? <p role="alert">음료를 불러오지 못했습니다. <button onClick={() => void comparison.refetch()}>다시 시도</button></p> : !rows.length ? <p>조건에 맞는 음료가 없습니다.</p> : <>
        <CompactRows rows={rows} basis={basis} identity={identity} />

        <p className="cafe-note">선택한 {basis === 'serving' ? '1회 제공량' : '100ml'} 기준 비교입니다. 브랜드별 제공량과 레시피가 다릅니다. 수치가 같은 브랜드를 모두 안내하며 미공개 값은 비교하지 않습니다.</p>
      </>}
      </>}
      <button className="cafe-search-link" aria-label="음료 이름 검색" onClick={openSearch}><CafeIcon kind="search" />다른 음료 검색</button>
    </> : drinkKey ? <section className="cafe-detail" aria-label="음료 상세">
      <header className="cafe-toolbar"><button className="cafe-icon-button" aria-label={returnTo ? '비교로 돌아가기' : '음료 탐색'} onClick={() => returnTo ? navigate(-1) : navigate('/cafe')}><CafeIcon kind="back" /></button><h2>메뉴 상세</h2><button className="cafe-icon-button" aria-label="공유" onClick={() => void share()}><CafeIcon kind="share" /></button></header>
      {detail.isPending ? <p role="status">음료 정보를 불러오는 중…</p> : detail.isError ? <div role="alert"><h1>{(detail.error as { response?: { status?: number } }).response?.status === 404 ? '이 음료를 찾을 수 없습니다' : '음료 정보를 불러오지 못했습니다'}</h1><button onClick={() => void detail.refetch()}>다시 시도</button></div> : detail.data && <>
        <section className="cafe-detail-hero"><div className="cafe-hero-art"><CafeCup name={detail.data.menuName} group={detail.data.drinkGroup} eager /></div><div className="cafe-detail-identity"><CafeBrandBadge slug={detail.data.brandSlug} name={detail.data.brandName} /><div><p>{detail.data.brandName}</p><h1>{detail.data.menuName}</h1></div><button className="cafe-detail-favorite" aria-label="이 음료 찜" aria-pressed={favorites.saved.includes(detail.data.drinkKey)} onClick={() => favorites.toggle(detail.data!.drinkKey)}><Heart size={24} fill={favorites.saved.includes(detail.data.drinkKey) ? 'currentColor' : 'none'} /></button><CafePopover label="다른 사이즈 · 디카페인">{close => <>{(detailVariants.data?.find(brand => brand.brandSlug === detail.data!.brandSlug)?.variants ?? [detail.data]).map(variant => <button key={variant.drinkKey} aria-pressed={variant.drinkKey === drinkKey} onClick={() => { navigate(`/cafe/drinks/${variant.drinkKey}?basis=${detailBasis}`, { replace: true, state: location.state }); close(); }}>{variantLabel(variant)}</button>)}{detailVariants.isError && <button onClick={() => void detailVariants.refetch()}>다른 사이즈 다시 불러오기</button>}</>}</CafePopover></div></section>
        {comparisonContext?.comparisonDrinkKey === drinkKey && comparisonContext.comparisonBasis === detailBasis && !!comparisonContext.extrema?.length && <div className="cafe-detail-extrema" aria-label="돌아갈 비교 결과 기준">{comparisonContext.extrema.map(label => <span key={label}>{label}</span>)}<small>{comparisonContext.comparisonScope} · 돌아갈 비교 결과 기준</small></div>}
        <div className="cafe-detail-options" aria-busy={detailVariants.isFetching} role="group" aria-label="온도·사이즈 선택">{temperatureOptions.map(variant => <button key={variant.drinkKey} aria-pressed={variant.drinkKey === drinkKey} onClick={() => navigate(`/cafe/drinks/${variant.drinkKey}?basis=${detailBasis}`, { replace: true, state: location.state })}>{variant.temperature ?? '온도 미표시'} <small>({volumeLabel(variant)})</small></button>)}</div>
        <MetricCells drink={detail.data} basis={detailBasis} /><p className="cafe-metric-basis-label">{detailBasis === 'serving' ? '1회 제공량 기준' : '100ml당 기준 · 한 잔 섭취량과 다릅니다'}</p>
        <button className="cafe-detail-shop-cta" onClick={() => { setNearbyOpen(true); requestAnimationFrame(() => document.getElementById('cafe-detail-nearby')?.scrollIntoView?.({block:'start'})); }} aria-expanded={nearbyOpen}><MapPin size={23} />주변 매장에서 보기</button>
        <div role="tablist" aria-label="음료 상세 정보" className="cafe-detail-tabs">{[{ value: 'nutrition', label: '영양정보' }, { value: 'sizes', label: '사이즈별 정보' }, ...(detail.data.notes?.trim() ? [{ value: 'description', label: '제품 설명' }] : [])].map(tab => <button key={tab.value} role="tab" id={`cafe-tab-${tab.value}`} aria-controls="cafe-detail-panel" aria-selected={detailTab === tab.value} tabIndex={detailTab === tab.value ? 0 : -1} onKeyDown={event => {
          if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
          event.preventDefault();
          const tabs = Array.from(event.currentTarget.parentElement!.querySelectorAll<HTMLButtonElement>('[role="tab"]'));
          const index = tabs.indexOf(event.currentTarget);
          const next = event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length - 1 : (index + (event.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length;
          tabs[next].focus(); tabs[next].click();
        }} onClick={() => setDetailTab(tab.value)}>{tab.label}</button>)}</div>
        <section className="cafe-nutrition" id="cafe-detail-panel" role="tabpanel" aria-labelledby={`cafe-tab-${detailTab}`}>
          {detailTab === 'nutrition' ? <><div className="cafe-section-heading"><h2>영양정보</h2><small>1회 제공량 기준 · {volumeLabel(detail.data)}</small></div><dl className="cafe-facts"><div><dt>브랜드</dt><dd>{detail.data.brandName}</dd></div><div><dt>메뉴명</dt><dd>{detail.data.menuName}</dd></div><div><dt>온도 · 사이즈</dt><dd>{variantLabel(detail.data)}</dd></div><div><dt>영양정보 기준</dt><dd>{detail.data.checkedAt} · 공식 공개 자료</dd></div>{metrics.map(metric => <div key={metric}><dt>{metricNames[metric]}</dt><dd><Metric drink={detail.data!} metric={metric} /></dd></div>)}</dl><details><summary>100ml당 영양정보 · 비교 기준</summary><MetricCells drink={detail.data} basis="100ml" muted /><Basis value={detailBasis} onChange={setDetailBasis} /></details><details><summary>추가 영양성분</summary><dl className="cafe-facts">{[['나트륨', detail.data.sodiumMg, 'mg'], ['탄수화물', detail.data.carbsG, 'g'], ['지방', detail.data.fatG, 'g'], ['포화지방', detail.data.satFatG, 'g'], ['단백질', detail.data.proteinG, 'g']].map(([name, value, unit]) => <div key={String(name)}><dt>{name}</dt><dd>{typeof value !== 'number' || !Number.isFinite(value) ? '미공개' : `${value} ${unit}`}</dd></div>)}</dl>{detail.data.allergens && <p>알레르기: {detail.data.allergens}</p>}</details></> : detailTab === 'sizes' ? <><h2>사이즈별 정보</h2>{detailVariants.isPending && detail.data.drinkName && <p role="status">사이즈 정보를 불러오는 중…</p>}<ul className="cafe-size-list">{(detailVariants.data?.find(brand => brand.brandSlug === detail.data!.brandSlug)?.variants ?? [detail.data]).map(variant => <li key={variant.drinkKey}><Link to={`/cafe/drinks/${variant.drinkKey}?basis=${detailBasis}`} replace state={location.state}>{variantLabel(variant)}</Link><MetricCells drink={variant} /></li>)}</ul>{detail.data.volumeSource === 'BRAND_SIZE_TABLE' && <p className="cafe-note">{volumeExplanation}</p>}</> : <><h2>제품 설명</h2><p>{detail.data.notes}</p></>}
        </section>
        <section className="cafe-source-card"><h2>출처</h2><CafeSources drink={detail.data} /></section>
        <p className="cafe-note">{detail.data.priceKrw == null ? '공식 미공개 · 가격 정보 미제공' : `${detail.data.priceKrw.toLocaleString()}원`}. 브랜드 기본 레시피 기준이며 매장별 판매 여부는 확인되지 않았습니다.</p>{nearbyOpen && <div id="cafe-detail-nearby">{nearbyResults}</div>}
      </>}
    </section> : null}
    {shareMessage && <p role="status" className="cafe-share-message">{shareMessage}</p>}
    {!filterPage && <><Footer /></>}
  </main>;
}
