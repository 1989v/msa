import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { readRecentPlays, recordRecentPlay } from '../recentPlays';

const game = (slug: string) => ({ slug, title: slug.toUpperCase(), titleEn: null, thumbnailUrl: `/games/${slug}/cover.jpg` });

beforeEach(() => localStorage.clear());

it('방금 한 게임이 맨 앞에 오고, 같은 게임은 한 번만 남는다', () => {
  recordRecentPlay(game('a'), 1);
  recordRecentPlay(game('b'), 2);
  recordRecentPlay(game('a'), 3);
  expect(readRecentPlays().map((p) => [p.slug, p.playedAt])).toEqual([['a', 3], ['b', 2]]);
});

it('열두 개까지만 남기고 오래된 것부터 밀어낸다', () => {
  for (let i = 0; i < 15; i++) recordRecentPlay(game(`g${i}`), i);
  const slugs = readRecentPlays().map((p) => p.slug);
  expect(slugs).toHaveLength(12);
  expect(slugs[0]).toBe('g14');
  expect(slugs).not.toContain('g2');
});

it('저장된 값이 깨져 있으면 빈 목록으로 읽고, 모양이 다른 항목은 버린다', () => {
  localStorage.setItem('game_recent', '{not json');
  expect(readRecentPlays()).toEqual([]);
  localStorage.setItem('game_recent', JSON.stringify([{ slug: 'ok', title: 'OK', titleEn: null, thumbnailUrl: '', playedAt: 5 }, { slug: 7 }, null]));
  expect(readRecentPlays().map((p) => p.slug)).toEqual(['ok']);
});

afterEach(() => vi.restoreAllMocks());

it('저장 순서가 뒤섞이거나 중복되어도 최신 기록 한 개만 먼저 보여 준다', () => {
  localStorage.setItem('game_recent', JSON.stringify([
    { ...game('a'), playedAt: 1 },
    { ...game('b'), playedAt: 2 },
    { ...game('a'), playedAt: 3 },
  ]));
  expect(readRecentPlays().map((p) => [p.slug, p.playedAt])).toEqual([['a', 3], ['b', 2]]);
});

it('빈 제목, 잘못된 게임 주소와 유효하지 않은 날짜는 기록에서 제외한다', () => {
  localStorage.setItem('game_recent', JSON.stringify([
    { ...game('good'), playedAt: 10 },
    { ...game('../bad'), playedAt: 20 },
    { ...game('bad?query'), playedAt: 30 },
    { ...game('bad-title'), title: ' ', playedAt: 40 },
    { ...game('negative'), playedAt: -1 },
    { ...game('huge'), playedAt: '__OVERFLOW__' },
  ]).replace('"__OVERFLOW__"', '1e309'));
  expect(readRecentPlays().map((p) => p.slug)).toEqual(['good']);
});

it('저장소 읽기가 막혀도 플레이 기록 호출은 실패하지 않는다', () => {
  vi.spyOn(Storage.prototype, 'getItem').mockImplementation(() => { throw new Error('blocked'); });
  expect(readRecentPlays()).toEqual([]);
  expect(() => recordRecentPlay(game('a'))).not.toThrow();
});

it('저장 용량이 부족해도 기존 기록을 지우거나 플레이를 막지 않는다', () => {
  recordRecentPlay(game('a'), 1);
  vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => { throw new Error('quota'); });
  expect(() => recordRecentPlay(game('b'), 2)).not.toThrow();
  expect(readRecentPlays().map((p) => p.slug)).toEqual(['a']);
});

it('유효하지 않은 새 기록은 기존 기록을 덮어쓰지 않는다', () => {
  recordRecentPlay(game('a'), 1);
  recordRecentPlay(game('bad/path'), 2);
  recordRecentPlay(game('b'), NaN);
  expect(readRecentPlays().map((p) => p.slug)).toEqual(['a']);
});
