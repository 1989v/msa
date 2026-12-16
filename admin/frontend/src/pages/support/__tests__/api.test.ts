import { beforeEach, expect, it, vi } from 'vitest';
import { apiClient } from '@/api/client';
import { supportApi } from '../api';
vi.mock('@/api/client', () => ({ apiClient: { get: vi.fn(), post: vi.fn(), put: vi.fn() } }));
const client = vi.mocked(apiClient, true);
beforeEach(() => { vi.resetAllMocks(); client.get.mockResolvedValue({ data: { data: [] } }); client.post.mockResolvedValue({ data: { data: {} } }); client.put.mockResolvedValue({ data: { data: {} } }); });
it('keeps private reads same-origin under admin support and requests no-store', async () => {
  await supportApi.list(); await supportApi.screenshot('ticket/secret'); await supportApi.activeGrants(); await supportApi.adminGrants('owner/key');
  expect(client.get.mock.calls.map(call => call[0])).toEqual([
    '/api/v1/admin/support/requests', '/api/v1/admin/support/requests/ticket%2Fsecret/screenshot', '/api/v1/admin/support/accounts/grants', '/api/v1/admin/support/accounts/owner%2Fkey/grants',
  ]);
  for (const [, config] of client.get.mock.calls) expect(config).toEqual({ headers: { 'Cache-Control': 'no-store' } });
});
it('uses the authenticated admin client for replies, resolution and independent rights without token handling', async () => {
  await supportApi.reply('ticket/a', 'RECEIVED', 'ANSWERED'); await supportApi.resolveAccount('123'); await supportApi.setGrants('owner/a', { attachments: false, autoFix: true });
  expect(client.post).toHaveBeenCalledWith('/api/v1/admin/support/requests/ticket%2Fa/reply', { code: 'RECEIVED', status: 'ANSWERED' });
  expect(client.post).toHaveBeenCalledWith('/api/v1/admin/support/accounts/resolve', { memberId: '123' });
  expect(client.put).toHaveBeenCalledWith('/api/v1/admin/support/accounts/owner%2Fa/grants', { attachments: false, autoFix: true });
});
