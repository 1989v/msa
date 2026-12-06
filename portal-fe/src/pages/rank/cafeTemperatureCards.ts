import type { CafeDrink } from '../../api/rankingApi';

export interface CafeTemperatureCard {
  key: string;
  representative: CafeDrink;
  recipes: CafeDrink[];
}
export interface CafeTemperatureControl {
  selected: Record<string, string>;
  select: (cardKey: string, drinkKey: string) => void;
}

/** Strip explicit temperature words only; ingredient words and aliases stay intact. */
function temperatureName(value: string | null | undefined, temperature: string | null, sizeLabel?: string | null) {
  let text = (value ?? '').normalize('NFKC').trim().toLowerCase();
  const marker = temperature === 'ICE' ? 'ice|iced|아이스' : 'hot|핫';
  const size = text.match(/^\(([^)]+)\)\s+/);
  const declaredSize = (sizeLabel ?? '').normalize('NFKC').trim().toLowerCase();
  const sizePrefix = size && size[1] === declaredSize ? size[0] : '';
  if (sizePrefix) text = text.slice(sizePrefix.length);
  // "Ice Cream" is an ingredient phrase, not an ICE temperature prefix.
  if (!/^(?:ice\s+cream|아이스\s+크림)(?:\s|$)/i.test(text)) text = text.replace(new RegExp(`^(?:${marker})\\s+`, 'i'), '');
  text = text.replace(new RegExp(`^[([](?:${marker})[)\\]]\\s*`, 'i'), '')
    .replace(new RegExp(`(?:\\s+(?:${marker})|\\s*[([](?:${marker})[)\\]])$`, 'i'), '')
    .replace(/\s+/g, ' ').trim();
  return `${sizePrefix}${text}`.trim();
}
const missing = (value: unknown) => value == null || value === '';
const sameOptional = (a: unknown, b: unknown) => missing(a) || missing(b) || a === b;
const sameFact = (a: unknown, b: unknown) => (missing(a) ? null : a) === (missing(b) ? null : b);
const primary = ['kcal', 'sugarG', 'caffeineMg'] as const;
const secondary = ['sodiumMg', 'carbsG', 'fatG', 'satFatG', 'proteinG'] as const;
function verifiedVolume(row: CafeDrink) {
  return (row.volumeSource === 'ROW' || row.volumeSource === 'ADMIN_VERIFIED') &&
    row.volumeMl != null && Number.isFinite(row.volumeMl) && row.volumeMl > 0 && row.volumeMl === row.cupVolumeMl;
}
function milkFacts(row: CafeDrink) {
  const milk = row.milkOptions;
  return milk ? JSON.stringify([milk.status, [...milk.options].sort(), milk.nativeMilk ?? null]) : null;
}
function equivalent(a: CafeDrink, b: CafeDrink) {
  if (!verifiedVolume(a) || !verifiedVolume(b) || a.volumeMl !== b.volumeMl || a.caffeineStatus === 'UNDISCLOSED') return false;
  if (!a.sourceUrl || !b.sourceUrl) return false;
  if (!sameFact(a.matchType, b.matchType) || !sameFact(a.matchReason, b.matchReason) || !sameFact(a.conceptId, b.conceptId)) return false;
  if (!primary.every(key => a[key] != null && Number.isFinite(a[key]) && a[key]! >= 0 && a[key] === b[key])) return false;
  if (!secondary.every(key => (a[key] == null || Number.isFinite(a[key])) && (b[key] == null || Number.isFinite(b[key])) && sameFact(a[key], b[key]))) return false;
  if (!sameOptional(a.priceKrw, b.priceKrw) || !sameFact(a.priceNote, b.priceNote) || !sameFact(a.allergens, b.allergens) || !sameFact(a.notes, b.notes) || milkFacts(a) !== milkFacts(b)) return false;
  return (['menuNameEn', 'sourceCategory', 'servingBasis', 'drinkGroup'] as const).every(key =>
    missing(a[key]) || missing(b[key]) || a[key] === b[key] || temperatureName(a[key], a.temperature, a.sizeLabel) === temperatureName(b[key], b.temperature, b.sizeLabel));
}

/** Run over the complete sorted scope before paging. Never synthesize a recipe. */
export function cafeTemperatureCards(rows: CafeDrink[]): CafeTemperatureCard[] {
  const unique = [...new Map(rows.map(row => [row.drinkKey, row])).values()];
  const buckets = new Map<string, CafeDrink[]>();
  for (const row of unique) {
    const name = temperatureName(row.menuName, row.temperature, row.sizeLabel);
    if (!name || !['HOT', 'ICE'].includes(row.temperature ?? '')) continue;
    // Volume/nutrition deliberately aren't in this key: duplicate temperatures at
    // the same declared serving are ambiguous even if just one happens to match.
    const key = JSON.stringify([row.brandSlug, name, row.sizeLabel || null, row.caffeineStatus]);
    const bucket = buckets.get(key) ?? []; bucket.push(row); buckets.set(key, bucket);
  }
  const pairs = new Map<string, CafeDrink[]>();
  for (const bucket of buckets.values()) {
    if (bucket.length !== 2 || bucket[0].temperature === bucket[1].temperature || !equivalent(bucket[0], bucket[1])) continue;
    for (const row of bucket) pairs.set(row.drinkKey, bucket);
  }
  const emitted = new Set<string>();
  return unique.flatMap(row => {
    if (emitted.has(row.drinkKey)) return [];
    const recipes = pairs.get(row.drinkKey) ?? [row];
    recipes.forEach(recipe => emitted.add(recipe.drinkKey));
    return [{ key: JSON.stringify(recipes.map(recipe => recipe.drinkKey).sort()), representative: row, recipes }];
  });
}
