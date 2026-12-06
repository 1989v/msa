import { useEffect, useImperativeHandle, useRef, useState } from 'react';
import { Sparkles } from 'lucide-react';
import { drawFromMachine, loadMachine, toneOf, type Machine } from './drawLogic';
import { DRAW_TEXT, motionScale, useTimers, type DrawDeviceProps } from './drawTypes';

const TURN_MS = 900;
const DROP_MS = 460;
const OPEN_MS = 420;

/** 기계 안 캡슐이 놓이는 자리(통 지름 기준 %)와 기울기 — 아래부터 쌓인다 */
const SLOTS: ReadonlyArray<{ x: number; y: number; r: number }> = [
  { x: 24, y: 72, r: -18 },
  { x: 43, y: 78, r: 24 },
  { x: 62, y: 78, r: -30 },
  { x: 79, y: 71, r: 12 },
  { x: 31, y: 55, r: 40 },
  { x: 51, y: 59, r: -8 },
  { x: 71, y: 54, r: 28 },
  { x: 41, y: 39, r: -36 },
  { x: 62, y: 38, r: 16 },
];

type Phase = 'idle' | 'turning' | 'dropping' | 'opening';

/**
 * 캡슐 기계 — 통에 든 캡슐 하나가 나와 열린다.
 *
 * 통에 보이는 캡슐 하나하나가 실제 항목이다. 손잡이를 돌리면 그중 하나가 정해지고,
 * 통에서 사라진 그 캡슐이 아래로 나와 열린다.
 */
export default function CapsuleDevice<T>({
  items,
  lang,
  random = Math.random,
  group,
  onStart,
  onResult,
  ref,
}: DrawDeviceProps<T>) {
  const L = DRAW_TEXT[lang].capsule;
  const [machine, setMachine] = useState<Machine<T>>(() => loadMachine(items, SLOTS.length, random));
  const [phase, setPhase] = useState<Phase>('idle');
  const [picked, setPicked] = useState<{ slot: number; item: T } | null>(null);
  const after = useTimers();
  const current = useRef(machine);
  const busy = useRef(false);
  const loaded = useRef(items);

  // 후보가 바뀌면 기계를 새로 채운다
  useEffect(() => {
    if (loaded.current === items) return;
    loaded.current = items;
    const next = loadMachine(items, SLOTS.length, random);
    current.current = next;
    busy.current = false;
    setMachine(next);
    setPhase('idle');
    setPicked(null);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [items]);

  const draw = () => {
    if (busy.current) return;
    const result = drawFromMachine(current.current, random);
    if (!result) return;
    busy.current = true;
    const scale = motionScale();
    onStart();
    setPicked(null);
    setPhase('turning');
    after(TURN_MS * scale, () => {
      setPicked({ slot: result.slot, item: result.item });
      setPhase('dropping');
      after(DROP_MS * scale, () => {
        setPhase('opening');
        after(OPEN_MS * scale, () => {
          busy.current = false;
          current.current = result.next;
          setMachine(result.next);
          setPhase('idle');
          setPicked(null);
          onResult(result.item, null);
        });
      });
    });
  };

  useImperativeHandle(ref, () => ({ draw }));

  const working = phase !== 'idle';

  return (
    <>
      <div className="draw-gacha" data-phase={phase} role="img" aria-label={L.label}>
        <div className="draw-gacha-dome">
          {machine.slots.map((item, slot) =>
            item === null ? null : (
              <span
                key={slot}
                className={`draw-capsule${picked?.slot === slot ? ' is-picked' : ''}`}
                data-tone={toneOf(group(item))}
                style={{ left: `${SLOTS[slot].x}%`, top: `${SLOTS[slot].y}%`, rotate: `${SLOTS[slot].r}deg`, animationDelay: `${slot * 40}ms` }}
              />
            ),
          )}
        </div>
        <div className="draw-gacha-base">
          {/* 눌러도 뽑힌다 — 키보드와 화면 낭독기는 아래 버튼을 쓴다 */}
          <span className="draw-gacha-knob" onClick={draw} />
          <span className="draw-gacha-chute">
            {picked && (
              <span className={`draw-capsule-out${phase === 'opening' ? ' is-open' : ''}`} data-tone={toneOf(group(picked.item))}>
                <i className="draw-capsule-top" />
                <Sparkles className="draw-capsule-spark" size={18} aria-hidden="true" />
                <i className="draw-capsule-bottom" />
              </span>
            )}
          </span>
        </div>
      </div>
      <button type="button" className="draw-btn draw-btn--primary draw-cta" aria-disabled={working} onClick={draw}>
        {working ? L.busy : L.cta}
      </button>
    </>
  );
}
