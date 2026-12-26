import type { GameSummary } from '../../api/gameApi';

/**
 * 최근 플레이한 게임 — 이 기기에만 남는다(서버로 보내지 않는다).
 * 목록을 다시 부르지 않고 바로 그릴 수 있게 제목과 표지 주소를 함께 적어 둔다.
 */
export interface RecentPlay {
  slug: string;
  title: string;
  titleEn: string | null;
  thumbnailUrl: string;
  /** 마지막으로 플레이를 시작한 때 (epoch ms) */
  playedAt: number;
}

const KEY = 'game_recent';
const MAX = 12;

function isRecentPlay(value: unknown): value is RecentPlay {
  if (typeof value !== 'object' || value === null) return false;
  const v = value as Record<string, unknown>;
  return (
    typeof v.slug === 'string' && v.slug.trim().length > 0 && !/[\s/?#]/.test(v.slug) &&
    typeof v.title === 'string' && v.title.trim().length > 0 &&
    (v.titleEn === null || typeof v.titleEn === 'string') &&
    typeof v.thumbnailUrl === 'string' &&
    typeof v.playedAt === 'number' && Number.isFinite(v.playedAt) && v.playedAt >= 0
  );
}

/** 최근 것이 먼저 온다. 저장소를 못 읽으면 빈 목록이다 */
export function readRecentPlays(): RecentPlay[] {
  try {
    const parsed: unknown = JSON.parse(localStorage.getItem(KEY) ?? '[]');
    if (!Array.isArray(parsed)) return [];
    const seen = new Set<string>();
    return parsed.filter(isRecentPlay)
      .sort((a, b) => b.playedAt - a.playedAt)
      .filter((play) => {
        if (seen.has(play.slug)) return false;
        seen.add(play.slug);
        return true;
      })
      .slice(0, MAX);
  } catch {
    return [];
  }
}

/** 플레이를 시작할 때 부른다. 같은 게임은 맨 앞으로 옮기고 가장 오래된 것부터 밀어낸다 */
export function recordRecentPlay(
  game: Pick<GameSummary, 'slug' | 'title' | 'titleEn' | 'thumbnailUrl'>,
  now: number = Date.now(),
): void {
  const entry: RecentPlay = {
    slug: game.slug,
    title: game.title,
    titleEn: game.titleEn ?? null,
    thumbnailUrl: game.thumbnailUrl ?? '',
    playedAt: now,
  };
  if (!isRecentPlay(entry)) return;
  const next = [entry, ...readRecentPlays().filter((play) => play.slug !== game.slug)].slice(0, MAX);
  try {
    localStorage.setItem(KEY, JSON.stringify(next));
  } catch {
    // 저장소를 못 쓰는 기기에서는 기록 없이 플레이한다
  }
}
