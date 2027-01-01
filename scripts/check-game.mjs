#!/usr/bin/env node
// source: docs/standards/game-standard.md
// 게임 하나를 실제 크롬에서 열어 최소 기준 가운데 도구로 판정되는 것을 잰다. 게임에 심을 코드는 없다.
//
//   node scripts/check-game.mjs <슬러그|폴더> [--start "CSS 선택자"] [--wait 초] [--limit 초] [--out 폴더]
//   node scripts/check-game.mjs --url http://127.0.0.1:8000/index.html
//   node scripts/check-game.mjs <슬러그> --live [--site https://game.1989v.com]   배포된 상세 화면에서 플레이 버튼부터 눌러 본다
//
// 결과는 통과 · 실패 · 못 잼 셋이다. 「못 잼」은 통과가 아니다 — 스크린샷을 보고 사람이 판정한다.
// 「공용」은 lib/ 가 그린 것이라 그 게임의 실패로 세지 않는다. --limit 은 화면 하나에 쓰는 시간의 상한이다.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { gzipSync } from 'node:zlib';
import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { launchChrome, Page, serveDir, sleep } from '../docs/standards/game-forge/template/forge/cdp.mjs';

const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PUBLIC = path.join(REPO, 'portal-fe/public');
const LIMIT = { button: 44, text: 11, overlap: 2, portraitCanvas: 0.4, frame: 400, firstLoadMB: 10 };
const VIEWS = [
  { id: 'desktop', name: 'PC 1280×720', width: 1280, height: 720 },
  { id: 'portrait', name: '세로 390×844', width: 390, height: 844, mobile: true, dpr: 2 },
  { id: 'landscape', name: '가로 844×390', width: 844, height: 390, mobile: true, dpr: 2 },
];

const argv = process.argv.slice(2);
const opt = (name, fallback) => { const i = argv.indexOf(name); return i < 0 ? fallback : argv.splice(i, 2)[1]; };
const flag = (name) => { const i = argv.indexOf(name); return i >= 0 && !!argv.splice(i, 1); };
const live = flag('--live');
const site = opt('--site', 'https://game.1989v.com');
const url = opt('--url');
const startSelector = opt('--start');
const waitMs = Number(opt('--wait', 3)) * 1000;
const limitMs = Number(opt('--limit', 180)) * 1000;
const outArg = opt('--out');
const target = argv[0];
if (!url && !target) { console.error('사용: node scripts/check-game.mjs <슬러그|폴더> [--start 선택자] [--wait 초] [--limit 초] [--out 폴더]'); process.exit(2); }

const dir = url || live ? null : [path.join(PUBLIC, 'games', target), path.resolve(target)].find((d) => fs.existsSync(path.join(d, 'index.html')));
if (!url && !live && !dir) { console.error(`index.html 을 찾지 못했다: ${target}`); process.exit(2); }
const name = live ? target : dir ? path.basename(dir) : new URL(url).pathname.split('/').filter(Boolean).at(-2) ?? 'game';
const out = outArg ? path.resolve(outArg) : path.join(os.tmpdir(), 'check-game', name);

// 페이지 안에서 돈다. 화면에 실제로 보이는 글자와 누를 것만 모아 크기와 겹침을 잰다.
function measure(limit, startSelector, seek) {
  const W = innerWidth, H = innerHeight;
  const probe = document.createElement('style');
  probe.textContent = '*{pointer-events:auto!important}'; // 클릭을 통과시키는 HUD 도 elementsFromPoint 에 잡히게
  document.head.append(probe);
  const alpha = (c) => { const m = c.match(/[\d.]+/g) || []; return c === 'transparent' ? 0 : m.length === 4 ? +m[3] : 1; };
  const rendered = (el) => {
    if (getComputedStyle(el).visibility === 'hidden') return false;
    for (let n = el; n; n = n.parentElement) { const c = getComputedStyle(n); if (c.display === 'none' || +c.opacity < 0.15) return false; }
    return true;
  };
  const onTop = (el, x, y) => {
    for (const e of document.elementsFromPoint(x, y)) {
      if (e === el || el.contains(e)) return true;
      if (e.contains(el)) continue;
      if (e.tagName === 'CANVAS' || e.tagName === 'IMG' || alpha(getComputedStyle(e).backgroundColor) >= 0.85) return false;
    }
    return false;
  };
  // 화면을 덮는 창. 창 위의 글자와 그 아래 HUD 는 일부러 겹친 것이라 겹침으로 세지 않는다
  const sheet = (el) => {
    for (let n = el; n && n !== document.body; n = n.parentElement) {
      const r = n.getBoundingClientRect(), c = getComputedStyle(n);
      if (r.width * r.height >= W * H * 0.35 && (c.backgroundImage !== 'none' || alpha(c.backgroundColor) > 0.3)) return n;
    }
    return null;
  };
  const items = [];
  const add = (kind, el, r, label, extra = {}) => {
    const x = (Math.max(0, r.left) + Math.min(W, r.right)) / 2, y = (Math.max(0, r.top) + Math.min(H, r.bottom)) / 2;
    if (r.right <= 0 || r.bottom <= 0 || r.left >= W || r.top >= H || r.right - r.left < 2 || r.bottom - r.top < 2) return;
    if (rendered(el) && onTop(el, x, y)) items.push({ kind, el, label, l: r.left, t: r.top, r: r.right, b: r.bottom, sheet: sheet(el), ...extra });
  };
  const TAG = 'button,a[href],input:not([type=hidden]),select,textarea,[role=button]';
  const pointer = (el) => el && getComputedStyle(el).cursor === 'pointer';
  // div 로 만든 버튼은 손가락 커서로 알아본다. 커서는 자식에게 물려지므로 맨 바깥 것만 센다
  const clickable = [...document.body.querySelectorAll('*')].filter((el) => el.matches(TAG) || (el.tagName !== 'CANVAS' && !el.closest(TAG) && !el.querySelector(TAG) && !el.closest('label') && pointer(el) && !pointer(el.parentElement)));
  const name = (el) => (el.innerText || el.getAttribute('aria-label') || el.id || el.tagName).trim().replace(/\s+/g, ' ').slice(0, 20);
  for (const el of clickable) {
    if (el.tagName === 'A' && getComputedStyle(el).display === 'inline') continue; // 문장 속 링크
    const box = (el.matches('input') && el.closest('label')) || el;
    add('button', el, box.getBoundingClientRect(), name(el));
  }
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const text = walker.currentNode.data.trim(), el = walker.currentNode.parentElement;
    if (!text || !el || el.closest('script,style,noscript,canvas,option')) continue;
    const range = document.createRange(); range.selectNodeContents(walker.currentNode);
    const box = el.getBoundingClientRect(), w = el.offsetWidth, h = el.offsetHeight;
    const scale = w && h ? Math.sqrt((box.width * box.height) / (w * h)) : 1; // 넓이로 구해야 화면을 90도 돌려 그리는 게임에서도 맞는다
    const turned = w && h && w !== h && (w > h) !== (box.width > box.height);
    const px = parseFloat(getComputedStyle(el).fontSize) * scale;
    for (const r of range.getClientRects()) {
      const x = (r.left + r.right) / 2, y = (r.top + r.bottom) / 2; // 글꼴마다 다른 위아래 여백을 빼고 글자 높이만 본다
      const glyph = turned ? { left: x - px * 0.4, right: x + px * 0.4, top: r.top, bottom: r.bottom } : { left: r.left, right: r.right, top: y - px * 0.4, bottom: y + px * 0.4 };
      add('text', el, glyph, text.replace(/\s+/g, ' ').slice(0, 24), { px });
    }
  }
  const overlaps = [];
  for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
    const a = items[i], b = items[j];
    if (a.el === b.el || a.el.contains(b.el) || b.el.contains(a.el) || a.sheet !== b.sheet) continue;
    const w = Math.min(a.r, b.r) - Math.max(a.l, b.l), h = Math.min(a.b, b.b) - Math.max(a.t, b.t);
    if (w >= limit.overlap && h >= limit.overlap) overlaps.push(`「${a.label}」×「${b.label}」 ${Math.round(w)}×${Math.round(h)}px`);
  }
  const KEYS = /WASD|방향키|스페이스|키보드|마우스|클릭|\b(Space|Shift|Ctrl|Enter|Esc|Tab)\b|(^|[^A-Za-z])[A-Z]( ?키|로 )/;
  const buttons = items.filter((i) => i.kind === 'button'), texts = items.filter((i) => i.kind === 'text');
  const canvas = [...document.querySelectorAll('canvas')].map((c) => c.getBoundingClientRect()).sort((a, b) => b.width * b.height - a.width * a.height)[0];
  const uniq = (list) => [...new Set(list)];
  probe.remove();
  const reachable = (i) => i.el.contains(document.elementFromPoint((i.l + i.r) / 2, (i.t + i.b) / 2)); // 열린 창 뒤에 비치는 버튼은 누를 수 없다
  const START = /시작|플레이|출발|이어|새로운|새 게임|혼자|start|play|continue/i;
  const start = startSelector ? items.find((i) => i.el.closest(startSelector)) : buttons.filter((b) => START.test(b.label) && !b.el.disabled && reachable(b))
    .sort((a, b) => (b.r - b.l) * (b.b - b.t) - (a.r - a.l) * (a.b - a.t))[0];
  // 눌렀던 시작 버튼이 도움말이나 설정 창 뒤에 그대로 남아 있으면 아직 게임에 들어간 것이 아니다
  const waiting = [...document.querySelectorAll('[data-check-start]')].some((el) => { const r = el.getBoundingClientRect(); return rendered(el) && r.width > 1 && r.right > 0 && r.bottom > 0 && r.left < W && r.top < H; });
  if (start) start.el.dataset.checkStart = '';
  // 첫 화면이 길어 시작 버튼이 아래에 있으면 거기까지 내린다
  const below = seek && !start && clickable.find((el) => (startSelector ? el.closest(startSelector) : START.test(name(el))) && !el.disabled && rendered(el) && el.getBoundingClientRect().width > 1);
  if (below) below.scrollIntoView({ block: 'center' });
  const pad = (i) => i.el.closest('#vt-root'); // lib/touch.js 가 그린 것은 게임에서 고칠 수 없다
  const small = buttons.filter((b) => Math.min(b.r - b.l, b.b - b.t) < limit.button - 0.5), tiny = texts.filter((t) => t.px < limit.text - 0.05);
  const size = (b) => `「${b.label}」 ${Math.round(b.r - b.l)}×${Math.round(b.b - b.t)}`, px = (t) => `「${t.label}」 ${t.px.toFixed(1)}px`;
  return {
    below: !!below, waiting, shared: uniq([...small.filter(pad).map(size), ...tiny.filter(pad).map(px)]),
    buttons: buttons.length, texts: texts.length,
    small: uniq(small.filter((b) => !pad(b)).map(size)),
    tiny: uniq(tiny.filter((t) => !pad(t)).map(px)),
    overlaps: uniq(overlaps),
    keys: uniq(texts.filter((t) => t.el.closest('kbd') || KEYS.test(t.label)).map((t) => `「${t.label}」`)),
    width: document.documentElement.scrollWidth,
    canvasHeight: canvas ? canvas.height / H : null,
    start: start && { x: (start.l + start.r) / 2, y: (start.t + start.b) / 2, label: start.label },
  };
}

const rows = [], full = {};
const add = (view, item, status, value) => rows.push({ view, item, status, value });
const list = (values) => (values.length ? values.slice(0, 4).join(', ') + (values.length > 4 ? ` 외 ${values.length - 4}` : '') : '');
const hash = (file) => createHash('sha1').update(fs.readFileSync(file)).digest('hex');

// 시작할 수 있을 때까지 받은 양. 로컬 서버는 압축하지 않으므로 nginx 가 gzip 으로 보내는 종류는 줄인 크기로 센다.
// 나눠 받는 게임은 시작할 수 있게 된 순간 performance.mark('ready') 를 남긴다. 그 뒤에 요청한 것은 나중에 받는 양이다
const packed = new Map();
function wireSize(r) {
  const file = root && path.join(root, decodeURIComponent(new URL(r.url).pathname));
  if (!file || !fs.existsSync(file)) return r.size;
  if (!packed.has(file)) packed.set(file, /\.(html|js|mjs|css|json|svg|txt|webmanifest)$/.test(file) ? gzipSync(fs.readFileSync(file)).length : fs.statSync(file).size);
  return packed.get(file);
}
async function firstLoad(page, view) {
  const seen = await page.eval(`({ ready: performance.getEntriesByName('ready', 'mark')[0]?.startTime ?? null, files: performance.getEntries().filter((e) => e.entryType === 'navigation' || e.entryType === 'resource').map((e) => ({ url: e.name, at: e.startTime, size: e.encodedBodySize })) })`);
  const files = [...new Map(seen.files.filter((f) => /^https?:/.test(f.url)).map((f) => [f.url, { ...f, mb: wireSize(f) / 1e6 }])).values()];
  const sum = (list) => list.reduce((n, f) => n + f.mb, 0);
  const first = files.filter((f) => seen.ready === null || f.at <= seen.ready), later = sum(files) - sum(first);
  const big = first.sort((a, b) => b.mb - a.mb).slice(0, 3).map((f) => `${path.basename(new URL(f.url).pathname)} ${f.mb.toFixed(1)}`);
  const over = sum(first) >= LIMIT.firstLoadMB;
  add(view, '받는 양', over ? '실패' : '통과', `시작까지 ${sum(first).toFixed(1)}MB (기준 ${LIMIT.firstLoadMB}MB 미만)${later > 0.05 ? `, 이어서 ${later.toFixed(1)}MB` : ''}${over ? `. 큰 것: ${big.join(', ')}` : ''}`);
}

async function press(page, view, point) {
  if (view.mobile) return page.send('Input.synthesizeTapGesture', { x: point.x, y: point.y });
  for (const type of ['mousePressed', 'mouseReleased']) await page.send('Input.dispatchMouseEvent', { type, x: point.x, y: point.y, button: 'left', clickCount: 1 });
}

async function play(page, view) {
  if (view.mobile) {
    const { width: w, height: h } = view;
    for (const dx of [40, -40]) {
      await page.touchStart([{ x: w * 0.18, y: h * 0.86 }]); await page.touchMove([{ x: w * 0.18 + dx, y: h * 0.86 }]);
      await sleep(700); await page.touchEnd();
    }
    await press(page, view, { x: w * 0.86, y: h * 0.88 }); await press(page, view, { x: w / 2, y: h / 2 });
    return;
  }
  for (const code of ['ArrowRight', 'KeyD', 'KeyC', 'KeyX', 'KeyZ', 'Space', 'ArrowUp', 'KeyJ']) { await page.keyDown(code); await sleep(300); await page.keyUp(code); }
  await press(page, view, { x: view.width / 2, y: view.height / 2 });
}

async function run(browser, view, address, landscapeOnly) {
  const page = await Page.open(browser, view);
  const outside = new Set(), apiErrors = [];
  const home = new URL(address).host;
  browser.on((m) => {
    if (m.sessionId !== page.sessionId || m.method !== 'Network.requestWillBeSent') return;
    const u = new URL(m.params.request.url);
    if (/^(https?|wss?):$/.test(u.protocol) && u.host !== home) outside.add(u.host);
  });
  try {
    await page.send('Storage.clearDataForOrigin', { origin: new URL(address).origin, storageTypes: 'all' }); // 앞 화면에서 남긴 저장이 첫 화면을 바꾼다
    await page.send('Page.addScriptToEvaluateOnNewDocument', { source: 'performance.setResourceTimingBufferSize(5000)' }); // 기본 250개를 넘으면 조용히 빠진다
    await page.navigate(address, { timeoutMs: 60000 });
    await sleep(waitMs);
    const shot = (n) => page.screenshot(path.join(out, `${view.id}-${n}.png`));
    const look = (seek = false) => page.eval(`(${measure})(${JSON.stringify(LIMIT)}, ${JSON.stringify(startSelector ?? null)}, ${seek})`);
    const first = await shot('1-first');
    const seen = [await look(true)];
    if (seen[0].below) { await sleep(300); seen.push(await look()); }
    await firstLoad(page, view);
    const pressed = [];
    for (let i = 0; i < 3; i++) {
      const point = seen.at(-1).start;
      if (!point && i) break;
      await press(page, view, point ?? { x: view.width / 2, y: view.height / 2 });
      pressed.push(point ? `「${point.label}」` : '화면 가운데');
      await sleep(1500);
      seen.push(await look());
    }
    const started = await shot('2-start');
    await play(page, view);
    await sleep(800);
    const played = await shot('3-play');
    seen.push(await look());

    // 시작 버튼을 눌러 그 버튼이 사라졌을 때만 게임에 들어갔다고 본다. 배경이 움직이는 첫 화면은 그림 비교로 못 가른다
    const last = seen.at(-1), entered = seen.some((s) => s.start) && !last.start && !last.waiting;
    const still = hash(first) === hash(started) && hash(started) === hash(played);
    const dead = !entered && pressed.length === 3 && pressed[0] !== '화면 가운데' && new Set(pressed).size === 1;
    add(view, '시작', entered ? '통과' : dead ? '실패' : '못 잼', dead ? `${pressed[0]} 를 세 번 눌러도 그 버튼이 그대로 있다`
      : `${pressed.join(' → ')} 누름${entered ? '' : last.waiting && !last.start ? '. 시작 버튼이 다른 창 뒤에 남아 있다. 스크린샷으로 본다' : still ? '. 화면이 그대로다' : '. 게임에 들어갔는지 스크린샷으로 본다'}`);
    const errors = page.consoleErrors.filter((e) => !/\/api\//.test(e) || !apiErrors.push(e));
    add(view, '콘솔 오류', errors.length ? '실패' : '통과', errors.length ? `${errors.length}건: ${errors[0].replace(/\s+/g, ' ').slice(0, 140)}` : `0건${apiErrors.length ? ` (로컬에 없는 API 응답 ${apiErrors.length}건 제외)` : ''}`);
    add(view, '외부 요청', outside.size ? '실패' : '통과', outside.size ? [...outside].join(', ') : '0건');

    const all = (key) => [...new Set(seen.flatMap((s) => s[key]))];
    const dom = Math.max(...seen.map((s) => s.buttons)), text = Math.max(...seen.map((s) => s.texts));
    const judge = (item, count, bad, good) => {
      if (bad.length) { full[`${view.name} | ${item}`] = bad; return add(view, item, '실패', list(bad)); }
      if (!count) return add(view, item, '못 잼', '캔버스 안에 그려져 있다 — 스크린샷으로 본다');
      add(view, item, entered ? '통과' : '못 잼', entered ? good : '첫 화면에서만 쟀다');
    };
    judge('글자와 버튼 겹침', text, all('overlaps'), '0건');
    if (view.mobile) {
      judge('버튼 크기', dom, all('small'), `${dom}개 모두 ${LIMIT.button}px 이상`);
      judge('글자 크기', text, all('tiny'), `모두 ${LIMIT.text}px 이상`);
      const shared = all('shared');
      if (shared.length) { full[`${view.name} | 공용 패드`] = shared; add(view, '공용 패드', '공용', `${list(shared)} — lib/touch.js 의 값이라 게임에서는 고치지 않는다`); }
      judge('키보드 안내', text, all('keys'), '없음');
      const overflow = Math.max(0, ...seen.map((s) => s.width - view.width)); // 휴대폰 크롬은 넘친 만큼 innerWidth 를 넓혀 보고한다
      add(view, '가로 넘침', overflow > 1 ? '실패' : '통과', `${overflow}px`);
    } else {
      const sound = await page.audioStats();
      const plays = sound.starts + sound.mediaPlays;
      add(view, '소리', plays ? '통과' : entered ? '실패' : '못 잼', `재생 ${plays}회`);
    }
    if (view.id === 'portrait') {
      const share = seen.at(-1).canvasHeight;
      const value = share === null ? '캔버스 없음' : `세로 화면의 ${Math.round(share * 100)}%`;
      add(view, '게임 화면 높이', share === null || landscapeOnly === undefined ? '못 잼' : landscapeOnly || share >= LIMIT.portraitCanvas ? '통과' : '실패', value + (landscapeOnly ? ' (가로 전용으로 선언됨)' : ''));
    }
  } catch (e) {
    add(view, '실행', '실패', e.message.split('\n')[0]);
  } finally {
    await page.close();
  }
}

// 상세 화면은 게임을 iframe 에 넣고 높이를 따로 정한다. 게임 파일을 직접 열어서는 그 높이를 못 잰다
async function runLive(browser, view) {
  const page = await Page.open(browser, view);
  const frame = `document.querySelector('iframe.game-stage-frame')`;
  try {
    await page.navigate(`${site}/games/${target}`, { timeoutMs: 60000 });
    let at = null;
    for (let i = 0; i < 40 && !at; i++) {
      await sleep(250);
      at = await page.eval(`(() => { const b = document.querySelector('.game-play-btn'); if (!b) return null; b.scrollIntoView({ block: 'center' }); const r = b.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; })()`);
    }
    if (!at) return add(view, '플레이 버튼', '실패', '상세 화면에 플레이 버튼이 없다');
    await sleep(300);
    await press(page, view, at);
    await sleep(waitMs + 3000);
    await page.screenshot(path.join(out, `${view.id}-live.png`));
    const seen = await page.eval(`(() => { const f = ${frame}; if (!f) return null; const r = f.getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height), title: f.contentDocument?.title ?? '' }; })()`);
    if (!seen) return add(view, '플레이 버튼', '실패', '눌러도 게임 틀이 생기지 않는다');
    add(view, '플레이 버튼', seen.title ? '통과' : '실패', seen.title ? `「${seen.title}」 이 열렸다` : '틀은 있는데 게임 문서가 비어 있다');
    const need = view.mobile ? Math.round(view.height * 0.9) : LIMIT.frame;
    add(view, '게임 틀 높이', seen.h >= need ? '통과' : '실패', `${seen.w}×${seen.h}px (기준 ${need}px 이상)`);
  } catch (e) {
    add(view, '실행', '실패', e.message.split('\n')[0]);
  } finally {
    await page.close();
  }
}

fs.mkdirSync(out, { recursive: true });
let landscapeOnly;
if (dir && fs.existsSync(path.join(dir, 'metadata.json'))) landscapeOnly = JSON.parse(fs.readFileSync(path.join(dir, 'metadata.json'), 'utf8')).orientation === 'LANDSCAPE';
if (dir?.startsWith(path.join(PUBLIC, 'games'))) {
  const lint = spawnSync('python3', [path.join(REPO, 'scripts/lint-game-mobile.py'), name, '--strict', '--quiet'], { encoding: 'utf8' });
  const codes = (lint.stdout.match(/\[[FW]\d+\][^\n]*/g) || []).map((s) => s.slice(0, 60));
  add({ name: '파일' }, '배선 검사', lint.status ? '실패' : '통과', list(codes) || 'lint-game-mobile.py --strict 통과');
}
const root = dir && (dir.startsWith(PUBLIC) ? PUBLIC : path.dirname(dir));
const server = dir ? await serveDir(root) : null;
const address = live ? site : url ?? server.url + path.relative(root, dir).split(path.sep).join('/') + '/index.html';
// 게임이 무한 반복에 빠지면 크롬이 답하지 않는다. 화면마다 크롬을 새로 띄우고 시간을 넘기면 크롬째 끈다
async function within(view, address) {
  const chrome = await launchChrome({ key: address });
  let timer;
  const late = new Promise((r) => { timer = setTimeout(r, limitMs, 'late'); });
  try {
    const done = await Promise.race([live ? runLive(chrome.browser, view) : run(chrome.browser, view, address, landscapeOnly), late]);
    if (done === 'late') add(view, '실행', '실패', `${limitMs / 1000}초 안에 끝나지 않았다. 게임이 멈췄거나 컴퓨터가 바쁘다. --limit 을 늘려 다시 돌린다`);
  } finally { clearTimeout(timer); await chrome.close(); }
}
try { for (const view of VIEWS) await within(view, address); } finally { server?.server.closeAllConnections(); server?.server.close(); }

const count = (s) => rows.filter((r) => r.status === s).length;
console.log(`${name}: 실패 ${count('실패')} · 못 잼 ${count('못 잼')} · 통과 ${count('통과')}   스크린샷 ${out}`);
fs.writeFileSync(path.join(out, 'result.json'), JSON.stringify({ rows: rows.map((r) => ({ ...r, view: r.view.name })), full }, null, 1));
for (const r of rows) console.log(`  ${r.status.padEnd(3)} ${r.view.name} | ${r.item} | ${r.value}`);
process.exitCode = count('실패') ? 1 : 0;
