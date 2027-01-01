// 게임 사이트에 올릴 폴더를 만든다: dist-games/arena-real (게임) 과 dist-games/thumbs (표지).
// 쓰는 법: node tools/release.mjs   그다음 ../tools/publish-games.mjs 로 올린다 (README)
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { cpSync, mkdirSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..'), at = (...p) => join(root, ...p);
const meta = JSON.parse(readFileSync(at('publish/metadata.json'), 'utf8')), slug = meta.slug;
const games = at('dist-games'), out = join(games, slug);
const walk = (dir) => readdirSync(dir).sort().flatMap((n) => { const p = join(dir, n); return statSync(p).isDirectory() ? walk(p) : [p]; });

const version = createHash('sha256');
for (const file of walk(at('public/assets'))) version.update(file.slice(root.length)).update(readFileSync(file));
rmSync(games, { recursive: true, force: true });
execFileSync('npx', ['vite', 'build', '--logLevel', 'warn'], { cwd: root, stdio: 'inherit', env: { ...process.env, ARENA_FP_BASE: `/games/${slug}/`, ARENA_FP_OUT: out, VITE_ASSET_VERSION: version.digest('hex').slice(0, 10) } });
// 정지 장면에서만 쓰는 소품은 뺀다
for (const { id, still } of JSON.parse(readFileSync(at('assets.manifest.json'), 'utf8')).models) if (still) rmSync(join(out, 'assets/ph', id), { recursive: true });

const url = `https://game.1989v.com/games/${slug}`, image = `https://game.1989v.com/games/thumbs/og/${slug}.png`;
let html = readFileSync(join(out, 'index.html'), 'utf8');
const put = (mark, text) => { if (html.split(mark).length !== 2) throw new Error(`${mark} 자리를 찾지 못했습니다`); html = html.replace(mark, () => text + mark); };
const desc = /<meta name="description" content="([^"]+)">/.exec(html)[1];
put('</head>', `  <link rel="canonical" href="${url}">
  <meta property="og:type" content="website"><meta property="og:url" content="${url}"><meta property="og:title" content="${meta.title}"><meta property="og:description" content="${desc}"><meta property="og:image" content="${image}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
`);
put('</body>', `  <script src="../lib/auth.js"></script>
  <script src="../lib/rank.js"></script>
  <script src="../lib/platform.js"></script>
  <script>PlatformAdapter.init({ slug: '${slug}', title: '${meta.title}', saveKeys: [] });</script>
`);
// 게임 사이트의 검사가 읽는 선언
html = html.replace('<!doctype html>\n', () => `<!doctype html>
<!-- design: docs/specs/2026-12-31-arena-first-person/planning/visuals/target-first-person.jpg (목표 그림, 실제 엔진으로 그린 장면) -->
<!-- mobile: landscape-only -->
<!-- mobile: native-touch 키보드로만 하는 컴퓨터용 게임이라 터치 조작이 없다 (metadata.json 의 supportsMobile 이 false) -->
`);
writeFileSync(join(out, 'index.html'), html);

// 설명에는 실제로 받는 크기를 적는다
const mb = Math.round(walk(out).reduce((n, f) => n + statSync(f).size, 0) / 1e6);
writeFileSync(join(out, 'metadata.json'), readFileSync(at('publish/metadata.json'), 'utf8').replaceAll('@MB@', String(mb)));
cpSync(at('publish/cover.jpg'), join(out, 'cover.jpg'));
for (const [from, to] of [['og.png', `og/${slug}.png`], ['shot.jpg', `shots/${slug}.jpg`]]) { mkdirSync(dirname(join(games, 'thumbs', to)), { recursive: true }); cpSync(at('publish', from), join(games, 'thumbs', to)); }
console.log(`${out} · ${walk(out).length}개 · ${mb}MB`);
