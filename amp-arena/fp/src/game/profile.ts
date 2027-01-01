// 직업·악세서리의 성격을 수치에서 뽑아 보여 준다. 고르는 화면의 막대와 특징 문구가 여기서 나온다.
// 손으로 적은 소개가 아니라 지금 쓰는 동작 값(조정값 반영)에서 계산하므로, 값을 고치면 표시도 따라 바뀐다.
import { ACCESSORIES, GRAVITY, MOVES, PROJECTILE_MOVES, RULES, STYLES, TICK_RATE } from '@amp/shared';
import type { AccessoryId, MoveDef, MoveId, StyleId, Trait } from '@amp/shared';

export interface Profile {
  /** [이름, 0~1] 넷: 빠르기, 닿는 거리, 한 방, 날려 보내기. */
  bars: [string, number][];
  /** 이 무기만의 것. 없으면 빈 배열. */
  traits: string[];
}

/** 고르는 화면의 직업 소개. 맨손일 때의 동작을 말한다. 키 이름과 수치는 적지 않는다 — 키는 조작 안내에, 수치는 막대와 특징에 있다. */
export const STYLE_INTRO: Record<StyleId, string> = {
  fighter: '잽, 스트레이트, 로킥으로 잇는 기본형입니다. 강공은 돌려차기와 큰 주먹, 기술은 어퍼컷입니다.',
  grappler: '가까이 붙어 잡아 던집니다. 강공은 맞아도 끊기지 않는 메치기, 기술은 달려들어 잡기입니다.',
  speedster: '가장 빠르고 공중에서 한 번 더 나아가지만 맞으면 더 아픕니다. 기술은 회전 발차기입니다.',
  heavy: '느린 대신 가장 잘 버팁니다. 강공은 맞아도 끊기지 않고, 기술은 바닥을 쳐 둘레를 쓰러뜨립니다.',
  martial: '발차기와 무릎으로 싸우고 가장 높이 뜁니다. 기술은 날아차기입니다.',
};
/** 고르는 화면의 악세서리 소개. */
export const ACC_INTRO: Record<AccessoryId, string> = {
  none: '무기 없이 직업의 기본 기술로 싸웁니다. 상대를 잡아 던질 수 있습니다.',
  greatsword: '큰 칼로 앞을 넓게 벱니다. 기술은 내려찍어 둘레에 충격파를 일으킵니다. 발이 느려집니다.',
  spear: '멀리서 찌르는 창입니다. 기술은 앞으로 돌진하며 꿰뚫습니다.',
  pistols: '약공은 총으로 후려치고 강공은 두 발을 쏩니다. 기술은 뒤로 구르며 부채꼴로 여섯 발을 쏩니다.',
  shield: '방패로 밀쳐 냅니다. 기술은 방패를 앞세운 돌진입니다.',
  rocket: '추진기를 단 주먹입니다. 기술은 주먹을 쏘아 보냅니다.',
  knuckle: '짧고 빠른 주먹입니다. 기술은 앞으로 나가며 연달아 칩니다.',
  chain: '사슬 철퇴로 앞을 넓게 훑습니다. 기술은 철퇴를 돌려 둘레를 연달아 칩니다.',
  claw: '바짝 붙어 아주 빠르게 할큅니다. 기술은 갈고리를 던져 상대를 끌어옵니다.',
  anchor: '느리고 무거운 닻입니다. 기술은 막기를 부수는 내려찍기입니다. 발이 느려집니다.',
  dagger: '가장 빠른 세 번 베기입니다. 기술은 상대를 지나치며 벱니다.',
  chakram: '원반을 던져 싸웁니다. 기술은 다섯 장을 부채꼴로 던집니다.',
  hammer: '느리지만 크게 날려 보내는 망치입니다. 기술은 바닥을 쳐 둘레를 쓰러뜨립니다. 발이 느려집니다.',
  cannon: '포탄을 한 발씩 쏩니다. 기술은 세 갈래로 포탄을 쏩니다. 발이 느려집니다.',
  staff: '긴 봉으로 세 번 잇습니다. 기술은 봉을 짚고 돌며 사방을 찹니다.',
  nunchaku: '쌍절곤으로 빠르게 세 번 잇습니다. 기술은 제자리에서 휘둘러 연달아 칩니다.',
};

/** 필살기의 이름과 하는 일. 게이지가 다 차면 기술 키로 나간다. */
export const FINISHERS: Record<AccessoryId, [string, string]> = {
  none: ['난타', '앞의 상대를 잇달아 치고 마지막 한 방으로 날려 보낸다'],
  greatsword: ['대지 가르기', '거대한 칼을 내리쳐 앞쪽 바닥을 가른다'],
  spear: ['꿰뚫는 바람', '거대한 창이 줄지어 선 상대를 모두 꿰뚫고 나간다'],
  pistols: ['사방 사격', '여덟 자루가 한 바퀴 돌며 사방으로 쏜다'],
  shield: ['철벽 밀기', '거대한 방패가 앞으로 나가며 상대를 모두 밀어낸다'],
  rocket: ['대포 주먹', '거대한 주먹이 불을 뿜으며 날아간다'],
  knuckle: ['벼락 연타', '커다란 주먹으로 몰아치고 마지막에 벼락을 떨어뜨린다'],
  chain: ['서리 회오리', '거대한 사슬을 돌려 둘레를 얼리고 날려 보낸다'],
  claw: ['그림자 할퀴기', '앞으로 나가며 할퀴고 마지막에 양손으로 찢는다'],
  anchor: ['닻 내리기', '하늘에서 거대한 닻이 떨어진다'],
  dagger: ['칼날 감옥', '둘레를 에워싼 단검이 차례로 찌른다'],
  chakram: ['큰 바퀴', '거대한 차크람이 지나가는 길의 상대를 모두 벤다'],
  hammer: ['대지진', '거대한 망치로 바닥을 쳐 둘레의 상대를 모두 띄운다'],
  cannon: ['쌍포 사격', '양옆의 대포가 포탄을 세 번 쏟아붓는다'],
  staff: ['돌개바람', '봉을 돌려 회오리를 일으키고 둘레를 날려 보낸다'],
  nunchaku: ['번개 폭풍', '양옆에서 넌척이 돌며 번개를 흩뿌린다'],
};

const clamp = (x: number) => Math.max(0.04, Math.min(1, x));
const total = (m: MoveDef) => m.startup + m.active + m.recovery;
/** 띄웠을 때 날아가는 거리(m). */
export const flight = (m: MoveDef) => (m.effect === 'launch' ? m.launchH * ((2 * m.launchV) / GRAVITY) : 0);

const seconds = (ticks: number) => `${Math.round((ticks / TICK_RATE) * 10) / 10}초`;
const percent = (x: number) => `${Math.round(Math.abs(x) * 100)}%`;
/** 이 악세서리만 하는 일을 한 줄로. 규칙에 적힌 값에서 만든다. */
function signature(t: Trait): string[] {
  const out: string[] = [];
  if (t.burn) out.push(`강공·기술에 맞으면 ${seconds(t.burn.ticks)} 동안 불이 붙는다`);
  if (t.splash) out.push(`포탄이 둘레 ${t.splash.radius}m까지 터진다`);
  if (t.slow) out.push(`강공·기술에 맞으면 ${seconds(t.slow.ticks)} 동안 ${percent(1 - t.slow.mult)} 느려진다`);
  if (t.bind) out.push(`강공·기술에 맞으면 ${seconds(t.bind)} 동안 달리거나 뛰지 못한다`);
  if (t.guardDrain) out.push(`가드를 ${t.guardDrain}배로 깎는다`);
  if (t.chip) out.push(`막아도 피해의 ${percent(t.chip)}가 들어간다`);
  if (t.open) out.push(`기술에 맞은 상대는 ${seconds(t.open.ticks)} 동안 피해를 ${percent(t.open.mult - 1)} 더 받는다`);
  if (t.back) out.push(`등 뒤에서 치면 피해 ${t.back}배`);
  if (t.heat) out.push(`이어서 맞힐수록 피해가 는다 (최대 +${percent(t.heat.step * t.heat.max)})`);
  if (t.refund) out.push(`맞힐 때마다 기술 대기 시간이 ${seconds(t.refund)} 준다`);
  if (t.tip) out.push(`창끝으로 맞히면 피해 ${t.tip.mult}배`);
  if (t.repel) out.push('막으면 때린 상대가 튕겨 나간다');
  if (t.reflect) out.push('막은 탄을 되돌려 보낸다');
  if (t.comeback) out.push('던진 것이 되돌아오며 한 번 더 친다');
  if (t.refill) out.push('기술을 쓰면 탄이 다시 찬다');
  return out;
}

export function profileOf(style: StyleId, acc: AccessoryId): Profile {
  const s = STYLES[style], a = ACCESSORIES[acc], bare = acc === 'none';
  const light = (bare ? s.combo : a.combo).map((id) => MOVES[id] as MoveDef);
  const heavy = (bare ? s.heavy : a.heavy).map((id) => MOVES[id] as MoveDef);
  const specialId: MoveId = bare ? s.special : a.special;
  const all = [...light, ...heavy, MOVES[specialId] as MoveDef];
  const ids: MoveId[] = [...(bare ? s.combo : a.combo), ...(bare ? s.heavy : a.heavy), specialId];
  const shot = PROJECTILE_MOVES[(bare ? s.combo : a.combo)[0]!];
  const perHit = light.reduce((sum, m) => sum + total(m), 0) / light.length;
  const reach = shot ? Infinity : Math.max(...light.map((m) => m.reach + m.radius));
  const blow = Math.max(...all.map((m) => m.damage));
  const far = Math.max(...all.map(flight));
  const traits: string[] = signature(RULES.traits[acc] ?? {});
  if (a.ammo > 0) traits.push(`탄 ${a.ammo}발`);
  if (ids.some((id) => PROJECTILE_MOVES[id])) traits.push(shot ? `${shot.range}m까지 날아간다` : heavy.some((_, i) => PROJECTILE_MOVES[ids[light.length + i]!]) ? '강공·기술로 쏜다' : '기술로 쏜다');
  if (RULES.charge && heavy.every((m) => m.effect !== 'launch')) traits.push('강공은 끝까지 모아야 넘어뜨린다');
  if (all.some((m) => m.guardBreak)) traits.push('가드를 부순다');
  if (all.some((m) => m.superArmor)) traits.push('맞아도 끊기지 않는다');
  if (a.guardCrushImmune) traits.push('가드가 깨지지 않는다');
  if (all.some((m) => m.push < 0)) traits.push('끌어온다');
  if (all.some((m) => m.multiHit > 0)) traits.push('연속으로 때린다');
  if (all.some((m) => m.arcDeg >= 360)) traits.push('사방을 친다');
  if (Math.max(a.airDashes, s.airDashes) > 0) traits.push('공중 대시');
  if (!bare && !a.canGrab) traits.push('잡기를 못 쓴다');
  return {
    bars: [
      ['빠르기', clamp(1 - (perHit - 14) / 31)],
      ['닿는 거리', clamp((reach - 1.5) / 1.1)],
      ['한 방', clamp((blow - 8) / 12)],
      ['날려 보내기', clamp(far / 4.5)],
    ],
    traits,
  };
}
