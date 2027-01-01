// 실제 GPU 로 장면을 그려 스크린샷을 남긴다. 프레임 수도 함께 찍는다.
//   node tools/shot.mjs <출력.png> ["view=fight&fx=ao,traa"] [--size 1920x1080] [--frames 120] [--timeout 180] [--uncapped] [--more 4x180]
//   --more 4x180 은 첫 장 뒤로 180 프레임 간격으로 네 장을 더 찍는다 (출력-1.png …)
import { writeFileSync } from 'node:fs';
import { open, sleep, waitFrames } from './lib/browser.mjs';

const args = process.argv.slice(2);
const flag = (name, fallback) => { const i = args.indexOf(name); return i < 0 ? fallback : args.splice(i, 2)[1]; };
const [width, height] = flag('--size', '1920x1080').split('x').map(Number);
const frames = Number(flag('--frames', '120'));
const timeoutMs = Number(flag('--timeout', '180')) * 1000;
const [moreCount, moreGap] = flag('--more', '0x0').split('x').map(Number);
const uncapped = args.includes('--uncapped') && args.splice(args.indexOf('--uncapped'), 1).length > 0;
const [out, query = ''] = args;
if (!out) { console.error('사용: node tools/shot.mjs <출력.png> [쿼리] [--size WxH] [--frames N] [--more KxN]'); process.exit(2); }

let code = 0, page;
try {
  const t0 = Date.now();
  page = await open(query, { width, height, uncapped });
  await waitFrames(page, frames, timeoutMs);
  // 프레임 수: 1초 동안 그려진 프레임
  const before = (await page.state()).frames;
  await sleep(1000);
  const fps = (await page.state()).frames - before;
  const save = async (path) => writeFileSync(path, Buffer.from((await page.send('Page.captureScreenshot', { format: 'png' })).data, 'base64'));
  await save(out);
  for (let i = 1; i <= moreCount; i++) {
    await waitFrames(page, (await page.state()).frames + moreGap, timeoutMs);
    await save(out.replace(/\.png$/, `-${i}.png`));
  }
  console.log(`찍음: ${out} (${width}x${height}, 준비까지 ${((Date.now() - t0) / 1000).toFixed(1)}초, ${fps}fps)`);
} catch (e) {
  console.error(e.message);
  code = 1;
} finally {
  for (const line of page?.logs ?? []) console.log(line);
  await page?.close();
}
process.exit(code);
