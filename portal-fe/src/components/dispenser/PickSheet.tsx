import { useState } from 'react';
import { ArrowRight, Shuffle, X } from 'lucide-react';
import KhSheet from '../shell/KhSheet';
import DispenserStage, { type DispenserSkin } from './DispenserStage';
import { useShownItems } from './useDispenser';
import './dispenser.css';
import '../draw/draw.css';

export interface PickCoreProps<T> {
  label: string;
  /** null 이면 아직 불러오는 중 */
  items: T[] | null;
  error?: boolean;
  render: (item: T, index: number) => string;
  describe: (item: T) => { title: string; meta: string };
  caption: [string, string];
  goLabel: string;
  onGo: (item: T) => void;
  minCards?: number;
  skin?: DispenserSkin;
}

export interface PickSheetProps<T> extends PickCoreProps<T> {
  onClose: () => void;
}

interface Layout {
  /** 열리자마자 한 번 돌린다 — 시트에서만. 화면에 펼쳐 둔 판은 누를 때 돈다 */
  spinOnMount: boolean;
  /** 넓은 화면에서 판과 결과를 나란히 둔다 */
  side?: boolean;
  /** 아직 한 번도 뽑지 않았을 때의 버튼 이름 */
  spinLabel: string;
  /** 판 맨 위에 적는 한 줄 — 패널에서만 */
  headline?: string;
}

/**
 * 카드 뽑기의 본체 — 지금 건 필터의 결과를 카드로 세우고 돌려 하나를 뽑는다. 블로그가 쓴다.
 * 뽑힌 것은 판 바로 아래(넓은 화면의 패널에서는 옆)에 온다.
 */
function PickCore<T>({
  label,
  items,
  error = false,
  render,
  describe,
  caption,
  goLabel,
  onGo,
  minCards = 24,
  skin = 'hanji',
  spinOnMount,
  side = false,
  spinLabel,
  headline,
}: PickCoreProps<T> & Layout) {
  // 터치 기기는 40장까지 — 뽑기 후보도 그 안에서
  const shownItems = useShownItems(items ?? undefined);
  type Selection = { source: typeof shownItems; error: boolean; phase: 'idle' | 'spinning' | 'settled'; picked: T | null; failed?: boolean };
  const initialPhase = spinOnMount ? 'spinning' : 'idle';
  const [selection, setSelection] = useState<Selection>({ source: shownItems, error, phase: initialPhase, picked: null });
  // 목록 교체·로딩·실패에서 이전 결과를 즉시 지운다. 같은 목록으로 복구돼도 새로 뽑는다.
  if (selection.source !== shownItems || selection.error !== error) {
    setSelection({ source: shownItems, error, phase: initialPhase, picked: null });
  }
  const current = selection.source === shownItems && selection.error === error;
  const state = current ? selection.phase : initialPhase;
  const picked = current ? selection.picked : null;
  const settled = state === 'settled';
  const shown = picked !== null ? describe(picked) : null;
  const shownCaption: [string, string] = shownItems && /^\d+편에서 뽑기$/.test(caption[1])
    ? [caption[0], `${shownItems.length}편에서 뽑기`]
    : caption;

  return (
    <div className={`draw-core draw-core--cards${side ? ' draw-core--side' : ''}`} data-view={settled ? 'result' : 'device'}>
      {(error || (items !== null && items.length === 0)) && (
        <div className="dsp-recovery">
          <p className={error ? 'kh-status kh-status-error' : 'kh-status'} role={error ? 'alert' : 'status'}>
            {error ? '목록을 불러오지 못했습니다.' : '지금은 뽑을 항목이 없습니다.'}
          </p>
          <p className="dsp-recovery-guide">
            {error ? '페이지를 새로고침해 목록을 다시 불러오세요.' : '페이지를 새로고침해 목록을 다시 확인하세요.'}
          </p>
          <button type="button" className="draw-btn" onClick={() => window.location.reload()}>
            페이지 새로고침
          </button>
        </div>
      )}
      {!error && items === null && (
        <div className="dsp-loading" role="status" aria-live="polite">
          <div className="kh-skeleton dsp-skeleton" aria-hidden="true" />
          <p className="kh-status">뽑을 목록을 불러오는 중입니다.</p>
        </div>
      )}
      {!error && shownItems && shownItems.length > 0 && (
        <>
          {current && selection.failed && (
            <p className="kh-status kh-status-error dsp-spin-error" role="alert">뽑기를 마치지 못했습니다. 뽑기 버튼을 다시 눌러 주세요.</p>
          )}
          <DispenserStage
            items={shownItems}
            render={render}
            minCards={minCards}
            skin={skin}
            tone="light"
            label={label}
            caption={shownCaption}
            headline={headline}
            pickLabel={state === 'idle' ? spinLabel : settled ? '다시 뽑기' : '뽑는 중…'}
            spinOnMount={spinOnMount}
            onSpinStart={() => {
              setSelection({ source: shownItems, error, phase: 'spinning', picked: null });
            }}
            onSpinError={() => {
              setSelection({ source: shownItems, error, phase: 'idle', picked: null, failed: true });
            }}
            onActivate={(item) => {
              // 일어난 카드를 누르는 것도 "가기" 다 — 멈춘 뒤에만
              if (settled) onGo(item);
            }}
            onChange={(item) => {
              // 첫 layout 의 정면(스핀 전)은 결과가 아니다 — 멈춘 뒤부터 보여준다
              if (settled) setSelection({ source: shownItems, error, phase: 'settled', picked: item });
            }}
            onPicked={(item) => {
              setSelection({ source: shownItems, error, phase: 'settled', picked: item });
            }}
          />
          {state === 'idle' ? (
            side && (
              <div className="draw-result draw-result--waiting">
                <span className="draw-result-emblem" aria-hidden="true">
                  <Shuffle size={40} strokeWidth={1.5} />
                </span>
                <p>카드를 뽑으면 글이 여기에 나옵니다</p>
              </div>
            )
          ) : (
            <div className={`dsp-result${settled ? '' : ' dsp-result--pending'}`} role="status" aria-live="polite" aria-atomic="true">
              <span className="kh-mono dsp-pick-label">{settled ? '뽑힌 항목' : '뽑는 중'}</span>
              <b key={shown?.title ?? ''} className="dsp-pick-title">{shown?.title ?? '…'}</b>
              {shown?.meta && <span className="kh-mono dsp-pick-meta">{shown.meta}</span>}
              <div className="dsp-result-acts">
                <button
                  type="button"
                  className="draw-btn draw-btn--primary"
                  disabled={!settled || picked === null}
                  onClick={() => picked !== null && onGo(picked)}
                >
                  {goLabel}
                  <ArrowRight size={18} aria-hidden="true" />
                </button>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}

/**
 * 카드 뽑기 시트 — 버튼으로 여는 자리에서 쓴다. 열리자마자 한 번 돌려 하나를 뽑는다.
 * 모바일은 바텀시트, 데스크탑은 가운데 다이얼로그 (KhSheet 의 --dialog 변형).
 */
export default function PickSheet<T>({ onClose, ...core }: PickSheetProps<T>) {
  return (
    <KhSheet label={core.label} onClose={onClose} className="kh-sheet--dialog dsp-sheet draw-sheet draw-sheet--cards">
      <button type="button" className="draw-close" aria-label="닫기" onClick={onClose}>
        <X size={18} aria-hidden="true" />
      </button>
      <PickCore {...core} spinOnMount spinLabel="다시 뽑기" />
    </KhSheet>
  );
}

/**
 * 카드 뽑기 패널 — 화면에 판을 펼쳐 둔다. 버튼을 누르면 돈다.
 * 다른 뽑기 장치와 같은 순서로 쌓는다: 제목 → 카드 판 → 버튼.
 */
export function PickPanel<T>({ headline, spinLabel, ...core }: PickCoreProps<T> & { headline: string; spinLabel: string }) {
  return (
    <section className="draw-panel draw-panel--cards" aria-label={core.label}>
      <PickCore {...core} spinOnMount={false} spinLabel={spinLabel} headline={headline} side />
    </section>
  );
}
