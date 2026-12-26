import type { UnifiedResult } from '../../api/searchApi';

const MAX_ENTRIES = 20;
const MAX_AGE_MS = 5 * 60 * 1000;
const results = new Map<string, { result: UnifiedResult; savedAt: number }>();

/** Session memory only: exact query/category successes survive route remounts briefly. */
export function readSearchResult(key: string): UnifiedResult | null {
  const cached = results.get(key);
  if (!cached) return null;
  if (Date.now() - cached.savedAt >= MAX_AGE_MS) {
    results.delete(key);
    return null;
  }
  return cached.result;
}

export function writeSearchResult(key: string, result: UnifiedResult): void {
  results.delete(key);
  results.set(key, { result, savedAt: Date.now() });
  if (results.size > MAX_ENTRIES) results.delete(results.keys().next().value!);
}

export function clearSearchResultCache(): void {
  results.clear();
}
