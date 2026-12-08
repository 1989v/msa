import { cleanup, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, useLocation } from 'react-router-dom';
import { afterEach, expect, it, vi } from 'vitest';
import CafeMilkNavigation from '../CafeMilkNavigation';
import css from '../CafeMilkNavigation.css?raw';

function LocationState() { const location = useLocation(); return <output>{JSON.stringify(location)}</output>; }
afterEach(() => { cleanup(); vi.restoreAllMocks(); });
it.each(['', '&view=nearby'])('jumps by keyboard, focuses both destinations, and preserves the URL and nearby state (%s)', async scope => {
  const user = userEvent.setup();
  const scroll = vi.fn();
  render(<MemoryRouter initialEntries={[{ pathname: '/cafe', search: `?milkOption=oat&maxSugar=5${scope}`, state: { nearby: 'retained' } }]}><CafeMilkNavigation /><h2 id="cafe-native-milk-heading" tabIndex={-1}>기본 대체유 음료</h2><h2 id="cafe-changeable-milk-heading" tabIndex={-1}>우유 변경 음료</h2><LocationState /></MemoryRouter>);
  const before = screen.getByRole('status').textContent;
  const native = screen.getByRole('heading', { name: '기본 대체유 음료' });
  const changeable = screen.getByRole('heading', { name: '우유 변경 음료' });
  native.scrollIntoView = scroll; changeable.scrollIntoView = scroll;
  await user.tab();
  expect(screen.getByRole('link', { name: '우유 변경 음료' })).toHaveFocus();
  await user.keyboard('{Enter}');
  expect(changeable).toHaveFocus();
  screen.getByRole('link', { name: '기본 대체유 음료' }).focus();
  await user.keyboard('{Enter}');
  expect(native).toHaveFocus();
  expect(scroll).toHaveBeenCalledTimes(2);
  expect(scroll).toHaveBeenLastCalledWith({ block: 'start', behavior: 'auto' });
  expect(screen.getByRole('status').textContent).toBe(before);
});
it('keeps navigation reachable under the sticky header with wrapped mobile targets and destination offset', () => {
  expect(css).toContain('position: sticky');
  expect(css).toContain('> .cafe-milk-navigation { grid-column: 1 / -1; grid-row: 3; }');
  expect(css).toContain('> .cafe-native-results { grid-column: 1 / -1; grid-row: 4; }');
  expect(css).toContain('> :is(.cafe-nearby-recipes, .cafe-milk-brand-results) { grid-column: 1 / -1; grid-row: 5; }');
  expect(css).toContain('top: var(--gnb-height, 4rem)');
  expect(css).toContain('flex-wrap: wrap');
  expect(css).toContain('min-height: 2.75rem');
  expect(css).toContain('scroll-margin-block-start: calc(var(--gnb-height, 4rem) + 7rem)');
});
