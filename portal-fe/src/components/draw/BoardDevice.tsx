import { useEffect, useImperativeHandle, useMemo, useRef, useState } from 'react';
import {
  BOARD_CELLS,
  BOARD_START,
  advance,
  cellCoord,
  cellItemIndex,
  rollDie,
  shuffle,
  toneOf,
  type BoardState,
} from './drawLogic';
import { DRAW_TEXT, motionScale, useTimers, type DrawDeviceProps } from './drawTypes';

const ROLL_MS = 720;
const FLICK_MS = 90;
const HOP_MS = 210;
const LAND_MS = 520;

/** 주사위 면 — 3×3 칸 가운데 눈이 찍히는 자리 */
const PIPS: Record<number, number[]> = {
  1: [4],
  2: [0, 8],
  3: [0, 4, 8],
  4: [0, 2, 6, 8],
  5: [0, 2, 4, 6, 8],
  6: [0, 2, 3, 5, 6, 8],
};

type Phase = 'idle' | 'rolling' | 'moving' | 'landed';

/**
 * 주사위 여행 보드 — 테두리 16칸을 말이 돈다.
 *
 * 굴리는 순간 눈과 도착 칸이 정해지고(drawLogic), 화면은 그 값을 따라 그린다.
 * 결과로 넘기는 것은 도착 칸에 그려져 있는 바로 그 항목이다.
 */
export default function BoardDevice<T>({
  items,
  lang,
  random = Math.random,
  name,
  group,
  icon,
  onStart,
  onResult,
  ref,
}: DrawDeviceProps<T>) {
  const L = DRAW_TEXT[lang].board;
  // 후보를 한 번 섞어 판에 놓는다 — 어느 칸에 무엇이 놓일지는 여기서 정해진다
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const pool = useMemo(() => shuffle(items, random), [items]);
  const [state, setState] = useState<BoardState>(BOARD_START);
  const [phase, setPhase] = useState<Phase>('idle');
  const [face, setFace] = useState(1);
  const [rolled, setRolled] = useState<number | null>(null);
  const after = useTimers();
  const position = useRef<BoardState>(BOARD_START);
  const busy = useRef(false);

  // 후보가 바뀌면 새 판이다 — 말을 출발 칸으로 돌린다
  useEffect(() => {
    position.current = BOARD_START;
    busy.current = false;
    setState(BOARD_START);
    setPhase('idle');
    setRolled(null);
  }, [pool]);

  const draw = () => {
    if (busy.current || pool.length === 0) return;
    busy.current = true;
    const scale = motionScale();
    const value = rollDie(random);
    const steps = advance(position.current, value);
    const end = steps[steps.length - 1];
    onStart();
    setRolled(null);
    setPhase('rolling');
    for (let i = 1; i * FLICK_MS < ROLL_MS * scale; i += 1) {
      after(i * FLICK_MS, () => setFace((i % 6) + 1));
    }
    after(ROLL_MS * scale, () => {
      setFace(value);
      setRolled(value);
      setPhase('moving');
      steps.forEach((step, i) => {
        after(HOP_MS * scale * (i + 1), () => {
          position.current = step;
          setState(step);
        });
      });
      after(HOP_MS * scale * steps.length + LAND_MS * scale, () => {
        busy.current = false;
        setPhase('landed');
        const index = cellItemIndex(end.lap, end.position, pool.length);
        if (index !== null) onResult(pool[index], L.dice(value));
      });
    });
  };

  useImperativeHandle(ref, () => ({ draw }));

  const working = phase === 'rolling' || phase === 'moving';
  const here = cellItemIndex(state.lap, state.position, pool.length);
  let message: string = L.hint;
  if (phase === 'rolling') message = L.busy;
  else if (phase === 'moving' && rolled !== null) message = L.moving(rolled);
  else if (phase === 'landed') message = here === null ? L.onStart : L.arrived(name(pool[here]));

  const token = cellCoord(state.position);

  return (
    <>
      <div className="draw-board" role="group" aria-label={L.label}>
        <ol className="draw-board-ring">
          {Array.from({ length: BOARD_CELLS }, (_, cell) => {
            const { row, col } = cellCoord(cell);
            const index = cellItemIndex(state.lap, cell, pool.length);
            const item = index === null ? null : pool[index];
            const current = cell === state.position;
            return (
              <li
                key={cell}
                className={`draw-cell${item === null ? ' draw-cell--start' : ''}${current && phase === 'landed' ? ' is-landed' : ''}`}
                style={{ gridRow: row + 1, gridColumn: col + 1 }}
                aria-current={current ? 'true' : undefined}
                data-tone={item === null ? undefined : toneOf(group(item))}
              >
                {item === null ? (
                  <span className="draw-cell-name">{L.start}</span>
                ) : (
                  <>
                    <span className="draw-cell-band" aria-hidden="true" />
                    {icon && <span className="draw-cell-icon" aria-hidden="true">{icon(item)}</span>}
                    <span className="draw-cell-name">{name(item)}</span>
                  </>
                )}
              </li>
            );
          })}
        </ol>
        <div className="draw-board-center">
          {/* 눌러도 굴러간다 — 키보드와 화면 낭독기는 아래 버튼을 쓴다 */}
          <span
            className={`draw-die${phase === 'rolling' ? ' is-rolling' : ''}`}
            role="img"
            aria-label={rolled === null ? L.dieIdle : L.dice(rolled)}
            onClick={draw}
          >
            {Array.from({ length: 9 }, (_, i) => (
              <i key={i} className={PIPS[face].includes(i) ? 'is-pip' : undefined} />
            ))}
          </span>
          <p className="draw-board-message" aria-live="polite">{message}</p>
        </div>
        <span
          className="draw-token"
          aria-hidden="true"
          style={{
            transform: `translate(calc(${token.col} * (100% + var(--draw-gap))), calc(${token.row} * (100% + var(--draw-gap))))`,
          }}
        >
          <svg key={state.position} className="draw-token-pawn" viewBox="0 0 24 24" focusable="false">
            <circle cx="12" cy="7" r="4.2" />
            <path d="M6.5 21c0-5 2.2-8.4 5.5-8.4s5.5 3.4 5.5 8.4z" />
          </svg>
        </span>
      </div>
      <button type="button" className="draw-btn draw-btn--primary draw-cta" aria-disabled={working} onClick={draw}>
        {working ? L.busy : L.cta}
      </button>
    </>
  );
}
