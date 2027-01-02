import { useMemo, useState, type ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import type { CafeTemperatureCard, CafeTemperatureControl } from './cafeTemperatureCards';
import type { CafeDrink } from '../../api/rankingApi';
import { CafeSources } from './CafeSources';
import { cafeSurveyDate } from './cafeSource';
import { useCafeDesktop } from './useCafeDesktop';
import { useCafeFavorites } from './cafeFavorites';
import { Heart } from 'lucide-react';
import { CafeBrandBadge } from './CafeArt';
import { cafeComparison, cafeExtremaKeys, cafeTradeoffGroups, cafeResultPositions } from './cafeComparison';
import CafeComparisonSummary from './CafeComparisonSummary';
import { cafeKnownMilkLabel } from './cafeMilkOptions';
import { cafeResultMatchLabel } from './cafeSearchMatch';
import { CafeCompareToggle } from './CafeCompareSelection';
import CafeCompactCard from './CafeCompactCard';
import CafeBrandMenuCards from './CafeBrandMenuCards';
import { cafeMenuKey, cafeMenuLabel, cafeMenuName, cafeMetric, volumeLabel, metricNames, type CafeMetric } from './cafeView';

function CardFooter({ grouped, children }: { grouped: boolean; children: ReactNode }) {
  return grouped ? <div className="cafe-card-footer">{children}</div> : <>{children}</>;
}

const metrics: CafeMetric[] = ['sugar', 'caffeine', 'kcal'];
export interface CafeCompactEntry { brandSlug: string; brandName: string; drink: CafeDrink | null; temperatureCard?: CafeTemperatureCard }
// 온도를 고른 화면에서는 온도를 밝히지 않은 메뉴도 함께 나오므로 그 사실을 적는다.
const variantLabel = (drink: CafeDrink, temperatureChosen: boolean) => [drink.temperature ?? (temperatureChosen ? '온도 미표시' : undefined), volumeLabel(drink), drink.caffeineStatus === 'DECAF' ? '디카페인' : undefined, drink.multiServing ? '여러 잔 분량' : undefined].filter(Boolean).join(' · ');

/** The named comparison and nearby comparison share this exact table presentation. */
export default function CafeCompactRows({ collapseSummary = false, singleBrand, menuTotal, rows, basis, identity, entries, minimumRows = rows, scope = '조건에 맞는 음료 전체', total, renderDetails, onOpen, beforeCards, collapseDetails = false, rankOffset = 0, temperatureCards, temperatureControl, renderCards, tradeoffRows = rows }: { /** 요약 상자를 세 수치만 보이게 접어서 시작한다. */ collapseSummary?: boolean; /** 한 브랜드의 음료만 나오는 목록. 브랜드는 목록 위에 한 번만 적고 카드에서는 뺀다. */ singleBrand?: { slug: string; name: string }; /** 조건에 맞는 음료 수. 주면 같은 음료의 크기·온도를 한 카드에서 고르고, rows 에는 이 쪽에 나올 음료의 레시피를 모두 넣는다. */ menuTotal?: number; tradeoffRows?: CafeDrink[]; renderCards?: (cards: { entry: CafeCompactEntry; node: ReactNode; withControls: (controls: ReactNode) => ReactNode }[]) => ReactNode; temperatureCards?: CafeTemperatureCard[]; temperatureControl?: CafeTemperatureControl; beforeCards?: ReactNode; collapseDetails?: boolean; rankOffset?: number; rows: CafeDrink[]; basis: 'serving' | '100ml'; identity?: string; entries?: CafeCompactEntry[]; minimumRows?: CafeDrink[]; scope?: string; total?: number; renderDetails?: (entry: CafeCompactEntry) => ReactNode; onOpen?: () => void }) {
  const desktop = useCafeDesktop();
  const location = useLocation();
  const temperatureChosen = ['HOT', 'ICE'].includes(new URLSearchParams(location.search).get('temperature') ?? '');
  const [showMax, setMax] = useState(() => { try { return sessionStorage.getItem('cafe:show-max') === 'true'; } catch { return false; } });
  const setShowMax = (value: boolean) => { setMax(value); try { sessionStorage.setItem('cafe:show-max', String(value)); } catch { /* Optional display preference; no coordinates. */ } };
  const [tradeoff, setTradeoff] = useState(false);
  const [localTemperatures, setLocalTemperatures] = useState<Record<string, string>>({});
  const selectedTemperatures = temperatureControl?.selected ?? localTemperatures;
  const cardsByRepresentative = useMemo(() => new Map(temperatureCards?.map(card => [card.representative.drinkKey, card])), [temperatureCards]);
  const activeMinimum = useMemo(() => minimumRows.map(row => {
    const card = cardsByRepresentative.get(row.drinkKey);
    return card?.recipes.find(recipe => recipe.drinkKey === selectedTemperatures[card.key]) ?? row;
  }), [minimumRows, cardsByRepresentative, selectedTemperatures]);
  const comparison = useMemo(() => cafeComparison(activeMinimum, basis), [activeMinimum, basis]);
  const extrema = useMemo(() => cafeExtremaKeys(comparison), [comparison]);
  const fronts = useMemo(() => tradeoff ? cafeTradeoffGroups(comparison.rows.length > 200 ? tradeoffRows : comparison.rows, basis, metrics) : null, [tradeoff, comparison, basis, tradeoffRows]);
  const favorites = useCafeFavorites();
  const [sources, setSources] = useState<Record<string,boolean>>({});
  const returnTo = identity ?? location.pathname + location.search;
  const brands: CafeCompactEntry[] = entries ?? rows.map(row => {
    const temperatureCard = cardsByRepresentative.get(row.drinkKey);
    const drink = temperatureCard?.recipes.find(recipe => recipe.drinkKey === selectedTemperatures[temperatureCard.key]) ?? row;
    return { brandSlug: drink.brandSlug, brandName: drink.brandName, drink, temperatureCard };
  });
  const optionRows = temperatureCards?.flatMap(card => card.recipes);
  const hasTemperaturePairs = temperatureCards?.some(card => card.recipes.length > 1);
  const selectTemperature = (card: CafeTemperatureCard, drinkKey: string) => {
    if (temperatureControl) temperatureControl.select(card.key, drinkKey);
    else setLocalTemperatures(previous => ({ ...previous, [card.key]: drinkKey }));
  };
  // 음료별로 묶을 때는 순서 번호도 음료마다 하나씩 매긴다.
  const menuKeys = brands.map((entry, index) => menuTotal !== undefined && entry.drink ? cafeMenuKey(entry.drink) : String(index));
  const menuOrder = new Map<string, number>();
  menuKeys.forEach(key => { if (!menuOrder.has(key)) menuOrder.set(key, menuOrder.size); });
  const cardNodes = brands.map((entry, index) => { const drink = entry.drink; const position = menuOrder.get(menuKeys[index])!; const details = renderDetails?.(entry); const withControls = (controls?: ReactNode) => <CafeCompactCard role={renderCards ? "table" : "rowgroup"} aria-label={renderCards ? `${entry.brandName} ${drink?.menuName ?? "음료"} 영양정보` : undefined} key={entry.temperatureCard?.key ?? drink?.drinkKey ?? entry.brandSlug} drink={drink} before={<>
      <span className="cafe-card-rank" aria-label={`표시 순서 ${rankOffset + position + 1}`}>{rankOffset + position + 1}</span>
      {drink && <button className="cafe-card-favorite" type="button" aria-pressed={favorites.saved.includes(drink.drinkKey)} aria-label={`${entry.brandName} ${drink.menuName} 찜${favorites.saved.includes(drink.drinkKey) ? ' 해제' : ''}`} onClick={() => favorites.toggle(drink.drinkKey)}><Heart size={23} fill={favorites.saved.includes(drink.drinkKey) ? 'currentColor' : 'none'} /></button>}
 </>} identity={<span role="rowheader" className="cafe-compact-identity">{drink ? <Link className="cafe-compact-name" id={`drink-${drink.drinkKey}`} to={`/cafe/drinks/${drink.drinkKey}?basis=${basis}`} state={{ returnTo, comparisonDrinkKey:drink.drinkKey, comparisonBasis:basis, comparisonScope:scope, extrema:metrics.flatMap(metric => [...(extrema[metric].min.has(drink.drinkKey) ? [`${metricNames[metric]} 최저`] : []), ...(showMax && extrema[metric].max.has(drink.drinkKey) ? [`${metricNames[metric]} 최고`] : [])]) }} onClick={() => { onOpen?.(); cafeResultPositions.set(returnTo, { scroll: window.scrollY, focus: `drink-${drink.drinkKey}` }); }}>{!singleBrand && <CafeBrandBadge slug={drink?.brandSlug ?? entry.brandSlug} name={entry.brandName} />}<span>{singleBrand ? <strong>{cafeMenuName(drink)}</strong> : <><strong>{entry.brandName}</strong><span>{cafeMenuName(drink)}</span></>}<small className={controls ? "cafe-variant-summary-hidden" : undefined}>{variantLabel(drink, temperatureChosen)}</small>{controls && drink.caffeineStatus === 'DECAF' && <small>디카페인</small>}{cafeKnownMilkLabel(drink) && <small className="cafe-milk-availability">{cafeKnownMilkLabel(drink)}</small>}{cafeResultMatchLabel(drink) && <small className="cafe-match-reason">{cafeResultMatchLabel(drink)}</small>}</span></Link> : <span className="cafe-compact-name"><CafeBrandBadge slug={entry.brandSlug} name={entry.brandName} /><span><strong>{entry.brandName}</strong><span>음료 선택 필요</span></span></span>}</span>} controls={controls} metrics={metrics.map(metric => { const value = drink ? cafeMetric(drink, metric, basis) : null; return <span role="cell" key={metric} className={`cafe-compact-metric cafe-metric-cell--${metric}`}><span className="cafe-metric-label">{metricNames[metric]}</span><span className="cafe-metric" aria-label={`${metricNames[metric]} ${value?.amount ?? '선택 필요'}${value?.unit ?? ''}${basis === '100ml' ? ' / 100ml' : ''} ${value?.status ?? ''}`}>{renderCards ? <span className="cafe-metric-amount"><b>{value?.amount ?? '선택 필요'}</b>{value?.unit && <small>{value.unit}</small>}</span> : <><b>{value?.amount ?? '선택 필요'}</b>{value?.unit && <small>{value.unit}</small>}</>}{value?.status && ' '}{value?.status && <small className="cafe-caffeine-state">{value.status}</small>}</span>{drink && extrema[metric].min.has(drink.drinkKey) && <span className="cafe-compact-min" role="img" aria-label={`${metricNames[metric]} 최저`}>최저</span>}{drink && showMax && extrema[metric].max.has(drink.drinkKey) && <span className="cafe-compact-min" role="img" aria-label={`${metricNames[metric]} 최고`}>최고</span>}</span>; })}>

      {entry.temperatureCard && entry.temperatureCard.recipes.length > 1 && <div role="row" className="cafe-temperature-options"><div role="cell" aria-colspan={4}>
        <div role="group" aria-label={`${entry.brandName} ${drink!.menuName} 온도 선택`}>
          {['HOT', 'ICE'].map(temperature => { const recipe = entry.temperatureCard!.recipes.find(option => option.temperature === temperature)!; return <button key={temperature} type="button" aria-pressed={drink!.drinkKey === recipe.drinkKey} onClick={() => selectTemperature(entry.temperatureCard!, recipe.drinkKey)}>{temperature}</button>; })}
        </div><small>칼로리·당류·카페인이 같습니다.</small>
      </div></div>}
      <CardFooter grouped={!!renderCards}>
      {drink && <CafeCompareToggle drink={drink} basis={basis} />}
      {drink && <div className="cafe-compact-actions" role="row"><div role="cell" aria-colspan={4}><details open={!!sources[drink.drinkKey]} onToggle={event=>{const open=event.currentTarget.open;setSources(previous=>({...previous,[drink.drinkKey]:open}));}}><summary>출처 · {cafeSurveyDate(drink.notes) ? `자료 기준일 ${cafeSurveyDate(drink.notes)}` : drink.checkedAt}</summary>{sources[drink.drinkKey] && <><CafeSources drink={drink} />{renderCards && <p>{drink.allergens ? `공식 알레르기 표시: ${drink.allergens}` : '공식 알레르기 표시 자료가 없습니다.'}</p>}</>}</details></div></div>}
      {details && <div role="row" className={`cafe-compact-secondary ${!collapseDetails ? 'cafe-compact-secondary--expanded' : ''}`}><div role="cell" aria-colspan={4}>{collapseDetails ? <details><summary>메뉴 · 레시피 선택</summary>{details}</details> : details}</div></div>}
      </CardFooter>
    </CafeCompactCard>; return { entry, get node() { return withControls(); }, withControls }; });
  return <>
    {(!renderCards || minimumRows.length > 0) && <CafeComparisonSummary countLabel={renderCards || menuTotal !== undefined ? "레시피" : "메뉴"} comparison={comparison} basis={basis} showMax={showMax} onShowMax={setShowMax} scope={scope} total={total ?? comparison.rows.length} temperatureRows={hasTemperaturePairs ? optionRows : undefined} hideBrand={!!singleBrand} collapsible={collapseSummary} />}
    {(!renderCards || minimumRows.length > 0) && beforeCards}
    {singleBrand && <div className="cafe-brand-carousel-header cafe-single-brand"><h2><CafeBrandBadge slug={singleBrand.slug} name={singleBrand.name} />{singleBrand.name}</h2><span className="cafe-brand-carousel-count">음료 {menuTotal ?? total ?? rows.length}개</span></div>}
    <div className="cafe-compact-table" role={renderCards ? undefined : "table"} aria-label={renderCards ? undefined : `카페별 영양정보 비교 · ${basis === 'serving' ? '1회 제공량' : '100ml당'} 기준`}>
    {desktop && !renderCards && <div className="cafe-desktop-table-head" role="row"><span role="columnheader">음료 · 선택 레시피</span>{metrics.map(metric => <span role="columnheader" key={metric}>{metricNames[metric]}</span>)}</div>}
    {renderCards ? renderCards(cardNodes) : menuTotal !== undefined ? [...menuOrder.keys()].map(key => {
      const cards = cardNodes.filter((_, index) => menuKeys[index] === key);
      const { entry } = cards[0];
      return <CafeBrandMenuCards key={key} slug={entry.brandSlug} name={entry.brandName} menus={new Map([[entry.drink ? cafeMenuLabel(entry.drink) : key, cards]])} />;
    }) : cardNodes.map(card => card.node)}
  </div>
    {(!renderCards || minimumRows.length > 0) && <details className="cafe-tradeoff" onToggle={event => setTradeoff(event.currentTarget.open)}><summary>세 영양소 함께 비교</summary>{comparison.rows.length > 200 && <p className="cafe-note">계산 범위: {renderCards ? '현재 정렬의 앞부분' : '현재 페이지'} {tradeoffRows.length}개 레시피. 전체 {comparison.rows.length}개의 지표별 최저·최고는 위 요약에서 확인할 수 있습니다. 직접 고른 최대 4개는 비교함에서 함께 비교하세요.</p>}<p className="cafe-note">세 수치가 모두 확인된 레시피에서 모두 낮거나 같고 하나 이상 더 낮은 다른 레시피가 없는 공동 후보를 묶습니다. 그룹 안에서는 우열을 정하지 않으며 수치가 같은 레시피도 함께 표시합니다. 점수와 종합 우승은 없습니다.</p>{fronts?.groups.map((group,index)=><p key={index}><strong>공동 후보 그룹 {index+1}</strong> · {group.map(row=>`${row.brandName} ${row.menuName}`).join(' / ')}</p>)}{!!fronts?.incomplete.length && <p>자료 부족 · 그룹 제외: {fronts.incomplete.map(row=>`${row.brandName} ${row.menuName}`).join(' / ')}</p>}{fronts && !fronts.groups.length && <p>세 수치가 모두 확인된 레시피가 없습니다.</p>}</details>}
  </>;
}
