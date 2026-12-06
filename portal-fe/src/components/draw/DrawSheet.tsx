import { X } from 'lucide-react';
import KhSheet from '../shell/KhSheet';
import DrawCore, { type DrawCoreProps } from './DrawCore';
import { DRAW_TEXT } from './drawTypes';

export type { DrawDevice } from './DrawCore';

export interface DrawSheetProps<T> extends DrawCoreProps<T> {
  label: string;
  onClose: () => void;
}

/**
 * 뽑기 시트 — 버튼으로 여는 자리(메인의 뽑기 카드)에서 쓴다.
 * 모바일은 바텀시트, 데스크탑은 가운데 다이얼로그다. 뽑기의 본체는 DrawCore 가 갖는다.
 */
export default function DrawSheet<T>({ label, onClose, ...core }: DrawSheetProps<T>) {
  const L = DRAW_TEXT[core.lang ?? 'ko'];
  return (
    <KhSheet label={label} onClose={onClose} className="kh-sheet--dialog draw-sheet">
      <button type="button" className="draw-close" aria-label={L.close} onClick={onClose}>
        <X size={18} aria-hidden="true" />
      </button>
      <DrawCore {...core} autoFocus />
    </KhSheet>
  );
}
