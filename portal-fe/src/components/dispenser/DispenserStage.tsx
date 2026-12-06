import { useEffect, useState } from 'react';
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
  const { hostRef, apiRef } = useDispenser({ items, render, onChange, onActivate, minCards, label });
  const [spinning, setSpinning] = useState(false);

  const spin = () => {
    const api = apiRef.current;
    if (!api || spinning) return;
    setSpinning(true);
    onSpinStart?.();
    void api.spinTo('random').then((item) => {
      setSpinning(false);
      onPicked?.(item);
    });
  };

  useEffect(() => {
    if (!spinOnMount || items.length === 0) return;
    // 판이 서고 한 박자 뒤에 돈다 — 열리자마자 돌면 시트 등장과 겹쳐 무엇이 움직이는지 안 보인다
    const t = window.setTimeout(spin, 320);
    return () => window.clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [spinOnMount, items]);

  return (
    <div className={tone === 'light' ? 'dsp-offset' : 'kh-slab-offset dsp-offset'}>
      <div className={tone === 'light' ? 'dsp-stage dsp-stage--light' : 'kh-slab kh-grain dsp-stage'}>
        {headline && <h2 className="draw-headline dsp-headline">{headline}</h2>}
        <div ref={hostRef} className={`dsp-host dsp-host--${skin}`} />
        <button type="button" className="dsp-btn kh-mono kh-press" onClick={spin} disabled={spinning}>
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
