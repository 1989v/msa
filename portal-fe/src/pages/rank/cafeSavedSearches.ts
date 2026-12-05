import { useSyncExternalStore } from "react";
const key = "cafe.saved-searches.v1";
export type CafeSavedSearch = { query: string; href: string };
let state: CafeSavedSearch[] | undefined;
const subscribers = new Set<() => void>();
const read = () => {
  if (!state) {
    try {
      const value: unknown = JSON.parse(localStorage.getItem(key) ?? "[]");
      state = Array.isArray(value)
        ? value
            .filter(
              (item): item is CafeSavedSearch =>
                typeof item?.query === "string" &&
                typeof item?.href === "string" &&
                item.href.startsWith("/cafe?"),
            )
            .slice(-100)
        : [];
    } catch {
      state = [];
    }
  }
  return state;
};
export function useCafeSavedSearches() {
  const saved = useSyncExternalStore((listener) => {
    subscribers.add(listener);
    return () => {
      subscribers.delete(listener);
    };
  }, read);
  return {
    saved,
    toggle: (item: CafeSavedSearch) => {
      state = saved.some((value) => value.href === item.href)
        ? saved.filter((value) => value.href !== item.href)
        : [...saved, item].slice(-100);
      try {
        localStorage.setItem(key, JSON.stringify(state));
      } catch {
        /* Memory fallback. */
      }
      subscribers.forEach((listener) => listener());
    },
  };
}
