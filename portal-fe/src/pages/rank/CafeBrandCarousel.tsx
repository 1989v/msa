import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react';
import { useLocation } from 'react-router-dom';
import { ChevronLeft, ChevronRight } from 'lucide-react';
import { CafeBrandBadge } from './CafeArt';

const carouselPositions = new Map<string, { left: number; shown: number }>();
const firstCards = 4;
const longRow = 12;

/** children 을 함수로 주면 긴 줄은 처음 몇 장만 그리고, 끝에 가까워질 때 이어서 그린다. 넓은 검색어는 한 브랜드에 수백 장이 나온다. 짧은 줄은 한 번에 다 그려 음료 이름 하나를 비교하는 화면이 그대로 남는다. */
export default function CafeBrandCarousel({ name, slug, children, count, section }: { name: string; slug: string; children: ReactNode | ((shown: number) => ReactNode); count: number; section: 'changed' | 'native' | 'keyword' }) {
  const location = useLocation();
  const identity = `${location.pathname}${location.search}:${section}:${slug}`;
  const rail = useRef<HTMLDivElement>(null);
  const [drawn, setDrawn] = useState(() => ({ identity, shown: carouselPositions.get(identity)?.shown ?? firstCards }));
  if (drawn.identity !== identity) setDrawn({ identity, shown: carouselPositions.get(identity)?.shown ?? firstCards });
  const shown = typeof children === 'function' && count > longRow ? Math.min(count, drawn.shown) : count;
  const afterDraw = useRef<(() => void) | null>(null);
  useLayoutEffect(() => {
    if (rail.current) rail.current.scrollLeft = carouselPositions.get(identity)?.left ?? 0;
  }, [identity]);
  useLayoutEffect(() => {
    afterDraw.current?.();
    afterDraw.current = null;
  }, [shown]);
  // 남은 폭이 한 화면이 안 되면 다음 장들을 그린다. 그린 뒤에 할 이동이 있으면 함께 맡긴다.
  const drawMore = (then?: () => void, all = false) => {
    const element = rail.current;
    if (!element || shown >= count || (!all && element.scrollWidth - element.scrollLeft - element.clientWidth >= element.clientWidth)) return false;
    afterDraw.current = then ?? null;
    setDrawn({ identity, shown: all ? count : Math.min(count, shown + firstCards) });
    return true;
  };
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
  }, [count, shown]);
  const move = (direction: number) => {
    const element = rail.current;
    if (!element) return;
    const scroll = () => element.scrollBy({ left: direction * element.clientWidth * .9, behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    if (direction < 0 || !drawMore(scroll)) scroll();
  };
  const atEnd = edges.end && shown >= count;
  return <>
    <div className="cafe-brand-carousel-header">
      <h2><CafeBrandBadge slug={slug} name={name} />{name}</h2>
      <span className="cafe-brand-carousel-count">음료 {count}개</span>
    {count > 1 && !(edges.start && atEnd) && <div className="cafe-brand-carousel-controls" role="group" aria-label={`${name} 음료 이동`}>
      <button type="button" disabled={edges.start} aria-label={`${name} 이전 음료`} onClick={() => move(-1)}><ChevronLeft size={20} aria-hidden="true" /></button>
      <button type="button" disabled={atEnd} aria-label={`${name} 다음 음료`} onClick={() => move(1)}><ChevronRight size={20} aria-hidden="true" /></button>
    </div>}
    </div>
    <div ref={rail} className={`cafe-brand-carousel${count === 1 ? " cafe-brand-carousel--single" : ""}`} role="group" aria-label={`${name} 음료`} tabIndex={count > 1 ? 0 : undefined} onScroll={() => { measure(); drawMore(); if (rail.current) carouselPositions.set(identity, { left: rail.current.scrollLeft, shown }); }} onKeyDown={event => {
      if (event.target !== event.currentTarget || !['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
      event.preventDefault();
      const toEnd = () => rail.current?.scrollTo({ left: rail.current.scrollWidth, behavior: 'auto' });
      if (event.key === 'Home') rail.current?.scrollTo({ left: 0, behavior: 'auto' });
      else if (event.key === 'End') { if (!drawMore(toEnd, true)) toEnd(); }
      else move(event.key === 'ArrowRight' ? 1 : -1);
    }}>{typeof children === 'function' ? children(shown) : children}</div>
  </>;
}
