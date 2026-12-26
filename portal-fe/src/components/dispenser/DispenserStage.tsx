import { useCallback, useEffect, useRef, useState } from 'react';
import { useDispenser } from './useDispenser';
import 'card-dispenser/card-dispenser.css';
import './dispenser.css';

export type DispenserSkin = 'hanji' | 'arcade' | 'paper';

export interface DispenserStageProps<T> {
  items: T[];
  render: (item: T, index: number) => string;
  onChange?: (item: T, index: number) => void;
  /** 일어난 정면 카드를 탭·클릭·Enter 했을 때 — 링크로 보낸다 */
  onActivate?: (item: T) => void;
  /** 뽑기가 돌기 시작할 때 — 앞서 뽑힌 것은 이때부터 결과가 아니다 */
  onSpinStart?: () => void;
  onSpinError?: () => void;
  /** 스핀이 멈추고 하나가 섰을 때 */
  onPicked?: (item: T) => void;
  minCards?: number;
  skin?: DispenserSkin;
  /** 판의 바탕 — 밝은 판은 서비스 화면에 펼친 카드 뽑기가 쓴다 */
  tone?: 'dark' | 'light';
  label: string;
  /** 판 아래 한 줄 — 왼쪽(출처) · 오른쪽(개수 등) */
  caption: [string, string];
  pickLabel: string;
  /** 판 맨 위에 적는 한 줄 — 화면에 펼쳐 둔 패널에서 쓴다 */
  headline?: string;
  /** 시트 안에서 열리자마자 한 번 돌릴 때 */
  spinOnMount?: boolean;
}

/**
 * 판(.kh-slab) 위의 카드 디스펜서 + 뽑기 버튼 + 캡션. 글 뽑기 시트가 쓴다.
 */
export default function DispenserStage<T>({
  items,
  render,
  onChange,
  onActivate,
  onSpinStart,
  onSpinError,
  onPicked,
  minCards,
  skin = 'hanji',
  tone = 'dark',
  label,
  caption,
  pickLabel,
  headline,
  spinOnMount = false,
}: DispenserStageProps<T>) {
  const front = useRef<number | null>(null);
  const lastPick = useRef<number | null>(null);
  const remaining = useRef<number[]>([]);
  const locked = useRef(false);
  const generation = useRef(0);
  const buttonRef = useRef<HTMLButtonElement>(null);
  const callbacks = useRef({ onSpinStart, onPicked, onSpinError });
  useEffect(() => { callbacks.current = { onSpinStart, onPicked, onSpinError }; });
  const { hostRef, apiRef } = useDispenser({
    items, render, minCards, label, onActivate,
    onChange: (item, index) => {
      front.current = index;
      onChange?.(item, index);
    },
  });
  const latestApiRef = useRef(apiRef);
  useEffect(() => { latestApiRef.current = apiRef; });
  const [spinning, setSpinning] = useState(false);
  const [waiting, setWaiting] = useState(spinOnMount && items.length > 0);
  const [configuration, setConfiguration] = useState({ items, minCards, label, spinOnMount });
  if (configuration.items !== items || configuration.minCards !== minCards
    || configuration.label !== label || configuration.spinOnMount !== spinOnMount) {
    setConfiguration({ items, minCards, label, spinOnMount });
    setSpinning(false);
    setWaiting(spinOnMount && items.length > 0);
  }
  const restoreFocus = useRef(false);

  useEffect(() => {
    const movedFocus = (event: FocusEvent) => {
      if (event.target !== buttonRef.current && event.target !== document.body) restoreFocus.current = false;
    };
    document.addEventListener('focusin', movedFocus);
    return () => document.removeEventListener('focusin', movedFocus);
  }, []);
  useEffect(() => {
    if (!spinning && restoreFocus.current) {
      restoreFocus.current = false;
      if (document.activeElement === document.body || document.activeElement === buttonRef.current) {
        buttonRef.current?.focus({ preventScroll: true });
      }
    }
  }, [spinning]);

  const spin = useCallback(() => {
    const api = latestApiRef.current.current;
    if (!api || locked.current || items.length === 0) return;
    locked.current = true;
    restoreFocus.current = document.activeElement === buttonRef.current;
    const token = generation.current;
    if (remaining.current.length === 0) remaining.current = items.map((_, index) => index);
    // The first draw includes every item. Later draws avoid the visible card and
    // the previous result when the remaining pool offers another choice.
    const current = api.currentIndex?.() ?? front.current;
    const pool = remaining.current;
    const alternatives = lastPick.current === null ? pool : pool.filter((index) => index !== current && index !== lastPick.current);
    const withoutLast = pool.filter((index) => index !== lastPick.current);
    const candidates = alternatives.length ? alternatives : withoutLast.length ? withoutLast : pool;
    const target = candidates[Math.floor(Math.random() * candidates.length)];
    setWaiting(false);
    setSpinning(true);
    const finish = () => {
      locked.current = false;
      setSpinning(false);
    };
    void (async () => {
      callbacks.current.onSpinStart?.();
      return await api.spinTo(target);
    })().then((item) => {
      if (token !== generation.current) return;
      remaining.current = remaining.current.filter((index) => index !== target);
      lastPick.current = target;
      front.current = target;
      finish();
      callbacks.current.onPicked?.(item);
    }).catch(() => {
      if (token === generation.current) {
        finish();
        callbacks.current.onSpinError?.();
      }
    });
  }, [items]);

  useEffect(() => {
    generation.current += 1;
    locked.current = false;
    remaining.current = [];
    lastPick.current = null;
    front.current = null;
    const timer = spinOnMount && items.length > 0 ? window.setTimeout(spin, 320) : undefined;
    return () => {
      generation.current += 1;
      window.clearTimeout(timer);
    };
  }, [spinOnMount, items, minCards, label, spin]);

  return (
    <div className={tone === 'light' ? 'dsp-offset' : 'kh-slab-offset dsp-offset'}>
      <div className={tone === 'light' ? 'dsp-stage dsp-stage--light' : 'kh-slab kh-grain dsp-stage'}>
        {headline && <h2 className="draw-headline dsp-headline">{headline}</h2>}
        <div ref={hostRef} className={`dsp-host dsp-host--${skin}`} />
        <button ref={buttonRef} type="button" className="dsp-btn kh-mono kh-press" onClick={spin} disabled={spinning || waiting || items.length === 0} aria-busy={spinning || waiting}>
          {pickLabel} <span aria-hidden="true">↻</span>
        </button>
        <div className="kh-mono dsp-cap">
          <span>{caption[0]}</span>
          <span>{caption[1]}</span>
        </div>
      </div>
    </div>
  );
}
