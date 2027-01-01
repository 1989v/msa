// 입력 — 클라가 카메라 기준으로 돌린 월드 방향(mx, mz)과 버튼 비트마스크를 보낸다.
// 1인칭 클라는 보는 방향(look)도 보낸다. look 이 있으면 걷는 쪽이 아니라 보는 쪽이 정면이 된다.
import { wrapAngle } from './math.ts';

export const BTN_ATTACK = 1;
export const BTN_JUMP = 2;
export const BTN_GUARD = 4;
export const BTN_SPECIAL = 8;
export const BTN_DASH = 16;
export const BTN_PICKUP = 32;
export const BTN_HEAVY = 64;   // 강공 (2026-09-12: 약공·강공 두 키)
export const BTN_ALL = 127;

export interface Input {
  seq: number;
  mx: number;
  mz: number;
  btn: number;
  /** 보는 방향(rad, 0 이 +z). 없으면 걷는 쪽을 본다. */
  look?: number;
}

export const EMPTY_INPUT: Input = Object.freeze({ seq: 0, mx: 0, mz: 0, btn: 0 });

export const pressed = (cur: number, prev: number, bit: number) => (cur & bit) !== 0 && (prev & bit) === 0;
export const held = (cur: number, bit: number) => (cur & bit) !== 0;

/** 신뢰 경계: 범위 밖 값은 버린다. |m| ≤ 1, 버튼은 정의된 비트만, 시선 각은 -π~π 로 접는다. */
export function sanitizeInput(raw: unknown): Input | null {
  if (!raw || typeof raw !== 'object') return null;
  const r = raw as Record<string, unknown>;
  const seq = r.seq, mx = r.mx, mz = r.mz, btn = r.btn;
  if (typeof seq !== 'number' || typeof mx !== 'number' || typeof mz !== 'number' || typeof btn !== 'number') return null;
  if (!Number.isFinite(seq) || !Number.isFinite(mx) || !Number.isFinite(mz) || !Number.isInteger(btn)) return null;
  let x = mx, z = mz;
  const l = Math.hypot(x, z);
  if (l > 1) { x /= l; z /= l; }
  const out: Input = { seq: seq >>> 0, mx: x, mz: z, btn: btn & BTN_ALL };
  if (typeof r.look === 'number' && Number.isFinite(r.look)) out.look = wrapAngle(r.look);
  return out;
}
