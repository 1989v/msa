import identityPairs from './tripIdentityPairs.json';
export const VISIT_KEY = 'place.visits.v1';
export const VISIT_LIMIT = 200;
export type VisitPlace = { id: string; name: string; lang: 'ko' | 'en'; alternateId?: string | null };
export type VisitStamp = VisitPlace & { visitedAt: string };
export type VisitError = 'storage' | 'invalid' | 'full';
const withinBytes = (raw: string) => new TextEncoder().encode(raw).length <= 120000;
const validDate = (value: unknown): value is string => typeof value === 'string' && /^\d{4}-\d{2}-\d{2}T/.test(value) && Number.isFinite(Date.parse(value)) && Date.parse(value) >= Date.UTC(2000, 0, 1) && Date.parse(value) <= Date.now() + 60000;
export type VisitResult = { entries: VisitStamp[]; error?: VisitError };
const canonical = new Map(identityPairs.map(([ko, en]) => [en, ko]));
const numericId = (id: unknown): id is string => typeof id === 'string' && /^\d{1,19}$/.test(id);
function validPlace(value: unknown): value is VisitPlace {
  if (!value || typeof value !== 'object') return false;
  const v = value as VisitPlace;
  return numericId(v.id) && (v.lang === 'ko' || v.lang === 'en') && typeof v.name === 'string' && !!v.name.trim() && v.name.length <= 300
    && (v.alternateId == null || numericId(v.alternateId));
}
const key = (p: VisitPlace) => p.lang === 'ko' ? `ko:${p.id}` : canonical.has(p.id) || p.alternateId ? `ko:${canonical.get(p.id) ?? p.alternateId}` : `en:${p.id}`;
export function sameVisit(a: VisitPlace, b: VisitPlace): boolean {
  return key(a) === key(b) || (a.lang !== b.lang && (a.alternateId === b.id || b.alternateId === a.id));
}
export function readVisits(): VisitResult {
  try {
    const raw = localStorage.getItem(VISIT_KEY);
    if (raw === null) return { entries: [] };
    if (!withinBytes(raw)) return { entries: [], error: 'invalid' };
    const value: unknown = JSON.parse(raw);
    if (!Array.isArray(value) || value.length > VISIT_LIMIT) return { entries: [], error: 'invalid' };
    const entries: VisitStamp[] = [];
    for (const v of value) {
      if (!validPlace(v) || !validDate((v as VisitStamp).visitedAt) || entries.some(p => sameVisit(p, v))) return { entries: [], error: 'invalid' };
      const stamp = v as VisitStamp;
      entries.push({ id: v.id, name: v.name.trim(), lang: v.lang, ...(v.alternateId ? { alternateId: v.alternateId } : {}), visitedAt: stamp.visitedAt });
    }
    return { entries };
  } catch { return { entries: [], error: 'storage' }; }
}
/** Read again at the explicit action so other tabs and passport instances stay in sync. */
export function changeVisit(place: VisitPlace, remove = false, originalDate?: string): VisitResult {
  const current = readVisits();
  if (current.error) return current;
  if (!validPlace(place) || (originalDate !== undefined && !validDate(originalDate))) return { ...current, error: 'invalid' };
  const existing = current.entries.some(p => sameVisit(p, place));
  if (!remove && existing) return current;
  if (!remove && current.entries.length >= VISIT_LIMIT) return { ...current, error: 'full' };
  const entries = remove ? current.entries.filter(p => !sameVisit(p, place)) : [{ id: place.id, name: place.name.trim(), lang: place.lang,
    ...(place.alternateId ? { alternateId: place.alternateId } : {}), visitedAt: originalDate ?? new Date().toISOString() }, ...current.entries];
  try {
    const raw = JSON.stringify(entries);
    if (!withinBytes(raw)) return { ...current, error: 'full' };
    localStorage.setItem(VISIT_KEY, raw);
    window.dispatchEvent(new Event('place-visits-changed'));
    return { entries };
  } catch { return { ...current, error: 'storage' }; }
}
