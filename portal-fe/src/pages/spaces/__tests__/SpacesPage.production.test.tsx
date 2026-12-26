import { render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { expect, it, vi } from 'vitest';
vi.mock('../../../components/GNB', () => ({ default: () => null }));
vi.mock('../../../components/Footer', () => ({ default: () => null }));
vi.mock('../../../shell/serviceHref', async (original) => ({ ...await original<typeof import('../../../shell/serviceHref')>(), isProd1989vHost: true }));
import SpacesPage from '../SpacesPage';
import { SPACE_EXHIBITS } from '../experiences.mjs';
it('links to canonical destination files on production', () => {
  render(<MemoryRouter><SpacesPage /></MemoryRouter>);
  expect(within(screen.getByRole('list')).getAllByRole('link').map((link) => link.getAttribute('href'))).toEqual([
    'https://place.1989v.com/dioramas/gyeongju/gyeongju.html',
    'https://place.1989v.com/dioramas/jeju/index.html',
    'https://game.1989v.com/games/season-walk/shelter.html',
    'https://game.1989v.com/games/season-walk/',
  ]);
});

it('keeps related experience links absolute on production', () => {
  render(<MemoryRouter><SpacesPage /></MemoryRouter>);
  const links = within(screen.getByRole('navigation', { name: '관련 체험' })).getAllByRole('link');
  expect(links.map((link) => link.getAttribute('href'))).toEqual(SPACE_EXHIBITS.map((exhibit) => exhibit.href));
  links.forEach((link) => expect(link).not.toHaveAttribute('target'));
});
