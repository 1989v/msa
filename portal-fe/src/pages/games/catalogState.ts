import type { GameSummary } from '../../api/gameApi';
export type ListResult = { key: string; content: GameSummary[]; error: boolean; number: number; totalPages: number; totalElements: number };
// Bounded to 20 successful filter/language/genre combinations by GamesPage.
export const catalogCache = new Map<string, { result: ListResult; scroll: number; fetchedAt?: number }>();

export const CATALOG_FRESH_MS = 5 * 60_000;
export function readCatalogCache(key: string, now = Date.now()) {
  const cached = catalogCache.get(key);
  if (cached && now - (cached.fetchedAt ?? 0) < CATALOG_FRESH_MS) return cached;
  catalogCache.delete(key);
  return undefined;
}
