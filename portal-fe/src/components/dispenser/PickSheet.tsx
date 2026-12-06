import { useState } from 'react';
import { ArrowRight, X } from 'lucide-react';
import KhSheet from '../shell/KhSheet';
import DispenserStage, { type DispenserSkin } from './DispenserStage';
import { useShownItems } from './useDispenser';
import './dispenser.css';
import '../draw/draw.css';

export interface PickSheetProps<T> {
  label: string;
  /** null 이면 아직 불러오는 중 */
  items: T[] | null;
  error?: boolean;
  render: (item: T, index: number) => string;
  describe: (item: T) => { title: string; meta: string };
  caption: [string, string];
  goLabel: string;
  onGo: (item: T) => void;
  onClose: () => void;
  minCards?: number;
  skin?: DispenserSkin;
}

/**
 * 카드 뽑기 시트 — 지금 건 필터의 결과를 카드로 세우고, 열리자마자 한 번 돌려 하나를 뽑는다. 블로그가 쓴다.
 * 모바일은 바텀시트, 데스크탑은 가운데 다이얼로그 (KhSheet 의 --dialog 변형). 틀과 버튼은 다른 뽑기 시트(DrawSheet)와 같다.
 * 뽑힌 것은 판 바로 아래에 온다 — 결과가 버튼 옆에 있어야 눌러 본 보람이 있다.
 */
export default function PickSheet<T>({
  label,
  items,
  error = false,
  render,
  describe,
  caption,
  goLabel,
  onGo,
  onClose,
  minCards = 24,
  skin = 'hanji',
}: PickSheetProps<T>) {
  const [picked, setPicked] = useState<T | null>(null);
  const [settled, setSettled] = useState(false);
  const shown = picked ? describe(picked) : null;
  // 터치 기기는 40장까지 — 뽑기 후보도 그 안에서
  const shownItems = useShownItems(items ?? undefined);

  return (
    <KhSheet label={label} onClose={onClose} className="kh-sheet--dialog dsp-sheet draw-sheet draw-sheet--cards">
      <button type="button" className="draw-close" aria-label="닫기" onClick={onClose}>
        <X size={18} aria-hidden="true" />
      </button>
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
            label={label}
            caption={caption}
            pickLabel={settled ? '다시 뽑기' : '뽑는 중…'}
            spinOnMount
            onSpinStart={() => {
              setSettled(false);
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
              setSettled(true);
              setPicked(item);
            }}
          />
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
        </>
      )}
    </KhSheet>
  );
}
