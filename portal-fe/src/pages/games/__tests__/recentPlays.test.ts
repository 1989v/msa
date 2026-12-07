import { beforeEach, expect, it } from 'vitest';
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
