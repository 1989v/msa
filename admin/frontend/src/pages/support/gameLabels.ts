const names: Record<string, string> = {
  "game:bankshot-poc": "뱅크샷",
};
export function supportGameLabel(key: string): string { return Object.hasOwn(names, key) ? names[key] : key.slice(5); }
