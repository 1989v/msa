import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, useLocation, useNavigate } from 'react-router-dom';
import { expect, it, vi } from 'vitest';
import SpacesPage from '../SpacesPage';
import { SPACE_EXPERIENCES, SPACE_EXHIBITS, SPACE_FILTERS } from '../experiences.mjs';

vi.mock('../../../components/GNB', () => ({ default: () => <header /> }));
vi.mock('../../../components/Footer', () => ({ default: () => <footer /> }));

function History() {
  const location = useLocation();
  const navigate = useNavigate();
  return <><output aria-label="address">{location.pathname}{location.search}</output><button onClick={() => navigate(-1)}>Back</button></>;
}
function renderPage(path = '/spaces') {
  return render(<MemoryRouter initialEntries={[path]}><SpacesPage /><History /></MemoryRouter>);
}
const destinations = () => within(screen.getByRole('list')).getAllByRole('link');

it('opens every real experience directly with one same-tab link each', () => {
  renderPage();
  expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent('가상여행');
  const links = destinations();
  expect(links).toHaveLength(4);
  expect(within(links[0]).getByText('3D 지도')).toBeTruthy();
  expect(links[0]).toHaveAttribute('href', '/dioramas/gyeongju/gyeongju.html');
  expect(links[2]).toHaveAttribute('href', 'https://game.1989v.com/games/season-walk/shelter.html');
  expect(links[3]).toHaveAttribute('href', 'https://game.1989v.com/games/season-walk/');
  expect(links[1]).toHaveAttribute('href', '/dioramas/jeju/index.html');
  links.forEach((link) => expect(link).not.toHaveAttribute('target'));
  expect(screen.getByRole('button', { name: '전체' })).toHaveAttribute('aria-pressed', 'true');
  expect(document.title).toContain('가상여행');
  expect(document.querySelector('link[rel="canonical"]')).toHaveAttribute('href', 'https://1989v.com/spaces');
});

it('filters with keyboard, writes the URL and restores previous selection on back', async () => {
  const user = userEvent.setup();
  renderPage();
  const travel = screen.getByRole('button', { name: '3D 지도' });
  travel.focus();
  await user.keyboard('{Enter}');
  expect(destinations()).toHaveLength(2);
  expect(screen.getByLabelText('address')).toHaveTextContent('/spaces?experience=travel');
  await user.click(travel); // Already selected: must not add a history entry.
  await user.click(screen.getByRole('button', { name: '산책·휴식' }));
  expect(destinations()[0]).toHaveAccessibleName('겨울 쉼터 쉼터 들어가기');
  expect(destinations()[1]).toHaveAccessibleName('계절 산책과 풍등 산책 시작하기');
  await user.click(screen.getByRole('button', { name: 'Back' }));
  expect(travel).toHaveAttribute('aria-pressed', 'true');
  expect(destinations()[0]).toHaveAccessibleName('경주 3D 디오라마 경주 둘러보기');
  await user.click(screen.getByRole('button', { name: 'Back' }));
  expect(screen.getByRole('button', { name: '전체' })).toHaveAttribute('aria-pressed', 'true');
  await user.click(travel);
  await user.click(screen.getByRole('button', { name: '전체' }));
  expect(screen.getByLabelText('address')).toHaveTextContent(/^\/spaces$/);
  expect(destinations()).toHaveLength(4);
});

it('restores a bookmarked filter while preserving unrelated query parameters', async () => {
  renderPage('/spaces?experience=walk&from=home');
  expect(destinations()).toHaveLength(2);
  expect(screen.getByRole('button', { name: '산책·휴식' })).toHaveAttribute('aria-pressed', 'true');
  await userEvent.click(screen.getByRole('button', { name: '전체' }));
  expect(screen.getByLabelText('address')).toHaveTextContent('/spaces?from=home');
});

it.each(['/spaces?experience=unknown', '/spaces?type=walk'])('shows all experiences for unrecognized query: %s', (path) => {
  renderPage(path);
  expect(destinations()).toHaveLength(4);
  expect(screen.getByRole('button', { name: '전체' })).toHaveAttribute('aria-pressed', 'true');
});

const relatedLinks = () => within(screen.getByRole('navigation', { name: '관련 체험' })).getAllByRole('link');
const localExhibitHrefs = (parent?: string) => SPACE_EXHIBITS
  .filter((exhibit) => !parent || exhibit.parent === parent)
  .map((exhibit) => exhibit.parent === 'gyeongju' ? new URL(exhibit.href).pathname : exhibit.href);

function expectImageLoading() {
  const images = within(screen.getByRole('list')).getAllByRole('img');
  images.forEach((image, index) => {
    expect(image).toHaveAttribute('loading', index === 0 ? 'eager' : 'lazy');
    expect(image).toHaveAttribute('decoding', 'async');
    expect(Number(image.getAttribute('width'))).toBeGreaterThan(0);
    expect(Number(image.getAttribute('height'))).toBeGreaterThan(0);
  });
}

it('shows filter totals without changing accessible names and announces the visible count', async () => {
  renderPage();
  for (const filter of SPACE_FILTERS) {
    const button = screen.getByRole('button', { name: filter.label });
    const count = SPACE_EXPERIENCES.filter((space) => filter.value === 'all' || space.category === filter.value).length;
    expect(button).toHaveTextContent(String(count));
    expect(button.querySelector('[aria-hidden="true"]')).toHaveTextContent(String(count));
  }
  const status = within(screen.getByRole('main')).getByRole('status');
  expect(status).toHaveAttribute('aria-live', 'polite');
  expect(status).toHaveTextContent('체험 4개');
  await userEvent.click(screen.getByRole('button', { name: '산책·휴식' }));
  expect(status).toHaveTextContent('체험 2개');
  await userEvent.click(screen.getByRole('button', { name: '전체' }));
  expect(status).toHaveTextContent('체험 4개');
});

it('loads only the first visible cover eagerly after filtering and history restoration', async () => {
  renderPage();
  expectImageLoading();
  await userEvent.click(screen.getByRole('button', { name: '산책·휴식' }));
  expectImageLoading();
  expect(within(screen.getByRole('list')).getAllByRole('img')[0]).toHaveAttribute('src', SPACE_EXPERIENCES[2].image);
  await userEvent.click(screen.getByRole('button', { name: 'Back' }));
  expectImageLoading();
  expect(within(screen.getByRole('list')).getAllByRole('img')).toHaveLength(4);
});

it('shows direct related links below cards and restores them with filter history', async () => {
  renderPage();
  const nav = screen.getByRole('navigation', { name: '관련 체험' });
  expect(screen.getByRole('list').compareDocumentPosition(nav) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  expect(relatedLinks().map((link) => link.getAttribute('href'))).toEqual(localExhibitHrefs());
  relatedLinks().forEach((link) => {
    expect(link).not.toHaveAttribute('target');
    expect(link).toHaveAccessibleName();
  });
  await userEvent.click(screen.getByRole('button', { name: '3D 지도' }));
  expect(relatedLinks().map((link) => link.getAttribute('href'))).toEqual(localExhibitHrefs('gyeongju'));
  await userEvent.click(screen.getByRole('button', { name: '산책·휴식' }));
  expect(relatedLinks().map((link) => link.getAttribute('href'))).toEqual(localExhibitHrefs('season-walk'));
  await userEvent.click(screen.getByRole('button', { name: 'Back' }));
  expect(relatedLinks().map((link) => link.getAttribute('href'))).toEqual(localExhibitHrefs('gyeongju'));
});
