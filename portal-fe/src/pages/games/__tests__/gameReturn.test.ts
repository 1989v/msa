import { describe, expect, it } from 'vitest';
import { gameReturnState, gameReturnTarget } from '../gameReturn';

describe('game return destination', () => {
  it.each(['/', '/en', '/en/', '/en#recent', '/en?x=1', '/history', '/en/history', '/games?q=defense', '/en/games/genre/action?sort=NEW#games'])('accepts discovery route %s', (target) => {
    expect(gameReturnTarget({ gameReturnTo: target }, 'ko')).toBe(target);
  });
  it.each(['https://example.com', '//example.com', '/games/g1', '/admin', '/games/../admin', '/games\\evil', '/games\n'])('falls back for unsafe or unrelated route %s', (target) => {
    expect(gameReturnTarget({ gameReturnTo: target }, 'en')).toBe('/en/games');
  });
  it('captures English home query and recent section', () => {
    expect(gameReturnState({ pathname: '/en', search: '?x=1', hash: '#recent' })).toEqual({ gameReturnTo: '/en?x=1#recent' });
  });
  it('falls back on direct entry and keeps the discovery origin between details', () => {
    expect(gameReturnTarget(null, 'ko')).toBe('/games');
    expect(gameReturnState({ pathname: '/games/g1', search: '', hash: '', state: { gameReturnTo: '/history' } })).toEqual({ gameReturnTo: '/history' });
  });
});
