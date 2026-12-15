import { act, renderHook } from '@testing-library/react';
import { beforeEach, expect, it, vi } from 'vitest';
import { useAuth } from '../../auth/useAuth';

const store = vi.hoisted(() => ({ id: '1', loggedIn: true }));
vi.mock('../../auth/auth', () => ({
  getRefreshToken: () => null,
  getUserId: () => store.id,
  isLoggedIn: () => store.loggedIn,
  login: (_access: string, _refresh: string, memberId: string | number) => { store.id = String(memberId); store.loggedIn = true; },
  logout: () => { store.id = ''; store.loggedIn = false; },
}));
vi.mock('../../api/shopApi', () => ({ logoutApi: vi.fn() }));
beforeEach(() => { store.id = '1'; store.loggedIn = true; });

it('publishes a changed account identity even when both accounts are logged in', () => {
  const { result } = renderHook(useAuth);
  expect(result.current.userId).toBe('1');
  act(() => result.current.login('token', 'refresh', '2'));
  expect(result.current.isLoggedIn).toBe(true);
  expect(result.current.userId).toBe('2');
});

it('clears the rendered identity on logout', async () => {
  const { result } = renderHook(useAuth);
  await act(async () => result.current.logout());
  expect(result.current.isLoggedIn).toBe(false);
  expect(result.current.userId).toBe('');
});
