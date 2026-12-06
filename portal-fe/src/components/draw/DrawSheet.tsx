import { useEffect, useRef, useState, type ReactNode } from 'react';
import { Gamepad2, Gift, MapPin, X } from 'lucide-react';
import KhSheet from '../shell/KhSheet';
import BoardDevice from './BoardDevice';
import CapsuleDevice from './CapsuleDevice';
import GiftBoxDevice from './GiftBoxDevice';
import DrawResult from './DrawResult';
import type { Random } from './drawLogic';
import { DRAW_TEXT, type DrawCard, type DrawDeviceHandle, type DrawDeviceProps, type DrawLang } from './drawTypes';
import './draw.css';

export type DrawDevice = 'board' | 'capsule' | 'giftbox';

export interface DrawSheetProps<T> {
  /** 관광은 주사위 보드, 게임은 캡슐 기계, 쇼핑은 선물 상자 */
  device: DrawDevice;
  label: string;
  headline: string;
  /** null 이면 아직 불러오는 중 */
  items: T[] | null;
  error?: boolean;
  describe: (item: T) => DrawCard;
  /** 묶음 이름(지역·장르) — 보드 칸의 띠와 캡슐의 색을 정한다 */
  group?: (item: T) => string;
  /** 보드 칸에 그릴 아이콘 */
  cellIcon?: (item: T) => ReactNode;
  caption: [string, string];
  goLabel: string;
  againLabel: string;
  onGo: (item: T) => void;
  onClose: () => void;
  /** 결과의 이름 옆 — 찜 버튼 */
  aside?: (item: T) => ReactNode;
  lang?: DrawLang;
  random?: Random;
}

const EMBLEM: Record<DrawDevice, ReactNode> = {
  board: <MapPin size={40} strokeWidth={1.5} />,
  capsule: <Gamepad2 size={40} strokeWidth={1.5} />,
  giftbox: <Gift size={40} strokeWidth={1.5} />,
};

const noGroup = () => '';

/**
 * 뽑기 시트 — 장치 화면에서 뽑고, 결과 화면에서 간다.
 *
 * 장치는 결과 화면이 떠 있는 동안에도 그대로 남는다(보드의 말 위치, 기계에 남은 캡슐).
 * 「다른 것 뽑기」는 장치 화면으로 돌아가 곧바로 한 번 더 뽑는다.
 */
export default function DrawSheet<T>({
  device,
  label,
  headline,
  items,
  error = false,
  describe,
  group = noGroup,
  cellIcon,
  caption,
  goLabel,
  againLabel,
  onGo,
  onClose,
  aside,
  lang = 'ko',
  random,
}: DrawSheetProps<T>) {
  const L = DRAW_TEXT[lang];
  const [result, setResult] = useState<{ item: T; note: string | null } | null>(null);
  // 후보가 바뀌면 장치를 새로 세우고 결과를 거둔다. 앞선 후보로 걸어 둔 연출이 새 후보 위에서 끝나면
  // 화면에 선 칸과 결과가 갈린다 — 장치가 통째로 바뀌어야 남은 타이머도 함께 지워진다
  const [epoch, setEpoch] = useState({ items, n: 0 });
  if (epoch.items !== items) {
    setEpoch({ items, n: epoch.n + 1 });
    setResult(null);
  }
  const handle = useRef<DrawDeviceHandle>(null);
  const stage = useRef<HTMLDivElement>(null);
  const ready = !error && items !== null && items.length > 0;

  // 장치 화면이 보일 때는 뽑는 버튼이 포커스를 받는다 — 열릴 때와 결과에서 돌아올 때
  useEffect(() => {
    if (ready && result === null) stage.current?.querySelector<HTMLElement>('.draw-cta')?.focus({ preventScroll: true });
  }, [ready, result]);

  const deviceProps: DrawDeviceProps<T> | null = ready
    ? {
        ref: handle,
        items,
        lang,
        random,
        name: (item) => describe(item).title,
        group,
        icon: cellIcon,
        onStart: () => setResult(null),
        onResult: (item, note) => setResult({ item, note }),
      }
    : null;

  return (
    <KhSheet label={label} onClose={onClose} className={`kh-sheet--dialog draw-sheet draw-sheet--${device}`}>
      <button type="button" className="draw-close" aria-label={L.close} onClick={onClose}>
        <X size={18} aria-hidden="true" />
      </button>
      {error && <p className="kh-status kh-status-error">{L.error}</p>}
      {!error && items === null && <div className="kh-skeleton draw-skeleton" aria-label={L.loading} />}
      {!error && items !== null && items.length === 0 && <p className="kh-status">{L.empty}</p>}
      {deviceProps && (
        <>
          <div ref={stage} className="draw-stage" hidden={result !== null}>
            <h2 className="draw-headline">{headline}</h2>
            {device === 'board' && <BoardDevice key={epoch.n} {...deviceProps} />}
            {device === 'capsule' && <CapsuleDevice key={epoch.n} {...deviceProps} />}
            {device === 'giftbox' && <GiftBoxDevice key={epoch.n} {...deviceProps} />}
          </div>
          {result && (
            <DrawResult
              card={describe(result.item)}
              note={result.note}
              emblem={EMBLEM[device]}
              goLabel={goLabel}
              againLabel={againLabel}
              onGo={() => onGo(result.item)}
              onAgain={() => {
                setResult(null);
                handle.current?.draw();
              }}
              aside={aside?.(result.item)}
            />
          )}
          <div className="kh-mono draw-caption">
            <span>{caption[0]}</span>
            <span>{caption[1]}</span>
          </div>
        </>
      )}
    </KhSheet>
  );
}
