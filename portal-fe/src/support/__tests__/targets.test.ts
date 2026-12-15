import { runInNewContext } from 'node:vm';
import { readFileSync } from 'node:fs';
import { extractRoutes, permitsRoute, nginxRouteMap } from '../../../scripts/spa-routes.mjs';
import { describe, expect, it } from 'vitest';
import { analyses, currentSupportTarget, gamePages, safeSupportTarget, supportHref } from '../targets';

describe('support target allowlist', () => {
  it('shows deferred review without a model availability status', () => {
    expect(analyses.REVIEW_PENDING).toBe('검토 대기');
    expect(Object.keys(analyses).some(code => code.includes('MODEL'))).toBe(false);
  });
  it('rejects unknown and inherited query keys and cross-service game targets', () => {
    expect(safeSupportTarget('constructor', 'toString')).toEqual({ service: 'portal', page: 'service' });
    expect(safeSupportTarget('place', 'game:landslide')).toEqual({ service: 'place', page: 'service' });
    expect(safeSupportTarget('game', 'https://private.example/path')).toEqual({ service: 'game', page: 'service' });
    expect(safeSupportTarget('game', 'game:landslide')).toEqual({ service: 'game', page: 'game:landslide' });
  });
  it('keeps private games out of public options and links', () => {
    expect(gamePages).not.toContain('game:deep-night');
    expect(supportHref('/games/deep-night/index.html', 'game.1989v.com')).not.toContain('deep-night');
  });
  it('maps known production and local routes to registered presets only', () => {
    expect(currentSupportTarget('/games/landslide', 'localhost')).toEqual({ service: 'game', page: 'game:landslide' });
    expect(currentSupportTarget('/en/attractions/123', 'place.1989v.com')).toEqual({ service: 'place', page: 'detail' });
    expect(currentSupportTarget('/search', 'place.1989v.com')).toEqual({ service: 'place', page: 'search' });
    expect(currentSupportTarget('/quant/strategies', 'localhost')).toEqual({ service: 'quant', page: 'detail' });
    expect(currentSupportTarget('/', '1989v.com')).toEqual({ service: 'portal', page: 'home' });
    expect(currentSupportTarget('/constructor/secrets', 'game.evil.example')).toEqual({ service: 'portal', page: 'service' });
  });
  it('never includes arbitrary paths, query contents or fragments in support links', () => {
    expect(supportHref('/private/person@example.com?token=secret#info', '1989v.com')).toBe('https://1989v.com/support?service=portal&page=service');
  });
});

it('opens support on apex in production while preserving local routing', () => {
  expect(supportHref('/', 'game.1989v.com')).toBe('https://1989v.com/support?service=game&page=home');
  expect(supportHref('/', 'localhost')).toBe('/support?service=portal&page=home');
});

it('serves every support route through the generated initial route map', () => {
  const routes = extractRoutes(readFileSync('src/App.tsx', 'utf8'));
  for (const path of ['/support', '/support/mine', '/support/requests/00000000-0000-0000-0000-000000000001', '/support/admin']) {
    expect(permitsRoute(routes, '1989v.com', path)).toBe(true);
    expect(permitsRoute(routes, 'localhost', path)).toBe(true);
  }
  expect(nginxRouteMap(routes)).toContain('/support');
  expect(permitsRoute(routes, '1989v.com', '/support/unknown')).toBe(false);
  expect(permitsRoute(routes, '1989v.com', '/SUPPORT')).toBe(false);
  const nginx = readFileSync('nginx.conf', 'utf8');
  const support = nginx.slice(nginx.indexOf('location ~ ^/support(/|$)'), nginx.indexOf('location = /privacy'));
  expect(support).toContain('return 301 https://1989v.com$request_uri');
  expect(support).toContain('if ($spa_route_allowed = 0) { return 404; }');
  expect(support).toContain('access_log off;');
  expect(support).toContain('Cache-Control "no-store" always');
  expect(support).toContain('X-Robots-Tag $private_robots_tag always');
  expect(support).toContain('try_files /index.html =404');
});

it('does not load analytics for support, login return URLs or support referrers', () => {
  const html = readFileSync('index.html', 'utf8');
  const bootstrap = html.match(/<script>\s*([\s\S]*?)<\/script>/)?.[1];
  expect(bootstrap).toBeDefined();
  for (const [pathname, search, referrer] of [
    ['/support', '', ''],
    ['/support/requests/private-id', '', ''],
    ['/login', '?next=%2Fsupport%2Fmine', ''],
    ['/login', '?next=https%3A%2F%2F1989v.com%2Fsupport%3Fservice%3Dgame', ''],
    ['/', '', 'https://1989v.com/support/mine'],
    ['/', '', 'https://1989v.com/support'],
  ]) {
    const appendChild = () => { throw new Error('analytics must remain unloaded'); };
    runInNewContext(bootstrap!, {
      location: { hostname: '1989v.com', pathname, search },
      document: { referrer, createElement: () => ({}), head: { appendChild } },
      window: {},
    });
  }
});
