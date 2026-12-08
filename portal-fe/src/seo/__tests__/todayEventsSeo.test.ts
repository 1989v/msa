import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { todayEventsRedirect } from '../../shell/todayEventsRoute';
import { rankEventPages, rankSitemapEntries, placeHubPages } from '../../../scripts/prerender-seo.mjs';

it('redirects retired production hosts to rank with all shared filters and fragments', () => {
  const search = '?region=11&kind=%EA%B3%B5%EC%97%B0&page=2';
  for (const host of ['place.1989v.com', '1989v.com', 'blog.1989v.com', 'game.1989v.com']) {
    expect(todayEventsRedirect(host, search, '#schedule')).toBe(`https://rank.1989v.com/events${search}#schedule`);
  }
  for (const host of ['rank.1989v.com', 'localhost', '127.0.0.1', 'preview.example.com']) expect(todayEventsRedirect(host, search)).toBeNull();
});

it('indexes the stable introduction on rank and removes the place listing entry', () => {
  const shell = '<html><head><!--seo:start--><!--seo:end--></head><body><div id="root"></div></body></html>';
  expect(rankSitemapEntries([])).toContainEqual({ loc: 'https://rank.1989v.com/events', priority: '0.8' });
  const page = rankEventPages(shell)[0];
  expect(page.path).toBe('prerender/_hosts/rank.1989v.com/events.html');
  expect(page.html).toContain('https://rank.1989v.com/events');
  for (const hub of placeHubPages(shell, { ko: [], en: [] }, { ko: [], en: [] })) expect(hub.html).not.toContain('href="/events"');
  const script = readFileSync('scripts/prerender-seo.mjs', 'utf8');
  expect(script).not.toContain("placeUrl('ko', '/events')");
  expect(script).toContain('<h2><a href="/events">오늘 뭐하지?</a></h2>');
});

it('serves the rank introduction, redirects old URLs preserving args and marks filters noindex', () => {
  const nginx = readFileSync('nginx.conf', 'utf8');
  expect(nginx).toContain('map $host $today_events_redirect');
  expect(nginx).toContain('rank.1989v.com 0;');
  expect(nginx).toContain('return 301 https://rank.1989v.com/events$is_args$args;');
  expect(nginx).toContain('return 308 /events$is_args$args;');
  expect(nginx).toContain('add_header X-Robots-Tag $today_events_robots_tag always;');
  expect(nginx).toContain('try_files /prerender/_hosts/$host/events.html /index.html;');
  const source = readFileSync('src/App.tsx', 'utf8');
  expect(source).toContain('<Route path="/events" element={<TodayEventsRoute />} />');
  expect(source).toContain('const target = todayEventsRedirect(hostname, search, hash);');
});
