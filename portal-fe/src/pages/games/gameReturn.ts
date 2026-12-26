import type { GameLang } from '../../api/gameApi';

/** Only discovery pages can become a return destination; never accept external URLs. */
function isDiscoveryPath(value: unknown): value is string {
  return typeof value === 'string'
    && ![...value].some((character) => character === '\\' || character.charCodeAt(0) <= 32)
    && /^\/(?:en(?:\/|(?=[?#]|$)))?(?:games(?:\/genre\/[a-z0-9-]+)?|history)?(?:[?#].*)?$/.test(value);
}

export function gameReturnState(location: { pathname: string; search: string; hash: string; state?: unknown }) {
  const target = `${location.pathname}${location.search}${location.hash}`;
  if (isDiscoveryPath(target)) return { gameReturnTo: target };
  const previous = location.state as { gameReturnTo?: unknown } | null;
  return isDiscoveryPath(previous?.gameReturnTo) ? { gameReturnTo: previous.gameReturnTo } : undefined;
}

export function gameReturnTarget(state: unknown, lang: GameLang): string {
  const target = state && typeof state === 'object' ? (state as { gameReturnTo?: unknown }).gameReturnTo : null;
  return isDiscoveryPath(target) ? target : `${lang === 'en' ? '/en' : ''}/games`;
}
