import DrawCore, { type DrawCoreProps } from './DrawCore';

/**
 * 뽑기 패널 — 서비스 첫 화면에 장치를 펼쳐 둔다.
 * 넓은 화면에서는 장치와 결과가 나란히 서고, 좁은 화면에서는 번갈아 선다.
 */
export default function DrawPanel<T>({ label, ...core }: DrawCoreProps<T> & { label: string }) {
  return (
    <section className="draw-panel" aria-label={label}>
      <DrawCore {...core} side />
    </section>
  );
}
