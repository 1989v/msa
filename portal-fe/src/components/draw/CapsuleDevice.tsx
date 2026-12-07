import { useImperativeHandle, useRef, useState } from 'react';
import { Sparkles } from 'lucide-react';
import { drawFromMachine, loadMachine, toneOf, type Machine } from './drawLogic';
import { DRAW_TEXT, motionScale, useTimers, type DrawDeviceProps } from './drawTypes';
import machineArt from '../../assets/art/game/gumball.webp';

const TURN_MS = 900;
const DROP_MS = 460;
const OPEN_MS = 420;

/** 기계에 한 번에 담는 수 — 다 나오면 남은 것으로 다시 채운다 */
const CAPACITY = 9;

type Phase = 'idle' | 'turning' | 'dropping' | 'opening';

/**
 * 캡슐 기계 — 기계가 흔들리고 캡슐 하나가 아래로 나와 열린다.
 *
 * 기계는 그림 한 장이고, 그림 속 손잡이 자리를 눌러도 뽑힌다. 나온 캡슐의 색은 그 항목의 묶음(장르) 색이다.
 * 한 번 나온 것은 담아 둔 것이 다 나올 때까지 다시 나오지 않는다.
 * 후보(items)는 장치가 사는 동안 바뀌지 않는다 — 바뀌면 시트가 장치를 새로 세운다.
 */
export default function CapsuleDevice<T>({
  items,
  lang,
  random = Math.random,
  group,
  cta,
  onStart,
  onResult,
  ref,
}: DrawDeviceProps<T>) {
  const L = DRAW_TEXT[lang].capsule;
  const [phase, setPhase] = useState<Phase>('idle');
  const [picked, setPicked] = useState<T | null>(null);
  const after = useTimers();
  // 기계에 담긴 것 — 처음 한 번 채우고, 뽑을 때마다 ref 로 이어 간다(화면에 그리지 않는다)
  const [loaded] = useState<Machine<T>>(() => loadMachine(items, CAPACITY, random));
  const machine = useRef(loaded);
  const busy = useRef(false);

  const draw = () => {
    if (busy.current) return;
    const result = drawFromMachine(machine.current, random);
    if (!result) return;
    busy.current = true;
    const scale = motionScale();
    onStart();
    setPicked(null);
    setPhase('turning');
    after(TURN_MS * scale, () => {
      setPicked(result.item);
      setPhase('dropping');
      after(DROP_MS * scale, () => {
        setPhase('opening');
        after(OPEN_MS * scale, () => {
          busy.current = false;
          machine.current = result.next;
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
        <span className="draw-gacha-body">
          <img className="draw-gacha-art" src={machineArt} alt="" width={558} height={708} decoding="async" />
          {/* 눌러도 뽑힌다 — 키보드와 화면 낭독기는 아래 버튼을 쓴다 */}
          <span className="draw-gacha-knob" onClick={draw} />
        </span>
        <span className="draw-gacha-chute">
          {picked !== null && (
            <span className={`draw-capsule-out${phase === 'opening' ? ' is-open' : ''}`} data-tone={toneOf(group(picked))}>
              <i className="draw-capsule-top" />
              <Sparkles className="draw-capsule-spark" size={18} aria-hidden="true" />
              <i className="draw-capsule-bottom" />
            </span>
          )}
        </span>
      </div>
      <button type="button" className="draw-btn draw-btn--primary draw-cta" aria-disabled={working} onClick={draw}>
        {working ? L.busy : (cta ?? L.cta)}
      </button>
    </>
  );
}
