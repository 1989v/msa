import { render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { expect, it, vi } from 'vitest';
vi.mock('../../../components/GNB', () => ({ default: () => null }));
vi.mock('../../../components/Footer', () => ({ default: () => null }));
vi.mock('../../../shell/serviceHref', async (original) => ({ ...await original<typeof import('../../../shell/serviceHref')>(), isProd1989vHost: true }));
import SpacesPage from '../SpacesPage';
it('links to canonical destination files on production', () => {
  render(<MemoryRouter><SpacesPage /></MemoryRouter>);
  expect(within(screen.getByRole('list')).getAllByRole('link').map((link) => link.getAttribute('href'))).toEqual([
    'https://place.1989v.com/dioramas/gyeongju/gyeongju.html',
    'https://place.1989v.com/dioramas/jeju/index.html',
    'https://game.1989v.com/games/season-walk/shelter.html',
    'https://game.1989v.com/games/season-walk/',
  ]);
});
