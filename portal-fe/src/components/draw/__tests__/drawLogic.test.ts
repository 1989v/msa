import { describe, expect, it } from 'vitest';
import {
  BOARD_CELLS,
  BOARD_PLACES,
  BOARD_START,
  WIDE_BOARD,
  advance,
  boardCells,
  cellCoord,
  cellItemIndex,
  drawFromMachine,
  loadMachine,
  rollDie,
  shuffle,
  toneOf,
  TONE_COUNT,
} from '../drawLogic';

/** 정해진 값을 차례로 돌려주는 난수 */
const sequence = (...values: number[]) => {
  let i = 0;
  return () => values[i++ % values.length];
};

describe('shuffle', () => {
  it('항목을 잃거나 늘리지 않는다', () => {
    const items = Array.from({ length: 40 }, (_, i) => i);
    const out = shuffle(items);
    expect(out).toHaveLength(40);
    expect([...out].sort((a, b) => a - b)).toEqual(items);
    expect(items[0]).toBe(0);
  });
});

describe('toneOf', () => {
  it('같은 이름은 같은 색 번호를 받는다', () => {
    expect(toneOf('종로구')).toBe(toneOf('종로구'));
    expect(toneOf('종로구')).toBeLessThan(TONE_COUNT);
    expect(toneOf('')).toBe(0);
  });
});

describe('기계', () => {
  it('전부 한 번씩 나온 뒤에야 같은 것이 다시 나온다', () => {
    const items = ['가', '나', '다', '라', '마', '바', '사'];
    let machine = loadMachine(items, 3);
    const seen: string[] = [];
    for (let i = 0; i < items.length; i += 1) {
      const draw = drawFromMachine(machine)!;
      // 뽑힌 것은 뽑기 직전에 그 칸에 들어 있던 것이다
      expect(machine.slots[draw.slot]).toBe(draw.item);
      seen.push(draw.item);
      machine = draw.next;
    }
    expect([...seen].sort()).toEqual([...items].sort());
    // 다 나오면 다시 채워진다
    expect(machine.slots.filter((s) => s !== null)).toHaveLength(3);
  });

  it('다시 채운 직후 방금 나온 것이 바로 또 나오지 않는다 (칸이 하나일 때)', () => {
    const items = ['가', '나', '다'];
    let machine = loadMachine(items, 1);
    let previous: string | null = null;
    for (let i = 0; i < 30; i += 1) {
      const draw = drawFromMachine(machine)!;
      expect(draw.item).not.toBe(previous);
      previous = draw.item;
      machine = draw.next;
    }
  });

  it('칸이 여럿이어도 방금 나온 것이 바로 또 나오지 않는다 (후보가 칸보다 적을 때)', () => {
    const items = ['가', '나', '다'];
    let machine = loadMachine(items, 9);
    let previous: string | null = null;
    for (let i = 0; i < 90; i += 1) {
      const draw = drawFromMachine(machine)!;
      expect(draw.item).not.toBe(previous);
      previous = draw.item;
      machine = draw.next;
    }
  });

  it('하나뿐이면 그것이 계속 나온다', () => {
    let machine = loadMachine(['하나'], 4);
    for (let i = 0; i < 3; i += 1) {
      const draw = drawFromMachine(machine)!;
      expect(draw.item).toBe('하나');
      machine = draw.next;
    }
  });

  it('비어 있으면 뽑지 않는다', () => {
    expect(drawFromMachine(loadMachine<string>([], 3))).toBeNull();
  });
});

describe('보드', () => {
  it('주사위는 1부터 6까지 나온다', () => {
    expect(rollDie(() => 0)).toBe(1);
    expect(rollDie(() => 0.5)).toBe(4);
    expect(rollDie(() => 0.999)).toBe(6);
  });

  it('주사위 눈만큼 한 칸씩 간다', () => {
    const steps = advance(BOARD_START, 4);
    expect(steps.map((s) => s.position)).toEqual([1, 2, 3, 4]);
    expect(steps.at(-1)).toEqual({ position: 4, lap: 0 });
  });

  it('출발 칸을 지나면 바퀴 수가 오른다', () => {
    const steps = advance({ position: 14, lap: 0 }, 5);
    expect(steps.map((s) => s.position)).toEqual([15, 0, 1, 2, 3]);
    expect(steps.map((s) => s.lap)).toEqual([0, 1, 1, 1, 1]);
  });

  it('출발 칸에는 항목이 없고, 다른 칸은 바퀴마다 다음 묶음을 받는다', () => {
    expect(cellItemIndex(0, 0, 60)).toBeNull();
    expect(cellItemIndex(0, 1, 60)).toBe(0);
    expect(cellItemIndex(0, 15, 60)).toBe(14);
    expect(cellItemIndex(1, 1, 60)).toBe(BOARD_PLACES);
    // 후보가 칸보다 적으면 돌려 채운다
    expect(cellItemIndex(0, 5, 4)).toBe(0);
    expect(cellItemIndex(0, 3, 0)).toBeNull();
  });

  it('16칸이 테두리를 한 바퀴 돌고 겹치지 않는다', () => {
    const coords = Array.from({ length: BOARD_CELLS }, (_, p) => cellCoord(p));
    expect(coords[0]).toEqual({ row: 4, col: 0 });
    expect(coords[4]).toEqual({ row: 4, col: 4 });
    expect(coords[8]).toEqual({ row: 0, col: 4 });
    expect(coords[12]).toEqual({ row: 0, col: 0 });
    expect(coords[15]).toEqual({ row: 3, col: 0 });
    expect(new Set(coords.map((c) => `${c.row}:${c.col}`)).size).toBe(BOARD_CELLS);
    // 이웃한 칸은 한 칸 거리다
    for (let p = 0; p < BOARD_CELLS; p += 1) {
      const a = coords[p];
      const b = coords[(p + 1) % BOARD_CELLS];
      expect(Math.abs(a.row - b.row) + Math.abs(a.col - b.col)).toBe(1);
    }
    // 테두리만 쓴다
    expect(coords.every((c) => c.row === 0 || c.row === 4 || c.col === 0 || c.col === 4)).toBe(true);
  });

  it('넓은 판(6×5)은 18칸이 테두리를 한 바퀴 돌고, 한 바퀴에 17곳이 놓인다', () => {
    expect(boardCells(WIDE_BOARD)).toBe(18);
    const coords = Array.from({ length: 18 }, (_, p) => cellCoord(p, WIDE_BOARD));
    expect(coords[0]).toEqual({ row: 4, col: 0 });
    expect(coords[5]).toEqual({ row: 4, col: 5 });
    expect(coords[9]).toEqual({ row: 0, col: 5 });
    expect(coords[14]).toEqual({ row: 0, col: 0 });
    expect(coords[17]).toEqual({ row: 3, col: 0 });
    expect(new Set(coords.map((c) => `${c.row}:${c.col}`)).size).toBe(18);
    for (let p = 0; p < 18; p += 1) {
      const a = coords[p];
      const b = coords[(p + 1) % 18];
      expect(Math.abs(a.row - b.row) + Math.abs(a.col - b.col)).toBe(1);
    }
    // 17곳이면 출발 칸을 뺀 열일곱 칸에 한 번씩 놓인다
    const placed = Array.from({ length: 17 }, (_, i) => cellItemIndex(0, i + 1, 17, WIDE_BOARD));
    expect(new Set(placed).size).toBe(17);
    expect(advance({ position: 16, lap: 0 }, 3, WIDE_BOARD).map((s) => [s.position, s.lap])).toEqual([[17, 0], [0, 1], [1, 1]]);
  });

  it('정해진 눈으로 굴리면 도착 칸의 항목이 정해진다', () => {
    const random = sequence(0.5);
    const roll = rollDie(random);
    const end = advance(BOARD_START, roll).at(-1)!;
    expect(end.position).toBe(4);
    expect(cellItemIndex(end.lap, end.position, 60)).toBe(3);
  });
});

describe('남는 칸', () => {
  it('돌려 채우지 않으면 항목이 놓이지 않은 칸은 비워 둔다', () => {
    // 6×5 판의 17칸에 16곳 — 마지막 한 칸이 남는다
    const placed = Array.from({ length: 17 }, (_, i) => cellItemIndex(0, i + 1, 16, WIDE_BOARD, false));
    expect(placed.slice(0, 16)).toEqual(Array.from({ length: 16 }, (_, i) => i));
    expect(placed[16]).toBeNull();
    // 바퀴가 바뀌어도 같은 자리에 같은 곳이 놓인다
    expect(cellItemIndex(3, 5, 16, WIDE_BOARD, false)).toBe(4);
    // 돌려 채우면 한 곳이 두 번 놓인다
    expect(cellItemIndex(0, 17, 16, WIDE_BOARD)).toBe(0);
  });
});
