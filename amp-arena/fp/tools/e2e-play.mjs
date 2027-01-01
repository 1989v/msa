// 사람이 하는 조작을 실제 키 이벤트로 넣어 본다. 마우스는 쓰지 않는다.
// 입력은 CDP 의 키 이벤트로만 넣고, 결과는 페이지가 내놓는 상태(window.__fp.game)에서 읽는다.
//   node tools/e2e-play.mjs [출력 폴더]
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { open, sleep, waitFrames } from './lib/browser.mjs';

const outDir = process.argv[2];
if (outDir) mkdirSync(outDir, { recursive: true });
const results = [];
const check = (name, ok, detail) => { results.push(ok); console.log(`${ok ? '통과' : '실패'}  ${name}  ${detail}`); };
const VK = { Enter: 13, Escape: 27, Space: 32, ArrowLeft: 37, ArrowUp: 38, ArrowRight: 39, ArrowDown: 40, ShiftLeft: 16, Backspace: 8 };
/** 같은 방향키를 두 번으로 치지 않게 띄우는 시간(ms). 게임의 두 번 누르기 창(350ms)보다 길다. */
const GAP = 380;
const keyOf = (code) => (code.startsWith('Key') ? code.slice(3).toLowerCase() : code === 'Space' ? ' ' : code === 'ShiftLeft' ? 'Shift' : code);

const fast = (ms) => ms >= 0 && ms <= 100;

/** 가운데 옥상의 빈 자리(서쪽 끝, 동쪽을 본다). 시작 자리는 건물 구석이라 벽에 막힌다. */
const OPEN = [-4, 0, 6.6, Math.PI / 2];

function tools(page) {
  /** 나를 빈 자리에 세우고, foe 를 주면 상대도 내 앞 foe 미터에 세운다. */
  const stand = async (foe) => {
    const [x, y, z, yaw] = OPEN;
    await page.evaluate(`window.__fp.put(${x}, ${y}, ${z}, ${yaw})`);
    if (foe) await page.evaluate(`window.__fp.put(${x + foe}, ${y}, ${z}, ${-yaw}, 1)`);
    await sleep(150);
  };
  const game = async () => (await page.state()).game;
  const send = (type, code) => page.send('Input.dispatchKeyEvent', { type, code, key: keyOf(code), windowsVirtualKeyCode: VK[code] ?? keyOf(code).toUpperCase().charCodeAt(0) });
  const down = (code) => send('keyDown', code);
  const up = (code) => send('keyUp', code);
  /** 여러 키를 거의 동시에 누르고, 누른 채로 둔다. */
  const together = async (...codes) => { for (const code of codes) await down(code); };
  const lift = async (...codes) => { for (const code of codes) await up(code); };
  const tap = async (code, ms = 40) => { await down(code); await sleep(ms); await up(code); };
  /** 상태가 조건을 만족할 때까지 걸린 시간(ms). 못 만족하면 -1. */
  const until = async (test, timeoutMs) => {
    const t0 = Date.now();
    while (Date.now() - t0 < timeoutMs) { if (test(await game())) return Date.now() - t0; await sleep(8); }
    return -1;
  };
  const shot = async (name) => { if (outDir) writeFileSync(join(outDir, name), Buffer.from((await page.send('Page.captureScreenshot', { format: 'png' })).data, 'base64')); };
  return { game, down, up, together, lift, tap, until, shot, stand };
}

let page, code = 0;
try {
  // 상대는 가만히 서 있게 둔다. 돌아다니면 스스로 떨어져 판이 도중에 끝날 때가 있다
  page = await open('bots=1&still=1&cam=first', { width: 1280, height: 720 });
  await waitFrames(page, 20);
  const { game, down, up, together, lift, tap, until, shot, stand } = tools(page);

  // 1. 고르는 화면: 방향키로 직업과 악세서리를 고르고 Enter 로 시작한다
  check('처음에 고르는 화면이 뜬다', (await game()).screen === 'select', (await game()).screen);
  await shot('1-select.png');
  const from = (await game()).style;
  for (let i = 0; i < 20 && (await game()).style !== 'heavy'; i++) { await tap('ArrowRight'); await sleep(40); }
  check('← → 로 직업을 고른다', (await game()).style === 'heavy', `${from} → ${(await game()).style}`);
  await tap('ArrowDown');
  for (let i = 0; i < 6 && (await game()).acc !== 'hammer'; i++) { await tap('ArrowRight'); await sleep(40); }
  check('↑ ↓ 로 줄을 옮겨 악세서리를 고른다', (await game()).acc === 'hammer', (await game()).acc);
  await shot('2-picked.png');
  await tap('Enter');
  check('Enter 로 판이 열린다', (await until((g) => g.screen === 'play', 1000)) >= 0, (await game()).screen);
  check('카운트다운 뒤 판이 시작된다', (await until((g) => g.phase === 'play', 8000)) >= 0, (await game()).phase);

  // 2. 걷기와 돌기
  await stand();
  const start = (await game()).me;
  await down('ArrowUp');
  check('↑ 를 누르면 100ms 안에 걷는다', fast(await until((g) => Math.hypot(g.me.x - start.x, g.me.z - start.z) > 0.02, 1000)), `${(await game()).me.state}`);
  await sleep(500);
  await up('ArrowUp');
  const walked = (await game()).me;
  check('0.5초 걸으면 1.5m 넘게 간다', Math.hypot(walked.x - start.x, walked.z - start.z) > 1.5, `${Math.hypot(walked.x - start.x, walked.z - start.z).toFixed(2)}m`);
  await down('ArrowRight');
  await sleep(300);
  await up('ArrowRight');
  const turned = Math.abs(((await game()).me.yaw - walked.yaw + Math.PI * 3) % (Math.PI * 2) - Math.PI);
  check('→ 를 0.3초 누르면 45도 넘게 돈다', turned > Math.PI / 4, `${(turned * 180 / Math.PI).toFixed(0)}도`);

  // 3. 약공 · 강공 · 막기 · 기술 · 점프 · 달리기
  await down('KeyC');
  const light = await until((g) => g.me.state === 'attack', 500);
  const lightMove = (await game()).me.move;
  await up('KeyC');
  check('C 를 누르면 100ms 안에 약공이 나간다', fast(light), `${light}ms ${lightMove}`);
  await shot('3-light.png');
  await until((g) => g.me.state === 'idle', 2000);
  await down('KeyX');
  const heavy = await until((g) => g.me.state === 'attack', 500);
  const heavyMove = (await game()).me.move;
  await up('KeyX');
  check('X 를 누르면 다른 동작의 강공이 나간다', fast(heavy) && heavyMove !== lightMove, `${heavy}ms ${heavyMove}`);
  await until((g) => g.me.state === 'idle', 2500);
  await together('KeyX', 'KeyC');
  const guard = await until((g) => g.me.state === 'guard', 500);
  await up('KeyC'); await sleep(200);
  const one = (await game()).me.state;
  await up('KeyX');
  const lowered = await until((g) => g.me.state !== 'guard', 500);
  check('X 와 C 를 같이 누르면 막고, 하나만 누르고 있어도 계속 막고, 둘 다 떼면 푼다', fast(guard) && one === 'guard' && fast(lowered), `막기 ${guard}ms, 하나만 ${one}, 풀림 ${lowered}ms`);
  await until((g) => g.me.state === 'idle', 1000);
  // 사람 손은 두 키를 똑같이 누르지 못한다. 강공이 이미 시작된 뒤에 둘째 키가 닿아도 막아야 한다
  await down('KeyX'); await sleep(50);
  const slipped = (await game()).me.state;
  await down('KeyC');
  const late = await until((g) => g.me.state === 'guard', 300);
  await lift('KeyX', 'KeyC');
  check('X 를 누르고 0.05초 뒤에 C 를 눌러도 강공을 거두고 막는다', slipped === 'attack' && fast(late), `C 를 누르기 전 ${slipped}, 막기 ${late}ms`);
  await until((g) => g.me.state === 'idle', 1000);
  await together('KeyZ', 'KeyX', 'KeyC');
  const special = await until((g) => g.me.state === 'special', 500);
  const specialMove = (await game()).me.move;
  await lift('KeyZ', 'KeyX', 'KeyC');
  check('Z X C 를 같이 누르면 악세서리의 기술이 나가고 다시 쓰기까지 기다린다', fast(special) && (await game()).me.cooldown > 0, `${special}ms ${specialMove} 남은 틱 ${(await game()).me.cooldown}`);
  await shot('4-skill.png');
  await until((g) => g.me.state === 'idle', 3000);
  await down('KeyV');
  check('V 로 뛴다', fast(await until((g) => g.me.state === 'jump', 500)), (await game()).me.state);
  await up('KeyV');
  await until((g) => g.me.state === 'idle' || g.me.state === 'walk', 2000);
  await down('ShiftLeft'); await down('ArrowUp');
  check('Shift 를 누른 채 걸으면 달린다', fast(await until((g) => g.me.state === 'run', 500)), (await game()).me.state);
  await up('ArrowUp'); await up('ShiftLeft');
  await until((g) => g.me.state === 'idle', 1000);
  await tap('ArrowUp', 50); await sleep(60); await down('ArrowUp');
  check('↑ 를 두 번 눌러도 달린다', fast(await until((g) => g.me.state === 'run', 500)), (await game()).me.state);
  await up('ArrowUp');
  await sleep(GAP);

  // 같은 방향키 두 번: 뒤로, 옆으로도 달린다. 옆으로 달릴 때는 화면이 돌지 않는다
  await until((g) => g.me.state === 'idle', 1000);
  await tap('ArrowDown', 50); await sleep(60); await down('ArrowDown');
  check('↓ 를 두 번 누르면 뒤로 달린다', fast(await until((g) => g.me.state === 'run', 500)), (await game()).me.state);
  await up('ArrowDown');
  await sleep(GAP);
  await until((g) => g.me.state === 'idle', 1000);
  await stand();
  const side0 = (await game()).me;
  await tap('ArrowLeft', 50); await sleep(60); await down('ArrowLeft');
  const sideRun = await until((g) => g.me.state === 'run', 500);
  await sleep(350);
  await up('ArrowLeft');
  const side1 = (await game()).me;
  // 첫 번째 짧은 누름(50ms)은 도는 데 쓰인다. 그 뒤로는 돌지 않아야 한다
  const sideTurn = Math.abs(((side1.yaw - side0.yaw + Math.PI * 3) % (Math.PI * 2)) - Math.PI) * 180 / Math.PI;
  // 왼쪽은 (cos yaw, -sin yaw) 쪽이다
  const leftward = (side1.x - side0.x) * Math.cos(side1.yaw) - (side1.z - side0.z) * Math.sin(side1.yaw);
  check('← 를 두 번 누르면 돌지 않고 왼쪽으로 달린다', fast(sideRun) && sideTurn < 25 && leftward > 1, `${sideRun}ms, 돈 각 ${sideTurn.toFixed(0)}도, 왼쪽으로 ${leftward.toFixed(2)}m`);
  await sleep(GAP);
  await until((g) => g.me.state === 'idle', 1000);
  const before = (await game()).me.yaw;
  await tap('KeyR');
  await sleep(400);
  const turnedBack = Math.abs(((((await game()).me.yaw - before + Math.PI * 3) % (Math.PI * 2)) - Math.PI)) * 180 / Math.PI;
  check('R 을 누르면 뒤로 돈다', turnedBack > 170, `${turnedBack.toFixed(0)}도`);

  // 4. 상자: 가장 가까운 상자까지 방향키로 가서 줍고 던진다
  const angle = (g, [x, z]) => { const want = Math.atan2(x - g.me.x, z - g.me.z); return ((want - g.me.yaw + Math.PI * 3) % (Math.PI * 2)) - Math.PI; };
  const nearest = (g) => g.crates.map((c) => ({ c, d: Math.hypot(c[0] - g.me.x, c[1] - g.me.z) })).sort((a, b) => a.d - b.d)[0];
  let reached = false;
  for (let i = 0; i < 60 && !reached; i++) {
    const g = await game();
    const near = nearest(g);
    if (!near || !g.me.alive) break;
    if (near.d < 1.1) { reached = true; break; }
    const off = angle(g, near.c);
    // yaw 가 줄어드는 쪽이 오른쪽이다
    if (Math.abs(off) > 0.25) await tap(off < 0 ? 'ArrowRight' : 'ArrowLeft', Math.min(260, Math.abs(off) * 250));
    else await tap('ArrowUp', Math.min(400, near.d * 110));
    await sleep(GAP); // 같은 방향키를 바로 이어 누르면 달리기가 된다
  }
  check('방향키로 상자 앞까지 간다', reached, reached ? '' : JSON.stringify((await game()).me));
  await tap('KeyC');
  check('상자 곁에서 C 로 든다', (await until((g) => g.me.holding >= 0, 800)) >= 0, `holding=${(await game()).me.holding}`);
  await sleep(150);
  await shot('5-carry.png');
  await tap('KeyX');
  check('든 채로 X 를 누르면 던진다', (await until((g) => g.me.holding < 0, 800)) >= 0, `holding=${(await game()).me.holding}`);

  // 주워 쓰는 물건: 발밑에 놓아 주고, 줍고 쓰고 던지는 것은 전부 키로 한다
  const prompt = () => page.evaluate(`document.querySelector('.hud .prompt')?.textContent ?? ''`);
  const grab = async (kind) => {
    await sleep(500);
    await page.evaluate(`window.__fp.drop('${kind}')`);
    await sleep(120);
    const offer = await prompt();
    await tap('KeyC');
    await until((g) => g.me.tool === kind, 600);
    await sleep(120);
    return { offer, tool: (await game()).me.tool, use: await prompt() };
  };
  const bat = await grab('bat');
  check('물건 곁에서 C 로 줍고, 이름과 쓰는 법이 뜬다', bat.tool === 'bat' && bat.offer.includes('야구 방망이') && bat.use.includes('휘두르기'), `「${bat.offer}」 → 「${bat.use}」`);
  await tap('KeyC');
  check('방망이를 쥐고 C 를 누르면 휘두른다', (await until((g) => g.me.move === 'batSwing', 400)) >= 0, `${(await game()).me.move}`);
  await sleep(700);
  await together('KeyX');
  await sleep(50);
  await together('KeyC');
  const shielded = await until((g) => g.me.state === 'guard', 400);
  await sleep(150);
  check('물건을 쥔 채 X+C 를 누르면 던지지 않고 막는다', shielded >= 0 && (await game()).me.tool === 'bat', `${(await game()).me.state}, 쥔 것 ${(await game()).me.tool}`);
  await lift('KeyX', 'KeyC');
  await sleep(300);
  await tap('KeyX');
  check('방망이를 쥐고 X 를 누르면 던진다', (await until((g) => g.me.holding < 0, 600)) >= 0, `쥔 것 ${(await game()).me.tool}`);
  const gun = await grab('pistol');
  await tap('KeyC');
  const fired = await until((g) => g.me.left === 5, 600);
  check('권총을 쥐고 C 를 누르면 쏘고 한 발 준다', gun.tool === 'pistol' && fired >= 0, `남은 ${(await game()).me.left}발, ${fired}ms`);
  await tap('KeyF');
  check('F 를 누르면 내려놓는다', (await until((g) => g.me.holding < 0, 500)) >= 0, `쥔 것 ${(await game()).me.tool}`);
  await stand();
  await grab('drink');
  await tap('KeyC');
  await until((g) => g.me.holding < 0, 1000);
  const gear = await page.evaluate(`document.querySelector('.hud .gear .name')?.textContent ?? ''`);
  check('에너지 음료를 마시면 없어지고 빨라진 시간이 보인다', (await game()).me.holding < 0 && gear.includes('빨라짐'), `「${gear}」`);

  // 5. 멈춤
  await tap('Escape');
  check('Esc 로 멈춘다', (await until((g) => g.screen === 'paused', 500)) >= 0, (await game()).screen);
  const frozen = (await game()).tick;
  await sleep(300);
  check('멈춘 동안 판이 나아가지 않는다', (await game()).tick === frozen, `${frozen} → ${(await game()).tick}`);
  await tap('Enter');
  check('Enter 로 이어서 한다', (await until((g) => g.screen === 'play', 500)) >= 0, (await game()).screen);
  await page.evaluate("window.dispatchEvent(new Event('blur'))");
  check('다른 창으로 가면 저절로 멈춘다', (await until((g) => g.screen === 'paused', 500)) >= 0, (await game()).screen);
  await tap('Enter');
  await until((g) => g.screen === 'play', 500);
} catch (e) {
  console.error(e.message);
  code = 1;
} finally {
  for (const line of (page?.logs ?? []).filter((l) => !l.includes('[vite]'))) console.log(line);
  await page?.close();
}

// 연타와 타격: 가만히 서 있는 상대 하나를 두고 파이터 맨손으로 한다
page = undefined;
try {
  page = await open('bots=1&still=1&style=fighter&acc=none&cam=first', { width: 1280, height: 720 });
  await waitFrames(page, 20);
  const { game, down, up, together, lift, tap, until, shot, stand } = tools(page);
  await tap('Enter');
  await until((g) => g.phase === 'play', 8000);
  await stand(5);
  /** ms 동안 지켜보며 나온 동작 이름을 차례로 모으고, 화면에 실제로 나간 값을 함께 잰다. */
  const watch = async (ms, seen, during) => {
    const t0 = Date.now();
    while (Date.now() - t0 < ms) {
      const g = await game();
      if (g.me.move && seen[seen.length - 1] !== g.me.move) seen.push(g.me.move);
      during?.(g);
      await sleep(6);
    }
  };

  // 1. C 연타: 잽 → 스트레이트 → 발차기. 발차기는 발이 화면에 들어와야 한다
  const light = [];
  let footSeen = null, kickPitch = 0;
  for (let i = 0; i < 6; i++) {
    await down('KeyC'); await watch(45, light); await up('KeyC');
    await watch(85, light, (g) => { if (g.me.move === 'kick1') { if (g.foot) footSeen = g.foot; kickPitch = Math.min(kickPitch, g.pitch); } });
  }
  await watch(700, light, (g) => { if (g.me.move === 'kick1') { if (g.foot) footSeen = g.foot; kickPitch = Math.min(kickPitch, g.pitch); } });
  check('C 를 연타하면 잽 → 스트레이트 → 발차기로 이어진다', light.slice(0, 3).join(' ') === 'jab straight kick1', light.join(' → '));
  check('발차기 때 고개를 숙이고 발이 화면에 들어온다', !!footSeen && kickPitch < -10, `고개 ${kickPitch.toFixed(0)}도, 발 ${footSeen ? footSeen.map((v) => v.toFixed(2)).join(',') : '화면 밖'}`);
  await until((g) => g.me.state === 'idle', 2000);

  // 2. 약공 두 번 뒤 곧바로 강공: 박자보다 일찍 눌러도 마무리 타가 나간다
  const mixed = [];
  await tap('KeyC'); await watch(120, mixed); await tap('KeyC'); await watch(160, mixed); await tap('KeyX'); await watch(1500, mixed);
  check('약공 두 번 뒤 곧바로 X 를 눌러도 강공 마무리가 나간다', mixed.join(' ') === 'jab straight haymaker', mixed.join(' → '));
  await until((g) => g.me.state === 'idle', 2000);

  // 3. 뛰어서 강공: 날아차기. 아래를 내려다보고 발이 화면에 들어온다. 뛰어서 약공은 팔꿈치
  const air = [];
  let divePitch = 0, diveFoot = null;
  await tap('KeyV'); await watch(200, air);
  await tap('KeyX');
  await watch(900, air, (g) => { if (g.me.move === 'jumpKick') { divePitch = Math.min(divePitch, g.pitch); if (g.foot) diveFoot = g.foot; } });
  check('파이터가 뛰어서 X 를 누르면 날아차기가 나간다', air.includes('jumpKick'), air.join(' → '));
  check('날아차기 때 아래를 내려다보고 발이 화면에 들어온다', divePitch < -20 && !!diveFoot, `고개 ${divePitch.toFixed(0)}도, 발 ${diveFoot ? diveFoot.map((v) => v.toFixed(2)).join(',') : '화면 밖'}`);
  await until((g) => g.me.state === 'idle', 2000);
  const elbow = [];
  await tap('KeyV'); await watch(200, elbow); await tap('KeyC'); await watch(500, elbow);
  check('파이터가 뛰어서 C 를 누르면 팔꿈치로 친다', elbow.includes('airElbow'), elbow.join(' → '));
  await until((g) => g.me.state === 'idle', 2000);
  // 두 키를 한꺼번에 누를 때: 공격 키가 먼저 닿아도 땅에서 치지 않고 뛰어서 친다
  for (const [name, key, move] of [['V 와 C', 'KeyC', 'airElbow'], ['V 와 X', 'KeyX', 'jumpKick']]) {
    const seen = [];
    await together(key, 'KeyV'); await watch(60, seen); await lift(key, 'KeyV'); await watch(700, seen);
    // 먼저 닿은 키의 동작이 잠깐 시작됐다가 거둬지는 것은 괜찮다. 끝까지 나간 것은 뛰어서 치는 공격이어야 한다
    check(`${name} 를 같이 누르면 뛰어서 친다`, seen.at(-1) === move, seen.join(' → '));
    await until((g) => g.me.state === 'idle', 2000);
  }

  // 4. 서 있는 상대에게 가서 연타: 이어서 맞히면 연타 수가 오른다
  const angleTo = (g, [x, z]) => ((Math.atan2(x - g.me.x, z - g.me.z) - g.me.yaw + Math.PI * 3) % (Math.PI * 2)) - Math.PI;
  await stand(3);
  let best = 0, hitShot = false;
  const t0 = Date.now();
  while (Date.now() - t0 < 40000 && best < 3) {
    const g = await game();
    const foe = g.foes[0];
    if (!foe || !g.me.alive) break;
    const off = angleTo(g, foe), d = Math.hypot(foe[0] - g.me.x, foe[1] - g.me.z);
    if (g.combo > best) { best = g.combo; if (!hitShot && best >= 2) { await shot('7-combo.png'); hitShot = true; } }
    if (Math.abs(off) > 0.2) { await tap(off < 0 ? 'ArrowRight' : 'ArrowLeft', Math.min(240, Math.abs(off) * 250)); await sleep(GAP); }
    else if (d > 1.5) { await tap('ArrowUp', Math.min(400, (d - 1.2) * 150)); await sleep(GAP); }
    else await tap('KeyC', 40);
    await sleep(60);
  }
  const shown = await page.evaluate(`getComputedStyle(document.querySelector('.hud .combo')).opacity + ' ' + document.querySelector('.hud .combo').textContent`);
  check('서 있는 상대를 이어서 맞히면 연타 수가 오른다', best >= 3, `${best}연타, 화면 표시 「${shown}」`);

  // 5. 옆에 있는 상대: 방향키를 누른 채 치면 그쪽으로 바로 돌아서 맞힌다
  await sleep(2600); // 연타 수가 지워지고 상대가 일어날 때까지
  let set = false;
  for (let i = 0; i < 60 && !set; i++) {
    const g = await game(), foe = g.foes[0];
    if (!foe) break;
    const off = angleTo(g, foe), d = Math.hypot(foe[0] - g.me.x, foe[1] - g.me.z);
    if (d > 1.5) { if (Math.abs(off) > 0.2) await tap(off < 0 ? 'ArrowRight' : 'ArrowLeft', Math.min(240, Math.abs(off) * 250)); else await tap('ArrowUp', Math.min(400, (d - 1.2) * 150)); await sleep(GAP); continue; }
    // 상대가 왼쪽 옆(60~130도)에 오도록 오른쪽으로 돈다
    if (off > 1.05 && off < 2.3) { set = true; break; }
    await tap('ArrowRight', 300); await sleep(GAP);
  }
  await until((g) => g.combo === 0, 3000);
  const g0 = await game(), offBefore = g0.foes[0] ? angleTo(g0, g0.foes[0]) * 180 / Math.PI : 0;
  await down('ArrowLeft'); await tap('KeyC', 40);
  const sideHit = await until((g) => g.combo > 0, 700);
  await sleep(250); // 키를 계속 누르고 있어도 지나쳐 돌지 않아야 한다
  const g1 = await game(), offAfter = g1.foes[0] ? angleTo(g1, g1.foes[0]) * 180 / Math.PI : 999;
  await up('ArrowLeft');
  check('← 를 누른 채 치면 왼쪽 상대에게 돌아서 맞힌다', set && sideHit >= 0 && Math.abs(offAfter) < 20, `상대가 있던 쪽 ${offBefore.toFixed(0)}도 → 친 뒤 ${offAfter.toFixed(0)}도, ${sideHit}ms`);
} catch (e) {
  console.error(e.message);
  code = 1;
} finally {
  for (const line of (page?.logs ?? []).filter((l) => !l.includes('[vite]'))) console.log(line);
  await page?.close();
}

// 넘어질 때: 가만히 서서 봇에게 맞는다. 고개가 하늘로 젖혀지지 않고, V 로 바로 일어난다
page = undefined;
try {
  page = await open('bots=7&style=heavy&acc=none&cam=first', { width: 1280, height: 720 });
  await waitFrames(page, 20);
  const { game, down, up, together, lift, tap, until, shot, stand } = tools(page);
  await tap('Enter');
  let highest = 0, risen = -1, falls = 0, missed = 0;
  let placed = false;
  const seen = {}; // 넘어지지 않았다면 그동안 무엇을 하고 있었는지
  const t0 = Date.now();
  while (Date.now() - t0 < 100000 && risen < 0) {
    const g = await game();
    const key = `${g.screen}/${g.phase}/${g.me.state}`;
    seen[key] = (seen[key] ?? 0) + 1;
    if (g.screen === 'select') missed++; // 시작 키가 들어가지 않았다
    if (g.screen !== 'play') { placed = false; await tap('Enter'); await sleep(200); continue; }
    // 구석에 가만히 있으면 아무도 오지 않는다. 떨어졌다가 구석으로 돌아왔을 때도 다시 가운데에 세운다
    const astray = g.me.state === 'idle' && Math.hypot(g.me.x - OPEN[0], g.me.z - OPEN[2]) > 5;
    if ((!placed || astray) && g.phase === 'play') { await stand(); placed = true; }
    if (['launched', 'thrown', 'down', 'getup'].includes(g.me.state)) highest = Math.max(highest, Math.abs(g.pitch));
    if (g.me.state === 'down' && g.me.alive) {
      falls++;
      // 첫 번째는 가만히 누워 저절로 일어날 때까지 고개를 계속 잰다. 두 번째에 키로 일어난다
      if (falls === 1) { await until((x) => { if (['down', 'getup'].includes(x.me.state)) highest = Math.max(highest, Math.abs(x.pitch)); return !['down', 'getup'].includes(x.me.state); }, 2000); continue; }
      // 가만히 두면 32틱(약 450ms)을 누워 있다. 그보다 확실히 빨라야 키로 일어난 것이다
      await down('KeyV');
      risen = await until((x) => x.me.state !== 'down', 1000);
      await up('KeyV');
      await shot('8-getup.png');
      continue;
    }
    await sleep(10);
  }
  check('넘어져도 고개가 15도 넘게 젖혀지지 않는다', falls > 0 && highest <= 15, `넘어진 횟수 ${falls}, 가장 큰 각 ${highest.toFixed(0)}도${missed ? `, 시작 키 다시 누름 ${missed}번` : ''}${falls ? '' : ` ${JSON.stringify(seen)}`}`);
  check('누워 있을 때 V 로 바로 일어난다', risen >= 0 && risen <= 250, `${risen}ms (가만히 있으면 약 450ms)`);
} catch (e) {
  console.error(e.message);
  code = 1;
} finally {
  await page?.close();
}

// 뒤에서 보는 시점: T 로 바꾸고, 누른 쪽으로 바로 움직이고, 옆에 있는 상대도 그 방향키를 누른 채 치면 맞는다
page = undefined;
try {
  page = await open('bots=1&still=1&style=fighter&acc=none&cam=first', { width: 1280, height: 720 });
  await waitFrames(page, 20);
  const { game, down, up, together, lift, tap, until, shot, stand } = tools(page);
  await tap('Enter');
  await until((g) => g.phase === 'play', 8000);
  await stand(4);
  await tap('KeyT');
  await sleep(500);
  const g0 = await game();
  check('T 를 누르면 뒤에서 보는 시점이 되고 내 몸이 화면에 보인다', g0.cam === 'back' && !!g0.body && Math.abs(g0.body[0]) < 0.3, `${g0.cam}, 몸 ${g0.body ? g0.body.map((v) => v.toFixed(2)).join(',') : '화면 밖'}`);
  // 화면 기준 방향: 오른쪽은 (-cos yaw, sin yaw), 앞은 (sin yaw, cos yaw)
  const moved = (a, b, yaw) => ({ right: -(b.x - a.x) * Math.cos(yaw) + (b.z - a.z) * Math.sin(yaw), forward: (b.x - a.x) * Math.sin(yaw) + (b.z - a.z) * Math.cos(yaw) });
  const go = async (codes, ms) => { const a = (await game()).me; for (const c of codes) await down(c); await sleep(ms); for (const c of codes) await up(c); const g = await game(); return { ...moved(a, g.me, g.camYaw), camYaw: g.camYaw, state: g.me.state, yaw: g.me.yaw }; };
  const right = await go(['ArrowRight'], 350);
  const faces = Math.abs((((right.yaw - (right.camYaw - Math.PI / 2)) + Math.PI * 3) % (Math.PI * 2)) - Math.PI) * 180 / Math.PI;
  check('→ 를 누르면 화면은 그대로고 몸이 오른쪽을 보며 오른쪽으로 간다', right.right > 0.9 && Math.abs(right.forward) < 0.3 && faces < 10 && Math.abs(right.camYaw - g0.camYaw) < 0.01, `오른쪽 ${right.right.toFixed(2)}m, 앞 ${right.forward.toFixed(2)}m, 몸이 오른쪽에서 벗어난 각 ${faces.toFixed(0)}도`);
  await sleep(GAP);
  const diagonal = await go(['ArrowLeft', 'ArrowDown'], 350);
  check('← ↓ 를 같이 누르면 왼쪽 아래로 간다', diagonal.right < -0.6 && diagonal.forward < -0.6, `오른쪽 ${diagonal.right.toFixed(2)}m, 앞 ${diagonal.forward.toFixed(2)}m`);
  await sleep(GAP);
  await tap('ArrowRight', 50); await sleep(60); await down('ArrowRight');
  check('같은 방향키를 두 번 누르면 달린다 (뒤에서 보는 시점)', fast(await until((g) => g.me.state === 'run', 500)), (await game()).me.state);
  await up('ArrowRight');
  await sleep(GAP);
  // 상대에게 화면 기준 여덟 방향으로 다가가서, 상대 쪽 방향키를 누른 채 친다
  const toward = (g) => { const [x, z] = g.foes[0]; const m = moved(g.me, { x, z }, g.camYaw); return [m.right > 0.35 ? 'ArrowRight' : m.right < -0.35 ? 'ArrowLeft' : null, m.forward > 0.35 ? 'ArrowUp' : m.forward < -0.35 ? 'ArrowDown' : null].filter(Boolean); };
  const t0 = Date.now();
  let best = 0;
  while (Date.now() - t0 < 30000 && best < 3) {
    const g = await game();
    if (!g.foes[0] || !g.me.alive) break;
    best = Math.max(best, g.combo);
    const d = Math.hypot(g.foes[0][0] - g.me.x, g.foes[0][1] - g.me.z), keys = toward(g);
    if (d > 1.5) { for (const k of keys) await down(k); await sleep(Math.min(300, (d - 1.2) * 160)); for (const k of keys) await up(k); await sleep(GAP); }
    else await tap('KeyC', 40);
    await sleep(40);
  }
  await shot('9-back.png');
  check('뒤에서 보는 시점에서도 다가가 이어 맞힌다', best >= 3, `${best}연타`);
  // Z 를 누르고 있으면 옆으로 걸어도 상대를 계속 본다
  await sleep(1500);
  const offFoe = (g) => Math.abs(((Math.atan2(g.foes[0][0] - g.me.x, g.foes[0][1] - g.me.z) - g.me.yaw + Math.PI * 3) % (Math.PI * 2)) - Math.PI) * 180 / Math.PI;
  const away = toward(await game()).includes('ArrowUp') ? 'ArrowDown' : 'ArrowUp';
  await down('KeyZ'); await down(away); await sleep(300);
  const locked = await game();
  await up('KeyZ'); await sleep(200);
  const loose = await game();
  await up(away);
  check('Z 를 누르고 있으면 걸으면서도 상대를 보고, 떼면 가는 쪽을 본다', offFoe(locked) < 12 && locked.me.state === 'walk' && offFoe(loose) > 60, `누를 때 ${offFoe(locked).toFixed(0)}도 (${locked.me.state}), 떼면 ${offFoe(loose).toFixed(0)}도`);
  await tap('KeyT');
  await sleep(200);
  check('T 를 다시 누르면 1인칭으로 돌아온다', (await game()).cam === 'first', (await game()).cam);
} catch (e) {
  console.error(e.message);
  code = 1;
} finally {
  for (const line of (page?.logs ?? []).filter((l) => !l.includes('[vite]'))) console.log(line);
  await page?.close();
}

// 주소에 아무것도 붙이지 않고 연 화면: 뒤에서 보는 시점으로 시작하고, 달리는 동안 방향을 바꿔도 달리기가 풀리지 않는다
page = undefined;
try {
  page = await open('bots=1&still=1&style=fighter&acc=none', { width: 1280, height: 720 });
  await waitFrames(page, 20);
  const { game, down, up, tap, until, shot, stand } = tools(page);
  await tap('Enter');
  await until((g) => g.phase === 'play', 8000);
  check('시점을 고르지 않으면 뒤에서 보는 시점이다', (await game()).cam === 'back', (await game()).cam);
  await stand();
  /** ms 동안 지켜보며 나온 상태를 모은다. */
  const states = async (ms) => { const seen = new Set(), t0 = Date.now(); while (Date.now() - t0 < ms) { seen.add((await game()).me.state); await sleep(6); } return [...seen]; };
  // 넓은 쪽(화면 위)으로 달리기 시작해 오른쪽 → 아래 → 왼쪽으로 돈다. 키는 겹쳐 누른다
  await tap('ArrowUp', 50); await sleep(60); await down('ArrowUp');
  await until((g) => g.me.state === 'run', 500);
  const seen = [], faced = [(await game()).me.yaw];
  for (const [from, to] of [['ArrowUp', 'ArrowLeft'], ['ArrowLeft', 'ArrowDown'], ['ArrowDown', 'ArrowUp']]) {
    await down(to); await sleep(60); await up(from);
    seen.push(...await states(160));
    faced.push((await game()).me.yaw);
  }
  const swung = faced.slice(1).map((y, i) => Math.round(Math.abs(((y - faced[i] + Math.PI * 3) % (Math.PI * 2)) - Math.PI) * 180 / Math.PI));
  check('달리면서 다른 방향키로 바꿔 눌러도 계속 달린다', seen.every((x) => x === 'run') && swung.every((d) => d > 60), `지나온 상태 ${[...new Set(seen)].join(' ')}, 바꿀 때마다 돈 각 ${swung.join('·')}도`);
  // 손가락을 떼고 바로 다른 키를 누를 때
  await up('ArrowUp'); await sleep(70); await down('ArrowDown');
  const again = await until((g) => g.me.state === 'run', 300);
  check('방향키를 떼고 바로 다른 방향키를 눌러도 이어서 달린다', fast(again), `${again}ms`);
  await up('ArrowDown');
  await sleep(GAP);
  await down('ArrowUp');
  const slow = await states(250);
  await up('ArrowUp');
  check('쉬었다가 한 번 누르면 걷는다', slow.includes('walk') && !slow.includes('run'), slow.join(' '));

  // 떨어지면 탈락하지 않고 체력을 잃은 채 돌아온다
  await until((g) => g.me.state === 'idle', 3000);
  const hp0 = (await game()).me.hp;
  await page.evaluate('window.__fp.put(-9.2, 0, 1, 0)'); // 두 건물 사이의 틈
  const fellAt = await until((g) => g.me.hp < hp0, 4000);
  const g9 = await game(), said = await page.evaluate("document.querySelector('.hud .feed').textContent");
  await shot('9-climb-back.png');
  const lost = Math.round(hp0 - g9.me.hp);
  check('떨어지면 체력을 잃고 옥상으로 돌아온다', fellAt >= 0 && g9.me.alive && g9.me.y > -0.1 && g9.screen === 'play' && said.includes(`떨어져서 체력 -${lost}`), `체력 ${hp0} → ${g9.me.hp}, 높이 ${g9.me.y.toFixed(1)}m, 「${said}」`);
} catch (e) {
  console.error(e.message);
  code = 1;
} finally {
  for (const line of (page?.logs ?? []).filter((l) => !l.includes('[vite]'))) console.log(line);
  await page?.close();
}

// 반격: 가드를 올리고 봇에게 맞아 주다가, 막은 직후에 뜨는 안내를 보고 친다
page = undefined;
try {
  page = await open('bots=7&style=fighter&acc=none', { width: 1280, height: 720 });
  await waitFrames(page, 20);
  const { game, down, up, together, lift, tap, until, shot, stand } = tools(page);
  await tap('Enter');
  const done = {};
  const t0 = Date.now();
  let blocks = 0, placed = false;
  const block = async () => { await up('KeyX'); await up('KeyC'); await sleep(20); await together('KeyX', 'KeyC'); };
  while (Date.now() - t0 < 120000 && !(done.KeyC && done.KeyX)) {
    const g = await game();
    if (g.screen !== 'play') { placed = false; await lift('KeyX', 'KeyC'); await tap('Enter'); await sleep(200); continue; }
    if (g.phase !== 'play') { await sleep(30); continue; }
    if (!placed) { await stand(); placed = true; }
    if (g.me.state === 'idle' || g.me.state === 'walk') await block();
    const prompt = await page.evaluate(`document.querySelector('.hud .prompt')?.textContent ?? ''`);
    if (!prompt.includes('반격') || g.me.state !== 'guard') { await sleep(8); continue; }
    blocks++;
    // 두 키를 누른 채 막고 있다가 하나를 뗐다 다시 누른다
    const key = done.KeyC ? 'KeyX' : 'KeyC', hp = (await game()).me.hp;
    await up(key); await sleep(20); await down(key);
    const ms = await until((x) => x.me.state === 'attack', 250);
    const now = (await game()).me;
    if (ms < 0) continue;
    if (key === 'KeyC') await shot('10-counter.png');
    done[key] = { move: now.move, ms, spent: hp - now.hp };
    await lift('KeyX', 'KeyC');
    await sleep(500);
  }
  await lift('KeyX', 'KeyC');
  const say = (d) => (d ? `${d.move} ${d.ms}ms, 쓴 체력 ${d.spent.toFixed(0)}` : `못 봄 (막은 횟수 ${blocks})`);
  check('막은 직후 C 를 다시 누르면 반격한다', done.KeyC?.move === 'counter', say(done.KeyC));
  check('막은 직후 X 를 다시 누르면 강공 마무리로 반격한다', done.KeyX?.move === 'haymaker', say(done.KeyX));
} catch (e) {
  console.error(e.message);
  code = 1;
} finally {
  for (const line of (page?.logs ?? []).filter((l) => !l.includes('[vite]'))) console.log(line);
  await page?.close();
}

// 진 뒤 다시 하기: 봇이 내 몸을 모는 판을 끝까지 두고, 결과 창에서 실제 Enter 키로 새 판을 연다
page = undefined;
try {
  page = await open('auto=1&bots=7', { width: 1280, height: 720 });
  await waitFrames(page, 20);
  const { game, tap, until, shot } = tools(page);
  const waited = await until((g) => g.screen === 'result', 150000);
  check('판이 끝나면 결과가 뜬다', waited >= 0, `${(waited / 1000).toFixed(0)}초`);
  const label = await page.evaluate(`document.querySelector('.hud .panel.on button')?.textContent ?? ''`);
  const reason = await page.evaluate(`document.querySelector('.hud .panel.on p')?.textContent ?? ''`);
  check('결과 창에 진 이유와 다시 하기 버튼이 보인다', label === '다시 하기' && reason.length > 0, `「${reason}」 「${label}」`);
  await shot('6-result.png');
  await tap('Enter');
  const again = await until((g) => g.screen === 'play' && g.phase === 'countdown', 3000);
  check('Enter 를 누르면 2초 안에 새 판이 열린다', again >= 0 && again <= 2000, `${again}ms`);
} catch (e) {
  console.error(e.message);
  code = 1;
} finally {
  await page?.close();
}
if (results.includes(false)) code = 1;
console.log(`${results.filter(Boolean).length}/${results.length} 통과`);
process.exit(code);
