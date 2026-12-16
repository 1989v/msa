import { cleanup, render } from '@testing-library/react';
import { readFileSync, readdirSync } from 'node:fs';
import { afterEach, expect, it, vi } from 'vitest';
import SupportAdminRedirect from '../SupportAdminRedirect';
import { supportApi } from '../api';
import { apiClient } from '../../shell/apiClient';

vi.mock('../../shell/apiClient', () => ({ apiClient: { get: vi.fn(), post: vi.fn() } }));
afterEach(() => { cleanup(); vi.unstubAllGlobals(); vi.clearAllMocks(); });

it('keeps every portal support API operation within the owner API', async () => {
  vi.mocked(apiClient.get).mockResolvedValue({ data: { data: [] } });
  vi.mocked(apiClient.post).mockResolvedValue({ data: { data: {} } });
  await supportApi.capabilities();
  await supportApi.list();
  await supportApi.detail('private/id');
  await supportApi.screenshot('private/id');
  await supportApi.submit({ service: 'portal', page: 'home', category: 'BUG', problem: 'OTHER' });
  expect(vi.mocked(apiClient.get).mock.calls.map(call => call[0])).toEqual([
    '/api/v1/support/capabilities', '/api/v1/support/requests',
    '/api/v1/support/requests/private%2Fid', '/api/v1/support/requests/private%2Fid/screenshot',
  ]);
  expect(apiClient.post).toHaveBeenCalledWith('/api/v1/support/requests', expect.any(Object));
  expect(Object.keys(supportApi).sort()).toEqual(['capabilities', 'detail', 'list', 'screenshot', 'submit']);
});

it('excludes administrator endpoints, controls and analysis from production support sources', () => {
  const sources = readdirSync('src/support').filter(file => /\.(tsx?|css)$/.test(file))
    .map(file => readFileSync(`src/support/${file}`, 'utf8')).join('\n');
  expect(sources).not.toMatch(/\/api\/v1\/admin|adminRoot|AccountPermissions|GrantControls|ReplyControls|ownerKey|\banalysis\b|\banalyses\b/);
  expect(sources).not.toMatch(/자동 수정 검토 허용|계정별 권한|답변 공개하기|운영자 검토/);
  const app = readFileSync('src/App.tsx', 'utf8');
  expect(app).toContain('<Route path="/support/admin" caseSensitive element={<SupportAdminRedirect />} />');
});

it('enforces the production asset boundary in local and image builds', () => {
  const { scripts } = JSON.parse(readFileSync('package.json', 'utf8'));
  expect(scripts.build).toMatch(/vite build && node scripts\/check-support-bundle\.mjs/);
  expect(readFileSync('Dockerfile', 'utf8')).toMatch(/vite build --base \/ && node scripts\/check-support-bundle\.mjs/);
  expect(readFileSync('Dockerfile', 'utf8')).toMatch(/retain-assets\.mjs[^\n]+ && node scripts\/check-support-bundle\.mjs/);
});

it.each(['/support/admin', '/support/admin/'])('redirects the legacy %s client route without queries or referrers', pathname => {
  const replace = vi.fn(() => {
    expect(document.querySelector('meta[name="referrer"][content="no-referrer"]')).not.toBeNull();
  });
  vi.stubGlobal('window', { location: { pathname, search: '?memberId=private&next=https://evil.example', replace } });
  const { container } = render(<SupportAdminRedirect />);
  expect(replace).toHaveBeenCalledTimes(1);
  expect(replace).toHaveBeenCalledWith('https://admin.1989v.com/support');
  expect(container).toBeEmptyDOMElement();
});

it.each(['/support/admin', '/support/admin/'])('redirects the initial %s request to the protected host before general support routing', path => {
  const nginx = readFileSync('nginx.conf', 'utf8');
  const start = nginx.indexOf(`location = ${path} {`);
  expect(start).toBeGreaterThan(-1);
  expect(start).toBeLessThan(nginx.indexOf('location ~ ^/support(/|$)'));
  const redirect = nginx.slice(start, nginx.indexOf('}', start));
  expect(redirect).toContain('return 302 https://admin.1989v.com/support;');
  expect(redirect).toContain('Referrer-Policy "no-referrer" always');
  expect(redirect).toContain('access_log off;');
  expect(redirect).toContain('Cache-Control "no-store" always');
  expect(redirect).not.toMatch(/\$request_uri|\$args|\$is_args|try_files/);
});
