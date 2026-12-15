import { act, renderHook } from '@testing-library/react';
import { beforeEach, expect, it, vi } from 'vitest';
import { useAuth } from '../../auth/useAuth';

const store = vi.hoisted(() => ({ id: '1', loggedIn: true }));
vi.mock('../../auth/auth', () => ({
  getUserId: () => store.id,
  isLoggedIn: () => store.loggedIn,
  notifyAuthChanged: vi.fn(),
  clearLocalSession: () => { store.id = ''; store.loggedIn = false; },
}));
vi.mock('../../api/shopApi', () => ({ logoutApi: vi.fn() }));
beforeEach(() => { store.id = '1'; store.loggedIn = true; });

it('publishes a changed account identity even when both accounts are logged in', () => {
  const { result } = renderHook(useAuth);
  expect(result.current.userId).toBe('1');
  store.id = '2'; // the login response has already replaced the identity cookie
  act(() => result.current.login());
  expect(result.current.isLoggedIn).toBe(true);
  expect(result.current.userId).toBe('2');
});

it('clears the rendered identity on logout', async () => {
  const { result } = renderHook(useAuth);
  await act(async () => result.current.logout());
  expect(result.current.isLoggedIn).toBe(false);
  expect(result.current.userId).toBe('');
});

it('replaces identity after another tab changes the session', () => {
  const { result } = renderHook(useAuth);
  store.id = '2';
  act(() => window.dispatchEvent(new StorageEvent('storage', { key: 'portal_auth_revision' })));
  expect(result.current.userId).toBe('2');
  store.id = '';
  store.loggedIn = false;
  act(() => window.dispatchEvent(new Event('focus')));
  expect(result.current.isLoggedIn).toBe(false);
  expect(result.current.userId).toBe('');
});
