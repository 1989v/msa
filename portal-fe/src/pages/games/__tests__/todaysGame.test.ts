import { expect, it } from 'vitest';
import { todaysGame } from '../todaysGame';

const games = ['delta', 'alpha', 'echo', 'bravo', 'charlie'].map((slug) => ({ slug }));
const at = (iso: string) => new Date(iso);

it('게임이 없으면 고르지 않는다', () => {
  expect(todaysGame([], at('2026-12-10T03:00:00Z'))).toBeNull();
});

it('같은 한국 날짜에는 받은 순서가 달라도 같은 게임이다', () => {
  const noon = todaysGame(games, at('2026-12-10T03:00:00Z'));
  expect(noon?.slug).toBe('delta');
  expect(todaysGame([...games].reverse(), at('2026-12-10T03:00:00Z'))).toBe(noon);
  // 한국 시간 0시 0분과 23시 59분
  expect(todaysGame(games, at('2026-12-09T15:00:00Z'))).toBe(noon);
  expect(todaysGame(games, at('2026-12-10T14:59:59Z'))).toBe(noon);
});

it('한국 시간 자정에 다른 게임으로 바뀐다', () => {
  expect(todaysGame(games, at('2026-12-10T14:59:59Z'))?.slug).toBe('delta');
  expect(todaysGame(games, at('2026-12-10T15:00:00Z'))?.slug).toBe('charlie');
});

it('게임 수만큼 날이 지나면 모든 게임이 한 번씩 나온다', () => {
  const days = Array.from({ length: games.length }, (_, i) => todaysGame(games, new Date(Date.UTC(2026, 11, 10 + i, 3)))!.slug);
  expect(new Set(days).size).toBe(games.length);
  for (let i = 1; i < days.length; i += 1) expect(days[i]).not.toBe(days[i - 1]);
});
