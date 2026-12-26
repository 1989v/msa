import { cleanup, render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, expect, it, vi } from 'vitest';

// Keep page links and focus handlers real while isolating unrelated artwork/data panels.
vi.mock('../../GNB', () => ({ default: () => null }));
vi.mock('../../Footer', () => ({ default: () => null }));
vi.mock('../../AboutSection', () => ({ default: () => null }));
vi.mock('../ServiceCards', () => ({ default: () => null }));
vi.mock('../ServiceMap', () => ({ default: () => null }));
vi.mock('../DrawSections', () => ({ default: () => null }));
vi.mock('../PulseStrip', () => ({ default: () => null }));
vi.mock('../../brand/SystemCore', () => ({ default: () => null }));
vi.mock('../../brand/InkWash', () => ({ default: () => null }));
vi.mock('../HeroScene', () => ({ default: () => null }));
vi.mock('../PortfolioTimeline', () => ({ default: () => null }));
vi.mock('../RecentWork', () => ({ default: () => null }));
vi.mock('../../chrome/ServiceExplorer', () => ({ default: () => null }));
vi.mock('../../../hooks/useHeritageSurface', () => ({ useHeritageSurface: () => {} }));
vi.mock('../../../hooks/useReveal', () => ({ useReveal: () => () => {} }));
vi.mock('../../../seo/useSeo', () => ({ useSeo: () => {} }));
vi.mock('../../dispenser/useDispenser', () => ({ useCoarsePointer: () => false }));
vi.mock('@tanstack/react-query', () => ({ useQuery: () => ({ data: undefined }) }));
vi.mock('../../../api/displayApi', () => ({
  fetchDisplayServices: vi.fn(async () => []),
  fetchPortfolioTimeline: vi.fn(async () => null),
  fetchOpenSourceItems: vi.fn(async () => []),
}));

import HomePage from '../../../pages/HomePage';

afterEach(cleanup);

it('keeps a discoverable native shortcut and transfers keyboard focus to services before the next action', async () => {
  const user = userEvent.setup();
  render(<MemoryRouter><HomePage /></MemoryRouter>);
  const shortcut = screen.getByRole('link', { name: '주요 서비스 바로가기' });
  expect(shortcut.tagName).toBe('A');
  expect(shortcut).toBeVisible();
  expect(shortcut).toHaveAttribute('href', '#services');
  const heading = screen.getByRole('heading', { name: '주요 서비스', level: 2 });
  expect(document.getElementById('services')).toContainElement(heading);

  shortcut.focus();
  await user.keyboard('{Enter}');
  await waitFor(() => expect(heading).toHaveFocus());
  expect(heading).toHaveAttribute('tabindex', '-1');
  await user.tab();
  expect(screen.getByRole('button', { name: '전체보기' })).toHaveFocus();
});

it('preserves the four suggested search links and their category filters', async () => {
  render(<MemoryRouter><HomePage /></MemoryRouter>);
  await waitFor(() => expect(screen.queryByText('불러오는 중…')).not.toBeInTheDocument());
  const suggestions = screen.getByText('추천 검색어').parentElement!;
  const links = within(suggestions).getAllByRole('link');
  expect(links.map((link) => link.textContent)).toEqual(['관광지', '웹게임', '혜택', '개발용어']);
  const expected = [
    ['관광지', 'attraction'], ['게임', 'game'], ['혜택', 'deal_offer'], ['개발용어', 'concept'],
  ];
  links.forEach((link, index) => {
    const url = new URL(link.getAttribute('href')!, window.location.origin);
    expect(url.pathname).toBe('/search');
    expect(url.searchParams.get('q')).toBe(expected[index][0]);
    expect(url.searchParams.get('type')).toBe(expected[index][1]);
  });
});
