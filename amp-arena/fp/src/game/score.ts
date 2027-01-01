// 한 판의 점수. 게임 사이트 안에서 열렸으면 순위표로 보낸다.
import type { RankEntry } from '@amp/shared';

declare global { interface Window { PlatformAdapter?: { runEnd(run: { score: number; detail: string }): void } } }

/** 쓰러뜨리면 100점, 준 피해 1에 1점, 이기면 50점. */
export const scoreOf = (me: RankEntry): number => Math.max(0, me.kos) * 100 + Math.max(0, Math.round(me.dmg)) + (me.win ? 50 : 0);

export function report(me: RankEntry): number {
  const score = scoreOf(me);
  // 순위표가 고장 나도 판은 이어져야 한다
  if (score > 0) try { window.PlatformAdapter?.runEnd({ score, detail: `${me.rank}위 · ${Math.max(0, me.kos)}명 쓰러뜨림 · 피해 ${Math.round(me.dmg)}` }); } catch (e) { console.warn('점수를 보내지 못했습니다', e); }
  return score;
}
