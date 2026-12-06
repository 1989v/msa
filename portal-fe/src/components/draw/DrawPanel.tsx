import DrawCore, { type DrawCoreProps } from './DrawCore';

/**
 * 뽑기 패널 — 서비스 첫 화면에 장치를 펼쳐 둔다.
 * 넓은 화면에서는 장치와 결과가 나란히 서고, 좁은 화면에서는 번갈아 선다.
 */
export default function DrawPanel<T>({
  label,
  compact = false,
  autoFocus = false,
  ...core
}: DrawCoreProps<T> & {
  label: string;
  /** 낮은 띠로 그린다 — 장치와 버튼을 옆으로 놓고, 결과가 뜨면 장치 자리를 바꿔 쓴다. 목록 사이에 끼울 때 */
  compact?: boolean;
  /** 준비되면 뽑는 버튼에 포커스를 준다 — 앞 단계의 버튼을 눌러 넘어온 패널에서만 */
  autoFocus?: boolean;
}) {
  return (
    <section className={`draw-panel${compact ? ' draw-panel--compact' : ''}`} aria-label={label}>
      <DrawCore {...core} side={!compact} autoFocus={autoFocus} />
    </section>
  );
}
