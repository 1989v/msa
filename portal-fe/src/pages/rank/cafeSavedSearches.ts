import { useSyncExternalStore } from "react";
import { readCafeFilters, writeCafeFilters } from "./cafeUrl";
// 기본값까지 주소에 적던 때 저장한 검색도 지금 주소와 같은 검색으로 본다.
const canonical = (href: string) => `/cafe?${writeCafeFilters(readCafeFilters(new URLSearchParams(href.slice(6))))}`;
const key = "cafe.saved-searches.v1";
export type CafeSavedSearch = { query: string; href: string };
let state: CafeSavedSearch[] | undefined;
const subscribers = new Set<() => void>();
const read = () => {
  if (!state) {
    try {
      const value: unknown = JSON.parse(localStorage.getItem(key) ?? "[]");
      state = Array.isArray(value)
        ? [...new Map(value
            .filter(
              (item): item is CafeSavedSearch =>
                typeof item?.query === "string" &&
                typeof item?.href === "string" &&
                item.href.startsWith("/cafe?"),
            )
            .map((item) => [canonical(item.href), { query: item.query, href: canonical(item.href) }])).values()]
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
