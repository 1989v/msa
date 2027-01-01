// 개발 서버와 헤드리스 크롬을 띄워 탭 하나를 CDP 로 다룬다. 크롬은 이 기기의 GPU(WebGPU)로 그린다.
// 끝나면 close() 가 둘 다 끈다. 밖에서 끊겨도 크롬을 남기지 않는다.
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';

const CHROME = process.env.CHROME_BIN ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

/** @returns {Promise<{ send: Function, evaluate: Function, state: Function, logs: string[], close: Function }>} */
export async function open(query, { width = 1920, height = 1080, uncapped = false } = {}) {
  const root = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..');
  const server = await createServer({ root, logLevel: 'error', server: { host: '127.0.0.1', port: 0 } });
  await server.listen();
  const url = `http://127.0.0.1:${server.httpServer.address().port}/?${query}`;
  const profile = mkdtempSync(join(process.env.CLAUDE_SCRATCHPAD ?? tmpdir(), 'fp-shot-'));
  const port = 9300 + Math.floor(Math.random() * 90);
  const chrome = spawn(CHROME, [
    '--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, '--no-first-run', '--no-default-browser-check',
    `--window-size=${width},${height}`, '--hide-scrollbars', '--mute-audio', '--enable-unsafe-webgpu', '--enable-features=WebGPU',
    '--use-angle=metal', '--ignore-gpu-blocklist', '--disable-background-timer-throttling', '--disable-renderer-backgrounding',
    // 주사율 상한을 풀면 프레임 여유를 잴 수 있다 (60 에서 막히면 여유가 얼마인지 알 수 없다)
    ...(uncapped ? ['--disable-frame-rate-limit', '--disable-gpu-vsync'] : []), 'about:blank',
  ], { stdio: 'ignore' });
  for (const signal of ['SIGTERM', 'SIGINT']) process.on(signal, () => { chrome.kill('SIGTERM'); process.exit(130); });

  const logs = [];
  let ws;
  const close = async () => {
    try { ws?.close(); } catch { /* 이미 닫혔다 */ }
    chrome.kill('SIGTERM');
    await server.close();
    await sleep(600);
    try { rmSync(profile, { recursive: true, force: true }); } catch { /* 크롬이 아직 쥐고 있으면 임시 폴더 정리에 맡긴다 */ }
  };
  try {
    let up = false;
    for (let i = 0; i < 50 && !up; i++) { try { await fetch(`http://127.0.0.1:${port}/json/version`); up = true; } catch { await sleep(200); } }
    if (!up) throw new Error('크롬이 뜨지 않았다');
    const tab = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json();
    ws = new WebSocket(tab.webSocketDebuggerUrl);
    await new Promise((r) => ws.addEventListener('open', r));
    let seq = 0, crashed = false;
    const pending = new Map();
    ws.addEventListener('message', (ev) => {
      const m = JSON.parse(ev.data);
      if (m.id) { pending.get(m.id)?.(m); pending.delete(m.id); return; }
      if (m.method === 'Inspector.targetCrashed') { crashed = true; for (const done of pending.values()) done({ error: '탭이 죽었다' }); pending.clear(); }
      if (m.method === 'Runtime.consoleAPICalled') logs.push(`[${m.params.type}] ${m.params.args.map((a) => a.value ?? a.description ?? '').join(' ')}`);
      if (m.method === 'Runtime.exceptionThrown') logs.push(`[exception] ${m.params.exceptionDetails?.exception?.description ?? m.params.exceptionDetails?.text}`);
    });
    // 답이 30초 안에 안 오면 실패로 본다 — 탭이 죽거나 멈추면 답이 영영 오지 않는다
    const send = (method, params = {}) => new Promise((res, rej) => {
      if (crashed) { rej(new Error(`${method}: 탭이 죽었다`)); return; }
      const id = ++seq;
      const timer = setTimeout(() => { if (pending.delete(id)) rej(new Error(`${method}: 30초 동안 답이 없다`)); }, 30000);
      pending.set(id, (m) => { clearTimeout(timer); m.error ? rej(new Error(`${method}: ${JSON.stringify(m.error)}`)) : res(m.result); });
      ws.send(JSON.stringify({ id, method, params }));
    });
    const evaluate = async (expression) => (await send('Runtime.evaluate', { expression, returnByValue: true })).result.value;
    /** 페이지가 내놓는 상태(window.__fp). 장면이 실패했으면 던진다. */
    const state = async () => {
      const raw = await evaluate('JSON.stringify(window.__fp ?? null)');
      const fp = raw ? JSON.parse(raw) : null;
      if (fp?.error) throw new Error(`장면 오류: ${fp.error}`);
      return fp;
    };
    await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false });
    await send('Runtime.enable');
    await send('Page.enable');
    await send('Inspector.enable');
    await send('Page.navigate', { url });
    return { send, evaluate, state, logs, close };
  } catch (e) {
    await close();
    throw e;
  }
}

/** ready 이고 frames 가 n 이상이 될 때까지 기다린다. */
export async function waitFrames(page, n, timeoutMs = 180000) {
  const t0 = Date.now();
  for (;;) {
    const fp = await page.state();
    if (fp?.ready && fp.frames >= n) return fp;
    if (Date.now() - t0 > timeoutMs) throw new Error(`${timeoutMs / 1000}초 안에 준비되지 않았다: ${JSON.stringify(fp)}`);
    await sleep(100);
  }
}
