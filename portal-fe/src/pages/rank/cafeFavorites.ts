import { useSyncExternalStore } from 'react';
import { trackCafeUse } from './cafeTracking';
const key = 'cafe.saved-recipes.v1';
let cached: string[] | undefined;
const listeners = new Set<() => void>();
function snapshot() {
  if (!cached) {
    try { const value: unknown = JSON.parse(localStorage.getItem(key) ?? '[]'); cached = Array.isArray(value) ? value.filter((item): item is string => typeof item === 'string').slice(0,500) : []; } catch { cached = []; }
  }
  return cached;
}
export function useCafeFavorites() {
  const saved = useSyncExternalStore(callback => { listeners.add(callback); return () => { listeners.delete(callback); }; }, snapshot);
  return { saved, toggle: (id: string) => {
    if (!saved.includes(id)) trackCafeUse('favorite');
    cached = saved.includes(id) ? saved.filter(value => value !== id) : [...saved,id].slice(-500);
    try { localStorage.setItem(key,JSON.stringify(cached)); } catch { /* Session state remains available when storage is disabled. */ }
    listeners.forEach(listener=>listener());
  } };
}
