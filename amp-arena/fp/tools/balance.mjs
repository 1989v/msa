// 1인칭판 밸런스: 봇 8명 판을 여러 번 돌려 직업·악세서리별 KO·피해를 「든 수」로 나눠 본다.
// 기존 아레나의 tools/balance.mjs 와 같은 집계이고, 1인칭판의 맵과 조정값(src/game/tuning.ts)을 쓴다.
//   node --experimental-strip-types fp/tools/balance.mjs [판 수=24] [초=90] [--base]     (--base 는 조정값 없이)
import { World, botInput, newBotMemory, randomLoadout, makeRng, STYLE_IDS, ACCESSORY_IDS, MAX_PLAYERS, MOVES, tuneMoves, tuneRules, tuneShots, BARREL_HIT, BOMB_HIT, CRATE_HIT } from '../../shared/src/index.ts';
import { BLAST, FP_RULES, SHOTS, movePatch } from '../src/game/tuning.ts';

const args = process.argv.slice(2).filter((a) => !a.startsWith('--'));
const base = process.argv.includes('--base');
const matches = Number(args[0] ?? 24), seconds = Number(args[1] ?? 90);
if (!base) { tuneMoves(movePatch(MOVES)); tuneShots(SHOTS); tuneRules(FP_RULES); Object.assign(BARREL_HIT, BLAST.barrel); Object.assign(BOMB_HIT, BLAST.bomb); Object.assign(CRATE_HIT, BLAST.crate); }
const MAPS = ['downtown', 'rooftop'];
const agg = (ids) => Object.fromEntries(ids.map((id) => [id, { held: 0, kos: 0, deaths: 0, dmg: 0, wins: 0 }]));
const byStyle = agg(STYLE_IDS), byAcc = agg(ACCESSORY_IDS), byPair = {};
// 표를 읽기 전에 사망 원인부터 본다. 자멸이 많으면 표는 무기가 아니라 봇의 길찾기를 재고 있다
const cause = { hit: 0, koFall: 0, selfFall: 0 };
let ticks = 0;
const t0 = performance.now();
for (let m = 0; m < matches; m++) {
  const seed = 1000 + m * 7919;
  const w = new World({ mapId: MAPS[m % MAPS.length], modeId: 'ffa_dm', seconds, seed });
  const rng = makeRng(seed ^ 0x5bd1e995);
  const mems = [], startAcc = [];
  for (let i = 0; i < MAX_PLAYERS; i++) {
    const { style, acc } = randomLoadout(rng);
    const p = w.addPlayer(i, `봇${i}`, 0, acc, true, style);
    startAcc[i] = p.acc; // 시작 장비로 센다. 판 끝의 장비는 KO 로 떨어뜨리고 주운 결과다
    mems[i] = newBotMemory(w.rng);
  }
  let ranking = null;
  for (let t = 0; t < (seconds + 10) * 60 && !ranking; t++) {
    const inputs = [];
    for (let i = 0; i < MAX_PLAYERS; i++) inputs[i] = botInput(w, w.players[i], mems[i]);
    for (const e of w.step(inputs)) {
      if (e.t === 'end') ranking = e.ranking;
      else if (e.t === 'ko') cause[e.a >= 0 ? (e.cause === 'fall' ? 'koFall' : 'hit') : 'selfFall']++;
    }
    ticks++;
  }
  if (!ranking) { console.log(`${m}번째 판이 끝나지 않았다`); continue; }
  for (const r of ranking) {
    const p = w.players[r.id], pair = `${p.style}/${startAcc[r.id]}`;
    byPair[pair] ??= { held: 0, kos: 0, deaths: 0, dmg: 0, wins: 0 };
    for (const a of [byStyle[p.style], byAcc[startAcc[r.id]], byPair[pair]]) { a.held++; a.kos += r.kos; a.deaths += r.deaths; a.dmg += r.dmg; if (r.rank === 1) a.wins++; }
  }
}
const table = (title, a) => {
  const rows = Object.entries(a).filter(([, v]) => v.held > 0).map(([id, v]) => ({ id, held: v.held, ko: v.kos / v.held, death: v.deaths / v.held, dmg: v.dmg / v.held, win: v.wins / v.held }));
  const meanKo = rows.reduce((s, r) => s + r.ko, 0) / rows.length, meanDmg = rows.reduce((s, r) => s + r.dmg, 0) / rows.length;
  console.log(`\n${title} (판당 평균, 든 수로 나눔)`);
  console.log('                    든 수  KO/판  KO비  데스/판  피해/판 피해비  우승률');
  for (const r of rows.sort((x, y) => y.ko - x.ko)) console.log(`${r.id.padEnd(20)} ${String(r.held).padStart(4)}  ${r.ko.toFixed(2).padStart(5)}  ${(r.ko / meanKo).toFixed(2)}   ${r.death.toFixed(2).padStart(5)}   ${r.dmg.toFixed(0).padStart(5)}  ${(r.dmg / meanDmg).toFixed(2)}   ${(r.win * 100).toFixed(0).padStart(3)}%`);
  const out = rows.filter((r) => r.ko / meanKo > 1.3 || r.ko / meanKo < 0.7);
  console.log(out.length ? `  KO 비가 ±30% 밖: ${out.map((r) => `${r.id} ${(r.ko / meanKo).toFixed(2)}`).join(', ')}` : '  KO 비 전부 ±30% 안');
};
const deaths = cause.hit + cause.koFall + cause.selfFall;
console.log(`${base ? '조정값 없이' : '1인칭판 조정값'} · ${matches}판 · ${seconds}초 · ${((performance.now() - t0) / 1000).toFixed(1)}s`);
console.log(`사망 ${deaths} (판당 ${(deaths / matches).toFixed(1)}): 맞아서 ${((cause.hit / deaths) * 100).toFixed(0)}% · 밀려 떨어져서 ${((cause.koFall / deaths) * 100).toFixed(0)}% · 스스로 떨어져서 ${((cause.selfFall / deaths) * 100).toFixed(0)}%`);
if (cause.selfFall / deaths > 0.15) console.log('  스스로 떨어진 것이 15% 를 넘는다. 아래 표는 무기가 아니라 봇의 길찾기를 재고 있다');
table('직업', byStyle);
table('악세서리', byAcc);
table('직업/악세서리', byPair);
console.log('\n악세서리는 직업 전용이라 직업 표와 악세서리 표는 같은 사람을 두 번 센다. 무기의 몫은 같은 직업의 맨손과 비교해서 본다.');
