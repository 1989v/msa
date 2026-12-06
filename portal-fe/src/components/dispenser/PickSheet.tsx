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
  const [picked, setPicked] = useState<T | null>(null);
  // 한 번도 안 돌림 → 도는 중 → 멈춤
  const [state, setState] = useState<'idle' | 'spinning' | 'settled'>(spinOnMount ? 'spinning' : 'idle');
  const settled = state === 'settled';
  const shown = picked ? describe(picked) : null;
  // 터치 기기는 40장까지 — 뽑기 후보도 그 안에서
  const shownItems = useShownItems(items ?? undefined);

  return (
    <div className={`draw-core draw-core--cards${side ? ' draw-core--side' : ''}`} data-view={settled ? 'result' : 'device'}>
      {error && <p className="kh-status kh-status-error">목록을 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.</p>}
      {!error && items === null && <div className="kh-skeleton dsp-skeleton" aria-label="불러오는 중" />}
      {!error && items !== null && items.length === 0 && (
        <p className="kh-status">지금은 뽑을 항목이 없습니다.</p>
      )}
      {!error && shownItems && shownItems.length > 0 && (
        <>
          <DispenserStage
            items={shownItems}
            render={render}
            minCards={minCards}
            skin={skin}
            tone="light"
            label={label}
            caption={caption}
            headline={headline}
            pickLabel={state === 'idle' ? spinLabel : settled ? '다시 뽑기' : '뽑는 중…'}
            spinOnMount={spinOnMount}
            onSpinStart={() => {
              setState('spinning');
              setPicked(null);
            }}
            onActivate={(item) => {
              // 일어난 카드를 누르는 것도 "가기" 다 — 멈춘 뒤에만
              if (settled) onGo(item);
            }}
            onChange={(item) => {
              // 첫 layout 의 정면(스핀 전)은 결과가 아니다 — 멈춘 뒤부터 보여준다
              if (settled) setPicked(item);
            }}
            onPicked={(item) => {
              setState('settled');
              setPicked(item);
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
            <div className={`dsp-result${settled ? '' : ' dsp-result--pending'}`} aria-live="polite">
              <span className="kh-mono dsp-pick-label">{settled ? '뽑힌 항목' : '뽑는 중'}</span>
              <b key={shown?.title ?? ''} className="dsp-pick-title">{shown?.title ?? '…'}</b>
              {shown?.meta && <span className="kh-mono dsp-pick-meta">{shown.meta}</span>}
              <div className="dsp-result-acts">
                <button
                  type="button"
                  className="draw-btn draw-btn--primary"
                  disabled={!settled || !picked}
                  onClick={() => picked && onGo(picked)}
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
