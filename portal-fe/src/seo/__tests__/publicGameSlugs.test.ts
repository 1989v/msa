import { expect, it } from 'vitest';
import { HISTORICAL_GAME_SLUGS, PUBLIC_GAME_SLUGS } from '../publicGameSlugs.mjs';
import publicGames from '../generated/publicGames.json';
import catalog from './fixtures/game-catalog-20261015.json';

it('derives new public routes from metadata while retaining verified historical routes', () => {
  expect([...HISTORICAL_GAME_SLUGS].sort()).toEqual(catalog.filter(game => HISTORICAL_GAME_SLUGS.has(game.slug)).map(game => game.slug).sort());
  const excluded = new Set<string>(publicGames.directOnly);
  const expected = [...new Set([...HISTORICAL_GAME_SLUGS, ...publicGames.publicGames.map(game => game.slug)])].filter(slug => !excluded.has(slug));
  expect([...PUBLIC_GAME_SLUGS].sort()).toEqual(expected.sort());
  for (const slug of publicGames.directOnly) expect(PUBLIC_GAME_SLUGS.has(slug), slug).toBe(false);
  expect(PUBLIC_GAME_SLUGS.has('bankshot-poc')).toBe(false);
});
