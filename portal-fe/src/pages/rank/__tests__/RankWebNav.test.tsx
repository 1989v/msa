import { cleanup, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, expect, it, vi } from 'vitest';
import RankWebNav from '../RankWebNav';
import type { GNBItem } from '../../../components/GNB';

vi.mock('../../../components/GNB', () => ({ default: ({ items }: { items: GNBItem[] }) => <nav>{items.map(item => <a key={item.label} href={item.to ?? item.href} aria-current={item.current ? 'page' : undefined}>{item.label}</a>)}</nav> }));
afterEach(cleanup);
it.each(['/', '/events', '/cafe', '/prompts'])('discovers events through rank navigation from %s', path => {
  render(<MemoryRouter initialEntries={[path]}><RankWebNav /></MemoryRouter>);
  const link = screen.getByRole('link', { name: '오늘 뭐하지?' });
  expect(link).toHaveAttribute('href', '/events');
  if (path === '/events') expect(link).toHaveAttribute('aria-current', 'page');
  else expect(link).not.toHaveAttribute('aria-current');
});
