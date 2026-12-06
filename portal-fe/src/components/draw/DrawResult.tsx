import { useEffect, useRef, useState, type ReactNode } from 'react';
import { ArrowRight, RotateCw } from 'lucide-react';
import type { DrawCard } from './drawTypes';

/**
 * 뽑힌 한 건 — 그림, 이름, 가는 버튼 순서로 선다.
 * 나타나면 이름이 포커스를 받는다 — 장치의 버튼이 화면에서 빠지면서 포커스가 갈 곳을 잃기 때문이다.
 * 가는 버튼에 두지 않는 이유: 굴리는 동안 Enter 나 Space 를 여러 번 누르면 결과를 보기도 전에 이동한다.
 */
export default function DrawResult({
  card,
  note,
  emblem,
  goLabel,
  againLabel,
  onGo,
  onAgain,
  aside,
  footer,
}: {
  card: DrawCard;
  /** 어떻게 뽑혔는지 한마디 — 보드는 주사위 눈 */
  note: string | null;
  /** 그림이 없는 항목의 그림 자리에 서는 아이콘 */
  emblem: ReactNode;
  goLabel: string;
  againLabel: string;
  onGo: () => void;
  onAgain: () => void;
  /** 이름 옆 — 찜 버튼 */
  aside?: ReactNode;
  /** 버튼 아래 — 앞 단계로 돌아가는 버튼 */
  footer?: ReactNode;
}) {
  const title = useRef<HTMLHeadingElement>(null);
  // 그림 주소가 있어도 못 불러올 수 있다 — 깨진 그림 대신 아이콘을 세운다
  const [broken, setBroken] = useState<string | null>(null);
  const image = card.image && card.image !== broken ? card.image : null;
  useEffect(() => {
    title.current?.focus({ preventScroll: true });
  }, []);

  return (
    <div className="draw-result">
      <div className={`draw-result-photo${image ? '' : ' draw-result-photo--empty'}`}>
        {image ? (
          <img src={image} alt="" decoding="async" onError={() => setBroken(image)} />
        ) : (
          <span className="draw-result-emblem" aria-hidden="true">{emblem}</span>
        )}
        {card.badge && <span className="draw-pill draw-result-badge">{card.badge}</span>}
      </div>
      <div className="draw-result-body" aria-live="polite">
        {note && <span className="kh-mono draw-result-note">{note}</span>}
        <div className="draw-result-head">
          <h3 ref={title} tabIndex={-1} className="draw-result-title">{card.title}</h3>
          {aside}
        </div>
        {card.meta && <p className="draw-result-meta">{card.meta}</p>}
        {card.summary && <p className="draw-result-summary">{card.summary}</p>}
      </div>
      <div className="draw-result-acts">
        <button type="button" className="draw-btn draw-btn--primary" onClick={onGo}>
          {goLabel}
          <ArrowRight size={18} aria-hidden="true" />
        </button>
        <button type="button" className="draw-btn" onClick={onAgain}>
          <RotateCw size={16} aria-hidden="true" />
          {againLabel}
        </button>
      </div>
      {footer}
    </div>
  );
}
