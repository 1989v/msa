const KST_OFFSET_MS = 9 * 60 * 60_000;
const DAY_MS = 24 * 60 * 60_000;
/** 날마다 건너뛰는 칸 수 — 소수라 게임 수와 서로소다 */
const STRIDE = 7919;

/**
 * 오늘의 게임 — 한국 날짜가 같으면 누구에게나 같은 게임이고, 날짜가 바뀌면 다른 게임이 된다.
 * 받은 순서(인기순)는 하루에도 바뀌므로 slug 순으로 세워 놓고 고른다. 게임 수만큼 날이 지나면 모든 게임이 한 번씩 나온다.
 */
export function todaysGame<T extends { slug: string }>(games: readonly T[], now: Date = new Date()): T | null {
  if (games.length === 0) return null;
  const ordered = [...games].sort((a, b) => (a.slug < b.slug ? -1 : a.slug > b.slug ? 1 : 0));
  const day = Math.floor((now.getTime() + KST_OFFSET_MS) / DAY_MS);
  return ordered[(day * STRIDE) % ordered.length];
}
