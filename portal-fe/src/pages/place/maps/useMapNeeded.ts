import { useEffect, useState, type RefObject } from 'react';
import { onMapRejected } from './mapGate';
import type { SyntheticEvent } from 'react';
import { isTrustedMapActivation } from './mapActivation';

export function useMapIntent() {
  const [requested, setRequested] = useState(false);
  const request = (event: SyntheticEvent) => {
    if (isTrustedMapActivation(event) && document.visibilityState === 'visible' && !navigator.webdriver && !isCrawler(navigator.userAgent)) setRequested(true);
  };
  return { requested, request };
}

/** 상자가 이만큼 보여야 「지도를 보고 있다」로 친다 */
const VISIBLE_RATIO = 0.2;

/**
 * 스스로 밝히는 크롤러. 검색 로봇은 스크립트를 돌리면서 화면 진입 신호까지 모두 켜므로 화면 조건만으로는
 * 걸러지지 않는다. 서버 원장의 목록(common CrawlerUserAgents)과 같은 관행을 본다.
 */
const CRAWLER = /bot\b|crawler|spider|yeti|slurp|headless|lighthouse|meta-external|webindexer|facebookexternalhit|\(compatible;/i;

export const isCrawler = (userAgent: string) => CRAWLER.test(userAgent);

/**
 * 지도를 불러야 할 때인가 — 지도를 직접 요청했고 지도 자리가 실제로 보였을 때 true 가 되고 유지된다.
 * 지도 호출은 이용량으로 세므로, 거기까지 내려오지 않은 방문과 크롤러 · 자동 조작 브라우저에게는 부르지 않는다.
 * 지도 제공자가 거절하면 잠깐 false 가 됐다가 돌아온다 — 부르는 쪽 effect 가 지도를 치우고 무료 지도로 다시 띄운다.
 */
export function useMapNeeded(host: RefObject<HTMLElement | null>, enabled = true, explicitIntent = false): boolean {
  const [visible, setVisible] = useState(() => typeof document !== 'undefined' && document.visibilityState === 'visible');
  useEffect(() => {
    const changed = () => setVisible(document.visibilityState === 'visible');
    document.addEventListener('visibilitychange', changed);
    return () => document.removeEventListener('visibilitychange', changed);
  }, []);
  const [seen, setSeen] = useState(false);
  const [restarting, setRestarting] = useState(false);

  const wanted = enabled && explicitIntent && visible && typeof window !== 'undefined' && !navigator.webdriver && !isCrawler(navigator.userAgent);
  const canObserve = typeof window !== 'undefined' && typeof window.IntersectionObserver === 'function';
  // 관찰할 수 없는 브라우저는 보이는 것으로 친다
  if (wanted && !canObserve && !seen) setSeen(true);
  useEffect(() => {
    const element = host.current;
    if (!wanted || seen || !canObserve || !element) return;
    const observer = new IntersectionObserver((entries) => {
      if (document.visibilityState === 'visible' && entries.some((entry) => entry.isIntersecting && entry.intersectionRatio >= VISIBLE_RATIO)) setSeen(true);
    }, { threshold: VISIBLE_RATIO });
    observer.observe(element);
    return () => observer.disconnect();
  }, [host, wanted, seen, canObserve]);
  useEffect(() => onMapRejected(() => setRestarting(true)), []);
  useEffect(() => {
    if (!restarting) return;
    // false 가 화면에 한 번 반영된 뒤에 되돌린다 — 거절 신호에서 바로 되돌리면 둘이 합쳐져 아무 일도 일어나지 않는다
    const timer = setTimeout(() => setRestarting(false));
    return () => clearTimeout(timer);
  }, [restarting]);
  return seen && !restarting;
}
