import { useEffect, useImperativeHandle, useRef, useState } from 'react';
import { drawFromMachine, loadMachine, type Machine } from './drawLogic';
import { DRAW_TEXT, motionScale, useTimers, type DrawDeviceProps } from './drawTypes';

const SHAKE_MS = 640;
const OPEN_MS = 560;
const HOLD_MS = 420;

type Phase = 'idle' | 'shaking' | 'opening';

/**
 * 선물 상자 — 흔들리다 뚜껑이 열리고 안에 든 것이 올라온다.
 *
 * 상자에는 섞어 둔 순서의 다음 항목이 들어 있다. 뚜껑이 열릴 때 올라오는 이름표와
 * 결과로 넘기는 항목이 같은 값이다.
 */
export default function GiftBoxDevice<T>({
  items,
  lang,
  random = Math.random,
  name,
  onStart,
  onResult,
  ref,
}: DrawDeviceProps<T>) {
  const L = DRAW_TEXT[lang].giftbox;
  const [phase, setPhase] = useState<Phase>('idle');
  const [picked, setPicked] = useState<T | null>(null);
  const after = useTimers();
  const machine = useRef<Machine<T> | null>(null);
  const loaded = useRef(items);
  const busy = useRef(false);
  if (machine.current === null) machine.current = loadMachine(items, 1, random);

  // 후보가 바뀌면 상자를 새로 채우고 열려 있던 것은 닫는다
  useEffect(() => {
    if (loaded.current === items) return;
    loaded.current = items;
    machine.current = loadMachine(items, 1, random);
    busy.current = false;
    setPhase('idle');
    setPicked(null);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [items]);

  const draw = () => {
    if (busy.current || !machine.current) return;
    const result = drawFromMachine(machine.current, random);
    if (!result) return;
    busy.current = true;
    machine.current = result.next;
    const scale = motionScale();
    onStart();
    setPicked(null);
    setPhase('shaking');
    after(SHAKE_MS * scale, () => {
      setPicked(result.item);
      setPhase('opening');
      after((OPEN_MS + HOLD_MS) * scale, () => {
        busy.current = false;
        setPhase('idle');
        setPicked(null);
        onResult(result.item, null);
      });
    });
  };

  useImperativeHandle(ref, () => ({ draw }));

  const working = phase !== 'idle';

  return (
    <>
      {/* 상자를 눌러도 열린다 — 키보드와 화면 낭독기는 아래 버튼을 쓴다 */}
      <div className="draw-gift" data-phase={phase} role="img" aria-label={L.label} onClick={draw}>
        <span className="draw-gift-glow" />
        {picked !== null && <span className="draw-gift-card">{name(picked)}</span>}
        <span className="draw-gift-lid">
          <span className="draw-gift-bow" />
        </span>
        <span className="draw-gift-body" />
      </div>
      <button type="button" className="draw-btn draw-btn--primary draw-cta" aria-disabled={working} onClick={draw}>
        {working ? L.busy : L.cta}
      </button>
    </>
  );
}
