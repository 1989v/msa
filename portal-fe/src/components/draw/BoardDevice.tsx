import { useImperativeHandle, useMemo, useRef, useState } from 'react';
import type { CSSProperties } from 'react';
import {
  BOARD_START,
  SQUARE_BOARD,
  TONE_COUNT,
  advance,
  boardCells,
  cellCoord,
  cellItemIndex,
  rollDie,
  shuffle,
  toneOf,
  type BoardShape,
  type BoardState,
} from './drawLogic';
import { DRAW_TEXT, motionScale, useTimers, type DrawDeviceProps } from './drawTypes';
import BalloonToken from './BalloonToken';
import { boardTree, bonusArt, startArt } from './boardArt';

const ROLL_MS = 720;
const HOP_MS = 210;
const LAND_MS = 520;

/** 굴리기 전에 보이는 면 */
const RESTING_FACE = 5;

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

export interface BoardOptions {
  /** 판의 모양 — 기본은 5×5(16칸) */
  shape?: BoardShape;
  /** 칸을 뒤집어 둔다 — 도착한 칸만 이름이 보인다. 무엇이 놓였는지 미리 보이지 않게 할 때 */
  faceDown?: boolean;
  /** 항목이 칸보다 적을 때 돌려 채울지 — 끄면 남는 칸은 「한 번 더」 칸이 된다. 기본은 돌려 채운다 */
  repeat?: boolean;
}

/**
 * 주사위 여행 보드 — 판의 테두리를 말(열기구)이 돈다.
 *
 * 굴리는 순간 눈과 도착 칸이 정해지고(drawLogic), 화면은 그 값을 따라 그린다.
 * 결과로 넘기는 것은 도착 칸에 그려져 있는 바로 그 항목이다.
 * 칸을 뒤집어 두어도(faceDown) 무엇이 어느 칸에 놓일지는 굴리기 전에 이미 정해져 있다 — 가려져 있을 뿐이다.
 * 후보(items)는 장치가 사는 동안 바뀌지 않는다 — 바뀌면 시트가 장치를 새로 세운다.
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
  shape = SQUARE_BOARD,
  faceDown = false,
  repeat = true,
}: DrawDeviceProps<T> & BoardOptions) {
  const L = DRAW_TEXT[lang].board;
  // 후보를 한 번 섞어 판에 놓는다 — 어느 칸에 무엇이 놓일지는 여기서 정해진다
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const pool = useMemo(() => shuffle(items, random), [items]);
  const [state, setState] = useState<BoardState>(BOARD_START);
  const [phase, setPhase] = useState<Phase>('idle');
  const [rolled, setRolled] = useState<number | null>(null);
  // 뒤집어 둔 판에서 한 번 도착해 앞면이 드러난 칸 — 「바퀴:칸」
  const [revealed, setRevealed] = useState<ReadonlySet<string>>(() => new Set());
  const after = useTimers();
  const position = useRef<BoardState>(BOARD_START);
  const busy = useRef(false);

  const draw = () => {
    if (busy.current || pool.length === 0) return;
    busy.current = true;
    const scale = motionScale();
    const value = rollDie(random);
    const steps = advance(position.current, value, shape);
    const end = steps[steps.length - 1];
    onStart();
    setRolled(null);
    setPhase('rolling');
    after(ROLL_MS * scale, () => {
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
        setRevealed((seen) => new Set(seen).add(`${end.lap}:${end.position}`));
        const index = cellItemIndex(end.lap, end.position, pool.length, shape, repeat);
        if (index !== null) onResult(pool[index], L.dice(value));
      });
    });
  };

  useImperativeHandle(ref, () => ({ draw }));

  const working = phase === 'rolling' || phase === 'moving';
  const here = cellItemIndex(state.lap, state.position, pool.length, shape, repeat);
  let message: string = L.hint;
  if (phase === 'rolling') message = L.busy;
  else if (phase === 'moving' && rolled !== null) message = L.moving(rolled);
  else if (phase === 'landed') message = here !== null ? L.arrived(name(pool[here])) : state.position === 0 ? L.onStart : L.onBonus;

  const token = cellCoord(state.position, shape);
  const cells = boardCells(shape);

  return (
    <>
      {/* 판은 뒤로 눕혀 그린다 — 바깥 틀이 눕힌 뒤의 높이만큼 자리를 잡는다 */}
      <div className="draw-board-scene" style={{ '--draw-cols': shape.cols, '--draw-rows': shape.rows } as CSSProperties}>
      <div className="draw-board" role="group" aria-label={L.label}>
        <span className="draw-board-trees" aria-hidden="true">
          {boardTree}
          {boardTree}
          {boardTree}
          {boardTree}
          {boardTree}
          {boardTree}
        </span>
        <ol className="draw-board-ring">
          {Array.from({ length: cells }, (_, cell) => {
            const { row, col } = cellCoord(cell, shape);
            const index = cellItemIndex(state.lap, cell, pool.length, shape, repeat);
            const item = index === null ? null : pool[index];
            const current = cell === state.position;
            const landed = current && phase === 'landed';
            // 뒤집어 둔 판에서는 도착한 적이 있는 칸만 앞면을 보인다
            const hidden = faceDown && item !== null && !revealed.has(`${state.lap}:${cell}`);
            return (
              <li
                key={cell}
                className={`draw-cell${cell === 0 ? ' draw-cell--start' : ''}${item === null && cell !== 0 ? ' draw-cell--bonus' : ''}${hidden ? ' draw-cell--hidden' : ''}${landed ? ' is-landed' : ''}`}
                style={{ gridRow: row + 1, gridColumn: col + 1 }}
                aria-current={current ? 'true' : undefined}
                data-tone={item === null ? undefined : hidden ? cell % TONE_COUNT : toneOf(group(item))}
              >
                {item === null ? (
                  <>
                    <span className="draw-cell-art" aria-hidden="true">{cell === 0 ? startArt : bonusArt}</span>
                    <span className="draw-cell-plate">
                      <span className="draw-cell-name">{cell === 0 ? L.start : L.bonus}</span>
                    </span>
                  </>
                ) : hidden ? (
                  <span className="draw-cell-mark" aria-label={L.hidden}>?</span>
                ) : (
                  <>
                    {icon && <span className="draw-cell-art" aria-hidden="true">{icon(item)}</span>}
                    <span className="draw-cell-plate">
                      <span className="draw-cell-name">{name(item)}</span>
                    </span>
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
            data-face={rolled ?? RESTING_FACE}
            onClick={draw}
          >
            <span className="draw-die-cube" aria-hidden="true">
              {[1, 2, 3, 4, 5, 6].map((value) => (
                <span key={value} className="draw-die-face" data-value={value}>
                  {Array.from({ length: 9 }, (_, i) => (
                    <i key={i} className={PIPS[value].includes(i) ? 'is-pip' : undefined} />
                  ))}
                </span>
              ))}
            </span>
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
          <span key={state.position} className="draw-token-pawn">
            <BalloonToken />
          </span>
        </span>
      </div>
      </div>
      <button type="button" className="draw-btn draw-btn--primary draw-cta" aria-disabled={working} onClick={draw}>
        {working ? L.busy : L.cta}
      </button>
    </>
  );
}
