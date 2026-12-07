import { useEffect, useLayoutEffect, useRef, useState, type ComponentProps, type ReactNode } from 'react';
import { useLocation } from 'react-router-dom';
import { ChevronLeft, ChevronRight } from 'lucide-react';
import { useQuery } from '@tanstack/react-query';
import { fetchCafeBrands, fetchCafeCollection, type CafeFilters } from '../../api/rankingApi';
import CafeCompactRows from './CafeCompactRows';
import { CafeCollectionEvidence, CafeCollectionOptions } from './CafeCollection';
import { groupCafeMilkCards, groupOptions, namedMatches, statuses } from './cafeCollectionEvidence';
import { CafeBrandBadge } from './CafeArt';
import { volumeLabel } from './cafeView';

const carouselPositions = new Map<string, number>();
const menuVariants = new Map<string, string>();

function BrandCarousel({ name, slug, children, count }: { name: string; slug: string; children: ReactNode; count: number }) {
  const location = useLocation();
  const identity = `${location.pathname}${location.search}:${name}`;
  const rail = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    if (rail.current) rail.current.scrollLeft = carouselPositions.get(identity) ?? 0;
  }, [identity]);
  const [edges, setEdges] = useState({ start: true, end: true });
  const measure = () => {
    const element = rail.current;
    if (element) setEdges({ start: element.scrollWidth <= element.clientWidth + 1 || element.scrollLeft <= 1, end: element.scrollLeft + element.clientWidth >= element.scrollWidth - 1 });
  };
  useEffect(() => {
    measure();
    const element = rail.current;
    const observer = typeof ResizeObserver === 'undefined' ? undefined : new ResizeObserver(measure);
    if (element) observer?.observe(element);
    window.addEventListener('resize', measure);
    return () => { observer?.disconnect(); window.removeEventListener('resize', measure); };
  }, [count]);
  const move = (direction: number) => {
    const element = rail.current;
    if (element) element.scrollBy({ left: direction * element.clientWidth * .9, behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  };
  return <>
    <div className="cafe-brand-carousel-header">
      <h2><CafeBrandBadge slug={slug} name={name} />{name}</h2>
      <span className="cafe-brand-carousel-count">음료 {count}개</span>
    {count > 1 && !(edges.start && edges.end) && <div className="cafe-brand-carousel-controls" role="group" aria-label={`${name} 음료 이동`}>
      <button type="button" disabled={edges.start} aria-label={`${name} 이전 음료`} onClick={() => move(-1)}><ChevronLeft size={20} aria-hidden="true" /></button>
      <button type="button" disabled={edges.end} aria-label={`${name} 다음 음료`} onClick={() => move(1)}><ChevronRight size={20} aria-hidden="true" /></button>
    </div>}
    </div>
    <div ref={rail} className={`cafe-brand-carousel${count === 1 ? " cafe-brand-carousel--single" : ""}`} role="group" aria-label={`${name} 음료`} tabIndex={count > 1 ? 0 : undefined} onScroll={() => { measure(); if (rail.current) carouselPositions.set(identity, rail.current.scrollLeft); }} onKeyDown={event => {
      if (event.target !== event.currentTarget || !['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
      event.preventDefault();
      if (event.key === 'Home' || event.key === 'End') rail.current?.scrollTo({ left: event.key === 'Home' ? 0 : rail.current.scrollWidth, behavior: 'auto' });
      else move(event.key === 'ArrowRight' ? 1 : -1);
    }}>{children}</div>
  </>;
}

type Props = Omit<ComponentProps<typeof CafeCompactRows>, 'renderCards'> & { filters: CafeFilters; nearby?: boolean; page: number; size: number; onPage: (page: number) => void };
export default function CafeMilkBrandResults({ filters, nearby = false, page: requestedPage, size, onPage, ...props }: Props) {
  const location = useLocation();
  const identity = `${location.pathname}${location.search}`;
  const [variants, setVariants] = useState<Record<string, string>>({});
  const collection = useQuery({ queryKey: ['cafe', 'collection'], queryFn: fetchCafeCollection, staleTime: 300000, retry: false });
  const brands = useQuery({ queryKey: ['cafe', 'brands'], queryFn: fetchCafeBrands, staleTime: 300000 });
  const names = new Map(brands.data?.map(brand => [brand.brandSlug, brand.brandName]));
  const evidenceTier = (brand: { options: { availability: string }[] }) => brand.options.some(option => option.availability === 'named-product-statement') ? 0 : brand.options.some(option => !option.availability.startsWith('historical')) ? 1 : 2;
  const evidence = (collection.data ?? []).filter(brand => !filters.brand?.length || filters.brand.includes(brand.brandSlug)).map(brand => ({ ...brand, options: groupOptions(brand.options.filter(option => (!filters.milkOption || option.options.includes(filters.milkOption)) && (option.availability !== 'named-product-statement' || !!option.menuName && namedMatches(option.menuName, names.get(brand.brandSlug) ?? brand.brandSlug, filters)))) })).filter(brand => brand.options.length).sort((a, b) => evidenceTier(a) - evidenceTier(b));
  return <div className="cafe-milk-brand-results">
    {nearby && <p className="cafe-note">브랜드 공식 안내입니다. 현재 위치 주변 매장의 제공 여부와 재고는 확인되지 않았습니다.</p>}
    {collection.isPending && <p className="cafe-note">공식 안내를 불러오는 중입니다.</p>}
    {collection.isError && <p className="cafe-note">최근 공식 안내를 불러오지 못했습니다.</p>}
    <CafeCompactRows {...props} tradeoffRows={props.rows.slice(0, size)} renderCards={cards => {
      const groups = groupCafeMilkCards<{ brandSlug: string; card?: typeof cards[number] }>(cards.map(card => ({ brandSlug: card.entry.brandSlug, card })), evidence.map(brand => ({ brandSlug: brand.brandSlug, card: undefined })));
      const all = [...groups];
      const page = Math.min(requestedPage, Math.max(0, Math.ceil(all.length / size) - 1));
      return <>
        {all.slice(page * size, (page + 1) * size).map(([slug, items]) => {
          const drinks = items.flatMap(item => item.card ? [item.card] : []);
          // Exact menu names only: aliases and ingredient names remain separate cards.
          const menus = new Map<string, typeof drinks>();
          drinks.forEach(card => {
            const key = card.entry.drink?.menuName ?? card.entry.brandSlug;
            menus.set(key, [...(menus.get(key) ?? []), card]);
          });
          const brand = evidence.find(item => item.brandSlug === slug);
          const name = drinks[0]?.entry.brandName ?? names.get(slug) ?? slug;
          const compact = (value: string) => value.normalize('NFKC').toLocaleLowerCase('ko').replace(/\s+/g, '').replace(/녹차|그린티/g, '말차').replace(/라테/g, '라떼');
          const named = brand?.options.filter(option => option.availability === 'named-product-statement' && !drinks.some(card => card.entry.drink && compact(card.entry.drink.menuName) === compact(option.menuName ?? ''))) ?? [];
          const supporting = brand?.options.filter(option => !named.includes(option)) ?? [];
          return <section className="cafe-milk-brand-section" key={slug} aria-label={`${name} 대체 우유 안내`}>
            {menus.size + named.length === 0 && <h2><CafeBrandBadge slug={slug} name={name} />{name}</h2>}
            {menus.size + named.length > 0 && <BrandCarousel name={name} slug={slug} count={menus.size + named.length}>
              {[...menus].map(([menuName, recipes]) => {
                const key = JSON.stringify([identity, slug, menuName]);
                const variantKey = (card: typeof recipes[number]) => card.entry.temperatureCard?.key ?? card.entry.drink?.drinkKey ?? slug;
                const selected = recipes.find(card => variantKey(card) === (variants[key] ?? menuVariants.get(key))) ?? recipes[0];
                return selected.withControls(recipes.length > 1 ? <label>크기·온도
                  <select aria-label={`${name} ${menuName} 레시피 선택`} value={variantKey(selected)} onChange={event => {
                    menuVariants.set(key, event.target.value);
                    setVariants(previous => ({ ...previous, [key]: event.target.value }));
                  }}>{recipes.map(card => <option key={variantKey(card)} value={variantKey(card)}>{card.entry.drink ? [card.entry.temperatureCard?.recipes.map(recipe => recipe.temperature).filter(Boolean).join('/') || card.entry.drink.temperature, volumeLabel(card.entry.drink), card.entry.drink.caffeineStatus === 'DECAF' ? '디카페인' : undefined].filter(Boolean).join(' · ') : '음료 선택 필요'}</option>)}</select>
                </label> : null);
              })}
              {named.map((option, index) => <article className="cafe-official-drink-card" key={`official-${index}`}>
                <p className="cafe-note">메뉴 이름으로 확인된 우유 변경</p>
                <CafeCollectionEvidence brandSlug={slug} option={option} namedResult />
              </article>)}
            </BrandCarousel>}
            {brand && <div className="cafe-collection">
              <p className="cafe-note">최근 확인 {brand.finishedAt.slice(0, 10)} · 메뉴 {statuses[brand.menuStatus] ?? '미확인'} · 우유 옵션 {statuses[brand.milkStatus] ?? '미확인'}</p>
              {<CafeCollectionOptions brandSlug={slug} options={supporting.filter(option => option.scope === 'store')} />}
              {supporting.filter(option => option.scope !== 'store').map((option, index) => <div key={index}>
                <h3>{option.availability.startsWith('historical') ? '지난 공식 안내' : option.availability === 'named-product-statement' ? '메뉴 이름으로 확인된 우유 변경' : '브랜드·매장 우유 옵션 안내'}</h3>
                {option.availability !== 'named-product-statement' && <p className="cafe-note">메뉴별 변경 가능 여부와 영양정보는 별도 확인이 필요합니다. 매장 재고는 확인되지 않았습니다.</p>}
                <CafeCollectionEvidence brandSlug={slug} option={option} namedResult={option.availability === 'named-product-statement'} />
              </div>)}
            </div>}
          </section>;
        })}
        {all.length > size && <nav className="cafe-pagination" aria-label={nearby ? '주변 브랜드 페이지' : '브랜드 페이지'}>
          <button disabled={page === 0} onClick={() => onPage(page - 1)}>이전</button><span>{page + 1} / {Math.ceil(all.length / size)}</span><button disabled={(page + 1) * size >= all.length} onClick={() => onPage(page + 1)}>다음</button>
        </nav>}
      </>;
    }} />
    {!props.rows.length && collection.isSuccess && !evidence.length && <p className="cafe-note">현재 조건에 맞는 브랜드·매장 우유 옵션 안내가 없습니다.</p>}
  </div>;
}
