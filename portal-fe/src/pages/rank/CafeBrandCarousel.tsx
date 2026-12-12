import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react';
import { useLocation } from 'react-router-dom';
import { ChevronLeft, ChevronRight } from 'lucide-react';
import { CafeBrandBadge } from './CafeArt';

const carouselPositions = new Map<string, number>();

export default function CafeBrandCarousel({ name, slug, children, count, section }: { name: string; slug: string; children: ReactNode; count: number; section: 'changed' | 'native' | 'keyword' }) {
  const location = useLocation();
  const identity = `${location.pathname}${location.search}:${section}:${slug}`;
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
