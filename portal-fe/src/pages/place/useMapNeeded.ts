import { useEffect, useState, type RefObject } from 'react';

/** 상자가 이만큼 보여야 「지도를 보고 있다」로 친다 */
const VISIBLE_RATIO = 0.2;

/**
 * 스스로 밝히는 크롤러. 검색 로봇은 스크립트를 돌리면서 화면 진입 신호까지 모두 켜므로 화면 조건만으로는
 * 걸러지지 않는다. 서버 원장의 목록(common CrawlerUserAgents)과 같은 관행을 본다.
 */
const CRAWLER = /bot\b|crawler|spider|yeti|slurp|headless|lighthouse|meta-external|webindexer|facebookexternalhit|\(compatible;/i;

export const isCrawler = (userAgent: string) => CRAWLER.test(userAgent);

/**
 * 지도를 불러야 할 때인가 — 지도 자리가 화면에 실제로 보였을 때 한 번 true 가 되고 유지된다.
 * 지도 호출은 이용량으로 세므로, 거기까지 내려오지 않은 방문과 크롤러에게는 부르지 않는다.
 */
export function useMapNeeded(host: RefObject<HTMLElement | null>, enabled = true): boolean {
  const [seen, setSeen] = useState(false);
  const wanted = enabled && typeof window !== 'undefined' && !isCrawler(navigator.userAgent);
  const canObserve = typeof window !== 'undefined' && typeof window.IntersectionObserver === 'function';
  // 관찰할 수 없는 브라우저는 보이는 것으로 친다
  if (wanted && !canObserve && !seen) setSeen(true);
  useEffect(() => {
    const element = host.current;
    if (!wanted || seen || !canObserve || !element) return;
    const observer = new IntersectionObserver((entries) => {
      if (entries.some((entry) => entry.isIntersecting)) setSeen(true);
    }, { threshold: VISIBLE_RATIO });
    observer.observe(element);
    return () => observer.disconnect();
  }, [host, wanted, seen, canObserve]);
  return seen;
}
