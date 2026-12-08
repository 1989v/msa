import { execFileSync } from 'node:child_process';
import { readFile, writeFile, mkdir, mkdtemp, rm } from 'node:fs/promises';
import { resolve } from 'node:path';
import { tmpdir } from 'node:os';
import assert from 'node:assert/strict';
import { request as httpRequest } from 'node:http';
import { extractRoutes, nginxRouteMap, NOT_FOUND_HTML } from './spa-routes.mjs';
import { rankEventPages, rankSitemapEntries } from './prerender-seo.mjs';

// Local HTTP only. The real nginx config serves the generated intro; no API or browser calls.
const root = resolve(import.meta.dirname, '..');
const fixture = await mkdtemp(resolve(tmpdir(), 'today-events-nginx-'));
const container = `today-events-http-${process.pid}`;
const docker = (...args) => execFileSync('docker', args, { encoding: 'utf8' }).trim();
let started = false;
try {
  await mkdir(resolve(fixture, 'seo/rank.1989v.com'), { recursive: true });
  await mkdir(resolve(fixture, 'prerender/_hosts/rank.1989v.com'), { recursive: true });
  const shell = '<html><head><!--seo:start--><!--seo:end--></head><body><div id="root"></div></body></html>';
  const page = rankEventPages(shell)[0];
  await writeFile(resolve(fixture, page.path), page.html);
  await writeFile(resolve(fixture, 'index.html'), '<main>SPA-SHELL</main>');
  await writeFile(resolve(fixture, '404.html'), NOT_FOUND_HTML);
  await writeFile(resolve(fixture, 'seo/spa-routes.conf'), nginxRouteMap(extractRoutes(await readFile(resolve(root, 'src/App.tsx'), 'utf8'))));
  await writeFile(resolve(fixture, 'nginx.conf'), (await readFile(resolve(root, 'nginx.conf'), 'utf8')).replaceAll('${NGINX_LOCAL_RESOLVERS}', '127.0.0.11'));
  docker('run', '--rm', '-d', '--name', container, '-p', '127.0.0.1::80', '-v', `${fixture}:/usr/share/nginx/html:ro`, '-v', `${resolve(fixture, 'nginx.conf')}:/etc/nginx/conf.d/default.conf:ro`, 'nginx:1.27-alpine');
  started = true;
  const port = docker('port', container, '80/tcp').split(':').at(-1);
  const get = (path, host) => new Promise((done, fail) => {
    const request = httpRequest(`http://127.0.0.1:${port}${path}`, { headers: { host } }, message => {
      let body = '';
      message.setEncoding('utf8');
      message.on('data', chunk => { body += chunk; });
      message.on('end', () => done({ status: message.statusCode, headers: message.headers, body }));
    });
    request.on('error', fail); request.end();
  });
  docker('exec', container, 'nginx', '-t');
  const intro = await get('/events', 'rank.1989v.com');
  assert.equal(intro.status, 200);
  assert.match(intro.body, /<h1>오늘 뭐하지\?<\/h1>/);
  assert.match(intro.body, /rel="canonical" href="https:\/\/rank.1989v.com\/events"/);
  assert.doesNotMatch(intro.body, /SPA-SHELL/);
  assert.doesNotMatch(intro.headers['x-robots-tag'] ?? '', /noindex/);
  const query = '?region=11&kind=%EA%B3%B5%EC%97%B0&page=2';
  const filtered = await get(`/events${query}`, 'rank.1989v.com');
  assert.equal(filtered.status, 200);
  assert.match(filtered.headers['x-robots-tag'], /noindex/);
  assert.equal(filtered.body, intro.body);
  let redirects = 0;
  for (const host of ['place.1989v.com', '1989v.com', 'blog.1989v.com', 'game.1989v.com']) {
    for (const path of ['/events', '/events/']) {
      const response = await get(`${path}${query}`, host);
      assert.equal(response.status, 301, `${host}${path}`);
      assert.equal(response.headers.location, `https://rank.1989v.com/events${query}`);
      redirects++;
    }
  }
  const slash = await get(`/events/${query}`, 'rank.1989v.com');
  assert.equal(slash.status, 308);
  assert.equal(new URL(slash.headers.location).pathname + new URL(slash.headers.location).search, `/events${query}`);
  assert.equal((await get('/events', 'localhost')).status, 200);
  assert(rankSitemapEntries([]).some(entry => entry.loc === 'https://rank.1989v.com/events'));
  console.log(`nginx today events HTTP: intro/canonical, filter noindex, ${redirects} cross-host redirects with exact query retention, trailing slash and local SPA passed`);
} finally {
  if (started) docker('rm', '-f', container);
  await rm(fixture, { recursive: true, force: true });
}
