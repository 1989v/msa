// 악세서리마다 실제로 닿는 거리와 그 대가를 잰다. 규칙을 어기면 1 로 끝난다.
// 표의 숫자를 읽지 않고, 가만히 선 상대를 0.1m 씩 물리며 쳐 본 결과로 판정한다.
//   node --experimental-strip-types fp/tools/reach.mjs [--all]     (--all 은 동작마다 한 줄씩)
import { World, MOVES, SUPERS, ACCESSORY_IDS, ACCESSORIES, STYLES, STYLE_IDS, PROJECTILE_MOVES, COUNTDOWN_TICKS, totalTicks, tuneMoves, tuneRules, tuneShots } from '../../shared/src/index.ts';
import { FP_RULES, SHOTS, movePatch } from '../src/game/tuning.ts';

tuneMoves(movePatch(MOVES)); tuneShots(SHOTS); tuneRules(FP_RULES);
/** 짧은 무기는 약공이 이 거리(m) 안, 긴 무기는 이 거리부터다. */
const SHORT = 2.4, LONG = 2.8;
const MAX = { 약공: 3, 강공: 3.1, 기술: 3.6, dash: 6.6, shot: 9.5, 필살기: 10 };

const styleOf = (acc) => STYLE_IDS.find((s) => acc !== 'none' && STYLES[s].accessories.includes(acc)) ?? 'fighter';
const idle = { seq: 0, mx: 0, mz: 0, btn: 0 };
/** 그 동작 하나만 gap 만큼 떨어진 상대에게 쓴다. */
function strike(acc, kind, move, gap) {
  const w = new World({ mapId: 'colosseum', modeId: 'ffa_dm', seconds: 180, seed: 4 });
  const a = w.addPlayer(0, 'A', 0, acc, false, styleOf(acc)), b = w.addPlayer(1, 'B', 1, 'none', false, 'fighter');
  for (let i = 0; i < COUNTDOWN_TICKS; i++) w.step([]);
  w.items = []; a.invuln = b.invuln = 0;
  Object.assign(a.pos, { x: 0, y: 0, z: -3 }); Object.assign(b.pos, { x: 0, y: 0, z: -3 + gap }); a.yaw = 0; b.yaw = Math.PI;
  // 버티기가 다 찬 상대다. 띄우는 공격이면 이번 한 대에 넘어진다
  Object.assign(b, { poiseTaken: 99, poiseAt: w.tick });
  Object.assign(a, { state: kind === '기술' || kind === '필살기' ? 'special' : 'attack', move, t: 0, hitMask: 0, shotFired: false });
  let hits = 0, far = 0, down = false;
  for (let i = 0; i < 200; i++) {
    for (const e of w.step([idle, idle])) if (e.t === 'hit' && e.v === 1) { hits++; down ||= e.launch; }
    far = Math.max(far, Math.abs(b.pos.z - (-3 + gap)));
  }
  return { hits, damage: b.maxHp - b.hp, far, down };
}
/** 닿는 거리 전부를 훑어 가장 가까이·가장 멀리 맞는 거리와, 가장 아플 때의 피해를 얻는다. */
function measure(acc, kind, move) {
  let near = Infinity, max = 0, damage = 0, far = 0, down = false, hits = 0;
  for (let i = 8; i <= 180; i++) {
    const gap = i / 10, r = strike(acc, kind, move, gap);
    if (!r.hits) { if (max > 0 && gap > max + 1.5) break; continue; }
    near = Math.min(near, gap); max = gap; damage = Math.max(damage, r.damage); far = Math.max(far, r.far); hits = Math.max(hits, r.hits); down ||= r.down;
  }
  return { acc, kind, move, near, max, damage, far, down, hits, ticks: totalTicks(MOVES[move]), shot: !!PROJECTILE_MOVES[move] };
}

const all = process.argv.includes('--all'), broken = [], rows = [];
for (const acc of ACCESSORY_IDS) {
  const s = STYLES[styleOf(acc)], a = ACCESSORIES[acc], bare = acc === 'none';
  const list = (kind, moves) => moves.map((m) => measure(acc, kind, m));
  const light = list('약공', bare ? s.combo : a.combo), heavy = list('강공', bare ? s.heavy : a.heavy), special = list('기술', [bare ? s.special : a.special]), finisher = list('필살기', [SUPERS[acc]]);
  const sum = (m, key) => m.reduce((n, x) => n + x[key], 0), top = (m) => Math.max(...m.map((x) => x.max));
  rows.push({ acc, name: a.name, light: top(light), heavy: top(heavy), special: top(special), finisher: top(finisher), shot: light[0].shot, dps: (sum(light, 'damage') / sum(light, 'ticks')) * 60, blow: Math.max(...heavy.map((x) => x.damage)), down: heavy.some((x) => x.down), far: Math.max(...heavy.map((x) => x.far)) });
  for (const m of [...light, ...heavy, ...special, ...finisher]) {
    if (all) console.log(`${a.name.padEnd(5)} ${m.kind} ${m.move.padEnd(14)} ${m.near.toFixed(1)}~${m.max.toFixed(1)}m 피해 ${m.damage.toFixed(0)} 날림 ${m.far.toFixed(1)}m 시작 ${MOVES[m.move].startup} 전체 ${m.ticks}`);
    // 클로의 갈고리는 때려서 밀지 않고 끌어오는 것이라 조금 더 멀리 뻗는다
    const limit = m.kind === '필살기' ? MAX.필살기 : m.shot ? MAX.shot : MOVES[m.move].moveSpeed > 0 ? MAX.dash : m.move === 'clHook' ? 4 : MAX[m.kind];
    if (m.max > limit) broken.push(`${a.name} ${m.move}: ${m.max.toFixed(1)}m 까지 닿는다 (한도 ${limit}m)`);
    if (m.near > 0.9) broken.push(`${a.name} ${m.move}: ${m.near.toFixed(1)}m 안쪽의 상대를 지나친다`);
    // 여러 발을 한 번에 쏘아도 한 사람은 한 발만 맞는다. 되돌아오는 무기는 돌아오며 한 번 더 맞힌다
    const once = FP_RULES.traits[acc]?.comeback ? 2 : 1;
    if (m.shot && m.kind !== '필살기' && m.hits > once) broken.push(`${a.name} ${m.move}: 한 번 쏜 것에 한 사람이 ${m.hits}번 맞는다 (한도 ${once}번)`);
  }
}
console.log('\n악세서리   약공    강공    기술    필살기  약공 초당피해  강공 한 방  강공으로 넘어뜨리나');
for (const r of [...rows].sort((x, y) => x.light - y.light)) console.log(`${r.name.padEnd(6)}\t${r.light.toFixed(1)}m\t${r.heavy.toFixed(1)}m\t${r.special.toFixed(1)}m\t${r.finisher.toFixed(1)}m\t${r.dps.toFixed(0)}\t${r.blow.toFixed(0)}\t${r.down ? `예 ${r.far.toFixed(1)}m` : '아니오'}`);

// 약공이 멀리 닿는 무기(쏘는 것 포함)는 짧은 어느 무기보다 시간당 피해가 작고, 쏘는 것이 아니면 강공으로 넘어뜨리지도 못해야 한다
const short = rows.filter((r) => r.light <= SHORT), long = rows.filter((r) => r.light >= LONG);
const weakest = Math.min(...short.map((r) => r.dps));
for (const r of long) if (r.dps >= weakest) broken.push(`${r.name}: 약공이 ${r.light.toFixed(1)}m 까지 닿는데 초당 피해 ${r.dps.toFixed(1)} 이 짧은 무기(${weakest.toFixed(1)})보다 작지 않다`);
for (const r of long) if (!r.shot && r.down) broken.push(`${r.name}: 긴 무기인데 모으지 않은 강공으로 넘어뜨린다`);
console.log(broken.length ? `\n어긴 것 ${broken.length}건\n  ${broken.join('\n  ')}` : `\n모두 지켰다 · 짧은 무기 ${short.length} · 긴 무기 ${long.length}`);
process.exitCode = broken.length ? 1 : 0;
