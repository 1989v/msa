// @vitest-environment node
import { resolve } from 'node:path';
import { loadEnv } from 'vite';
import { afterEach, expect, it, vi } from 'vitest';

const { create, get } = vi.hoisted(() => ({ create: vi.fn(), get: vi.fn() }));
vi.mock('axios', () => ({ default: { create } }));
afterEach(() => { vi.unstubAllEnvs(); vi.resetModules(); vi.clearAllMocks(); });

it('uses same-origin API requests in a default production build', async () => {
  vi.stubEnv('VITE_API_URL', undefined);
  const env = loadEnv('production', resolve('.'));
  expect(env.VITE_API_URL).toBe('');
  vi.stubEnv('VITE_API_URL', env.VITE_API_URL);
  create.mockReturnValue({ get });
  get.mockResolvedValue({ data: { success: true, data: [] } });
  const { fetchDisplayServices } = await import('../displayApi');
  await expect(fetchDisplayServices()).resolves.toEqual([]);
  expect(create).toHaveBeenCalledWith(expect.objectContaining({ baseURL: '' }));
  expect(get).toHaveBeenCalledWith('/api/v1/display/services');
});

it('preserves an explicit build environment API origin', () => {
  vi.stubEnv('VITE_API_URL', 'https://api.example.test');
  expect(loadEnv('production', resolve('.')).VITE_API_URL).toBe('https://api.example.test');
});
