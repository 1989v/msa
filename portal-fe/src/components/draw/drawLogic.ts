/**
 * 뽑기 장치들의 셈 — 화면 없이 돈다.
 *
 * 장치는 여기서 정한 결과를 그대로 그린다. 그리는 쪽이 결과를 따로 고르지 않으므로
 * 화면에 선 칸·떨어진 캡슐과 실제로 열리는 항목이 갈릴 수 없다.
 */

/** 0 이상 1 미만의 난수. 테스트가 정해진 값을 넣는다 */
export type Random = () => number;

export function shuffle<T>(items: readonly T[], random: Random = Math.random): T[] {
  const out = items.slice();
  for (let i = out.length - 1; i > 0; i -= 1) {
    const j = Math.floor(random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

/** 묶음 이름을 색 번호로 — 같은 지역·장르는 늘 같은 색을 받는다 */
export const TONE_COUNT = 6;

export function toneOf(group: string): number {
  let hash = 0;
  for (let i = 0; i < group.length; i += 1) hash = (hash * 31 + group.charCodeAt(i)) >>> 0;
  return hash % TONE_COUNT;
}

/* ─── 기계 — 캡슐·선물 상자 ───────────────────────────────────────────────
 * 칸마다 항목이 하나씩 들어 있고, 뽑으면 그 칸이 비고 남은 것에서 채운다.
 * 전부 한 번씩 나온 뒤에야 다시 섞어 채운다. */

export interface Machine<T> {
  all: readonly T[];
  slots: (T | null)[];
  rest: T[];
  /** 방금 나온 것 — 다시 채운 직후 바로 또 고르지 않는다 */
  last?: T;
}

export function loadMachine<T>(all: readonly T[], size: number, random: Random = Math.random, avoidFirst?: T): Machine<T> {
  const order = shuffle(all, random);
  // 다시 채운 직후 방금 나온 것이 또 맨 앞에 서지 않게 한 칸 민다
  if (order.length > 1 && avoidFirst !== undefined && order[0] === avoidFirst) {
    [order[0], order[1]] = [order[1], order[0]];
  }
  const slots: (T | null)[] = Array.from({ length: size }, (_, i) => (i < order.length ? order[i] : null));
  return { all, slots, rest: order.slice(size), last: avoidFirst };
}

export interface MachineDraw<T> {
  slot: number;
  item: T;
  /** 뽑힌 칸을 채운 다음 상태 */
  next: Machine<T>;
}

export function drawFromMachine<T>(machine: Machine<T>, random: Random = Math.random): MachineDraw<T> | null {
  const filled = machine.slots.flatMap((item, slot) => (item === null ? [] : [slot]));
  if (filled.length === 0) return null;
  // 방금 나온 것 말고 고를 것이 있으면 그것은 뺀다 — 전부 나와 다시 채운 직후에만 걸린다
  const fresh = filled.filter((index) => machine.slots[index] !== machine.last);
  const pickable = fresh.length > 0 ? fresh : filled;
  const slot = pickable[Math.floor(random() * pickable.length)];
  const item = machine.slots[slot] as T;
  const slots = machine.slots.slice();
  const rest = machine.rest.slice();
  slots[slot] = rest.length > 0 ? (rest.shift() as T) : null;
  const next = slots.every((value) => value === null)
    ? loadMachine(machine.all, machine.slots.length, random, item)
    : { all: machine.all, slots, rest, last: item };
  return { slot, item, next };
}

/* ─── 보드 — 주사위 여행 ──────────────────────────────────────────────────
 * 직사각형 판의 테두리를 돈다. 0번이 출발 칸이고 나머지 칸에 항목이 놓인다.
 * 출발 칸을 지날 때마다 판이 다음 묶음으로 바뀐다. */

export interface BoardShape {
  cols: number;
  rows: number;
}

/** 가로세로 다섯 칸 — 테두리 16칸(출발 1 + 15) */
export const SQUARE_BOARD: BoardShape = { cols: 5, rows: 5 };
/** 가로 여섯 · 세로 다섯 칸 — 테두리 18칸(출발 1 + 17). 시도 17곳이 한 바퀴에 다 놓인다 */
export const WIDE_BOARD: BoardShape = { cols: 6, rows: 5 };

export function boardCells(shape: BoardShape = SQUARE_BOARD): number {
  return 2 * (shape.cols + shape.rows) - 4;
}

export const BOARD_CELLS = boardCells(SQUARE_BOARD);
export const BOARD_PLACES = BOARD_CELLS - 1;

export interface BoardState {
  /** 0(출발) … 마지막 칸 */
  position: number;
  /** 출발 칸을 지난 횟수 — 칸에 놓이는 묶음을 정한다 */
  lap: number;
}

export const BOARD_START: BoardState = { position: 0, lap: 0 };

export function rollDie(random: Random = Math.random): number {
  return 1 + Math.floor(random() * 6);
}

/** 한 칸씩 지나는 자리를 순서대로 준다 — 마지막이 도착 칸 */
export function advance(state: BoardState, roll: number, shape: BoardShape = SQUARE_BOARD): BoardState[] {
  const cells = boardCells(shape);
  const steps: BoardState[] = [];
  let { position, lap } = state;
  for (let i = 0; i < roll; i += 1) {
    position = (position + 1) % cells;
    if (position === 0) lap += 1;
    steps.push({ position, lap });
  }
  return steps;
}

/**
 * 그 바퀴의 그 칸에 놓인 항목 번호. 출발 칸과 빈 목록은 null.
 *
 * 항목이 칸보다 적으면 보통은 돌려 채운다. `repeat` 를 끄면 남는 칸을 비워 둔다(null) —
 * 같은 항목이 한 판에 두 번 놓이면 그 항목만 걸릴 확률이 두 배가 된다.
 */
export function cellItemIndex(
  lap: number,
  position: number,
  poolSize: number,
  shape: BoardShape = SQUARE_BOARD,
  repeat = true,
): number | null {
  if (position === 0 || poolSize === 0) return null;
  const places = boardCells(shape) - 1;
  if (!repeat && poolSize <= places) return position - 1 < poolSize ? position - 1 : null;
  return (lap * places + position - 1) % poolSize;
}

/** 칸의 자리 — 왼쪽 아래가 출발, 아랫줄을 오른쪽으로 간 뒤 반시계 방향으로 돈다 */
export function cellCoord(position: number, shape: BoardShape = SQUARE_BOARD): { row: number; col: number } {
  const lastCol = shape.cols - 1;
  const lastRow = shape.rows - 1;
  if (position <= lastCol) return { row: lastRow, col: position };
  if (position <= lastCol + lastRow) return { row: lastRow - (position - lastCol), col: lastCol };
  if (position <= lastCol * 2 + lastRow) return { row: 0, col: lastCol - (position - lastCol - lastRow) };
  return { row: position - (lastCol * 2 + lastRow), col: 0 };
}
