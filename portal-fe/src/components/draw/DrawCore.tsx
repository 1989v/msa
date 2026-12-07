import { useEffect, useRef, useState, type ReactNode } from 'react';
import { ArrowLeft, Gamepad2, Gift, MapPin } from 'lucide-react';
import BoardDevice, { type BoardOptions } from './BoardDevice';
import CapsuleDevice from './CapsuleDevice';
import GiftBoxDevice from './GiftBoxDevice';
import DrawResult from './DrawResult';
import type { Random } from './drawLogic';
import { DRAW_TEXT, type DrawCard, type DrawDeviceHandle, type DrawDeviceProps, type DrawLang } from './drawTypes';
import './draw.css';

export type DrawDevice = 'board' | 'capsule' | 'giftbox';

export interface DrawCoreProps<T> {
  /** 관광은 주사위 보드, 게임은 캡슐 기계, 쇼핑은 선물 상자 */
  device: DrawDevice;
  headline: string;
  /** null 이면 아직 불러오는 중 */
  items: T[] | null;
  error?: boolean;
  describe: (item: T) => DrawCard;
  /** 묶음 이름(지역·장르) — 보드 칸과 캡슐의 색을 정한다 */
  group?: (item: T) => string;
  /** 보드 칸에 그릴 그림 */
  cellIcon?: (item: T) => ReactNode;
  /** 보드 칸에 쓰는 짧은 이름 — 없으면 결과의 이름을 그대로 쓴다 */
  cellName?: (item: T) => string;
  /** 뽑는 버튼의 문구 — 없으면 장치의 기본 문구를 쓴다 */
  cta?: string;
  caption: [string, string];
  goLabel: string;
  againLabel: string;
  onGo: (item: T) => void;
  /** 결과의 이름 옆 — 찜 버튼 */
  aside?: (item: T) => ReactNode;
  lang?: DrawLang;
  random?: Random;
  /** 보드의 모양과 칸을 뒤집어 둘지 — 보드 장치에서만 쓴다 */
  board?: BoardOptions;
  /** 앞 단계로 돌아가는 버튼 — 두 단계로 뽑을 때(지역 → 여행지) */
  back?: { label: string; onClick: () => void };
}

interface Layout {
  /** 넓은 화면에서 장치와 결과를 나란히 둔다 — 서비스 첫 화면에 펼쳐 두는 자리 */
  side?: boolean;
  /** 열리자마자 뽑는 버튼에 포커스를 준다 — 시트에서만. 화면에 펼쳐 둔 장치는 들어오는 사람의 포커스를 가져가지 않는다 */
  autoFocus?: boolean;
}

const EMBLEM: Record<DrawDevice, ReactNode> = {
  board: <MapPin size={40} strokeWidth={1.5} />,
  capsule: <Gamepad2 size={40} strokeWidth={1.5} />,
  giftbox: <Gift size={40} strokeWidth={1.5} />,
};

const noGroup = () => '';

/**
 * 뽑기의 본체 — 장치에서 뽑고 결과에서 간다. 시트(DrawSheet)와 화면에 펼친 패널(DrawPanel)이 같이 쓴다.
 *
 * 좁은 화면과 시트에서는 장치 화면과 결과 화면이 번갈아 선다. 넓은 화면의 패널에서는 둘이 나란히 선다.
 * 장치는 결과가 떠 있는 동안에도 그대로 남는다(보드의 말 위치, 기계에 남은 캡슐).
 * 「다른 것 뽑기」는 장치로 돌아가 곧바로 한 번 더 뽑는다.
 */
export default function DrawCore<T>({
  device,
  headline,
  items,
  error = false,
  describe,
  group = noGroup,
  cellIcon,
  cellName,
  cta,
  caption,
  goLabel,
  againLabel,
  onGo,
  aside,
  lang = 'ko',
  random,
  board,
  back,
  side = false,
  autoFocus = false,
}: DrawCoreProps<T> & Layout) {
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
  const wantsFocus = useRef(autoFocus);

  // 뽑는 버튼이 포커스를 받는 때 — 시트가 열릴 때와 결과에서 돌아올 때
  useEffect(() => {
    if (!ready || result !== null) return;
    if (!wantsFocus.current) return;
    wantsFocus.current = false;
    stage.current?.querySelector<HTMLElement>('.draw-cta')?.focus({ preventScroll: true });
  }, [ready, result]);

  const deviceProps: DrawDeviceProps<T> | null = ready
    ? {
        ref: handle,
        items,
        lang,
        random,
        name: cellName ?? ((item) => describe(item).title),
        group,
        icon: cellIcon,
        cta,
        onStart: () => setResult(null),
        onResult: (item, note) => setResult({ item, note }),
      }
    : null;

  return (
    <div className={`draw-core draw-core--${device}${side ? ' draw-core--side' : ''}`} data-view={result ? 'result' : 'device'}>
      {error && <p className="kh-status kh-status-error">{L.error}</p>}
      {!error && items === null && <div className="kh-skeleton draw-skeleton" aria-label={L.loading} />}
      {!error && items !== null && items.length === 0 && <p className="kh-status">{L.empty}</p>}
      {deviceProps && (
        <>
          <div ref={stage} className="draw-stage">
            {back && (
              <button type="button" className="draw-back" onClick={back.onClick}>
                <ArrowLeft size={16} aria-hidden="true" />
                {back.label}
              </button>
            )}
            <h2 className="draw-headline">{headline}</h2>
            {device === 'board' && <BoardDevice key={epoch.n} {...deviceProps} {...board} />}
            {device === 'capsule' && <CapsuleDevice key={epoch.n} {...deviceProps} />}
            {device === 'giftbox' && <GiftBoxDevice key={epoch.n} {...deviceProps} />}
          </div>
          {result ? (
            <DrawResult
              card={describe(result.item)}
              note={result.note}
              emblem={EMBLEM[device]}
              goLabel={goLabel}
              againLabel={againLabel}
              onGo={() => onGo(result.item)}
              onAgain={() => {
                wantsFocus.current = true;
                setResult(null);
                handle.current?.draw();
              }}
              aside={aside?.(result.item)}
              footer={
                back && (
                  <button type="button" className="draw-back" onClick={back.onClick}>
                    <ArrowLeft size={16} aria-hidden="true" />
                    {back.label}
                  </button>
                )
              }
            />
          ) : (
            side && (
              <div className="draw-result draw-result--waiting">
                <span className="draw-result-emblem" aria-hidden="true">{EMBLEM[device]}</span>
                <p>{L.waiting[device]}</p>
              </div>
            )
          )}
          <div className="kh-mono draw-caption">
            <span>{caption[0]}</span>
            <span>{caption[1]}</span>
          </div>
        </>
      )}
    </div>
  );
}
