import type { CafeDrink, CafeFilters } from '../../api/rankingApi';

/** These constraints require customized nutrition, which a named-menu statement cannot prove. */
export const needsCustomizedNutrition = (filters: CafeFilters) =>
  filters.maxSugar != null || filters.maxCaffeine != null || filters.maxKcal != null ||
  !!filters.caffeine || !!filters.caffeineStatus?.length;

const compact = (value: string) => value.normalize('NFKC').toLowerCase().replace(/\s+/g, '');
const escape = (value: string) => value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

/** Only declared size/temperature decorations are removable. Never alias ingredients or flavors. */
export function namedCatalogueMatch(row: CafeDrink, brand: string, menu: string, filters: CafeFilters) {
  if (row.brandSlug !== brand || needsCustomizedNutrition(filters)) return false;
  if (filters.brand?.length && !filters.brand.includes(brand)) return false;
  if (filters.temperature && row.temperature && row.temperature !== filters.temperature) return false;
  if (filters.sizeLabel && row.sizeLabel !== filters.sizeLabel) return false;
  if (filters.group && !(Array.isArray(filters.group) ? filters.group : [filters.group]).includes(row.drinkGroup)) return false;
  let name = row.menuName.normalize('NFKC').trim();
  const temperatures = row.temperature === 'ICE' ? ['ICE', 'ICED', '아이스'] : row.temperature === 'HOT' ? ['HOT', '핫'] : [];
  const tokens = [...temperatures, row.sizeLabel].filter((value): value is string => !!value);
  // Two passes handle both '(Tall) ICE menu' and 'ICE (Tall) menu'.
  for (let pass = 0; pass < 2; pass++) for (const token of tokens) {
    if ((/^ice\s+cream(?:\s|$)/i.test(name) || /^아이스\s*크림/.test(name)) && ['ICE', '아이스'].includes(token.toUpperCase())) continue;
    const marker = escape(token);
    name = name.replace(new RegExp(`^(?:\\(${marker}\\)|\\[${marker}\\])\\s*|^${marker}\\s+`, 'i'), '')
      .replace(new RegExp(`\\s*(?:\\(${marker}\\)|\\[${marker}\\])$|\\s+${marker}$`, 'i'), '').trim();
  }
  return compact(name) === compact(menu);
}
