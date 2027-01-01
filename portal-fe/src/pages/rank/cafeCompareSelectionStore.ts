import { useSyncExternalStore } from 'react';
import type { CafeDrink } from '../../api/rankingApi';
import { trackCafeUse } from './cafeTracking';
// Only public recipe snapshots live in memory; navigation and filters retain the picks.
let selected: CafeDrink[] = [];
let selectedBasis: "serving" | "100ml" = "serving";
const listeners = new Set<() => void>();
const notify = () => listeners.forEach(listener => listener());
export function clearCafeComparisonSelection() { selected = []; notify(); }
export function useCafeComparisonSelection() {
  return useSyncExternalStore(callback => { listeners.add(callback); return () => { listeners.delete(callback); }; }, () => selected);
}
export function toggleCafeComparisonSelection(drink: CafeDrink, basis: "serving" | "100ml" = "serving") {
  if (!selected.length) selectedBasis = basis;
  if (selected.length < 4 && !selected.some(row => row.drinkKey === drink.drinkKey)) trackCafeUse('compare');
  selected = selected.some(row => row.drinkKey === drink.drinkKey)
    ? selected.filter(row => row.drinkKey !== drink.drinkKey)
    : selected.length < 4 ? [...selected, drink] : selected;
  notify();
}

export const cafeComparisonSelectionBasis = () => selectedBasis;
export function setCafeComparisonSelectionBasis(basis: "serving" | "100ml") {
  selectedBasis = basis;
  notify();
}
export function useCafeComparisonSelectionBasis() {
  return useSyncExternalStore(callback => { listeners.add(callback); return () => { listeners.delete(callback); }; }, cafeComparisonSelectionBasis);
}
