import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it } from 'vitest';
import type { GameSummary } from '../../../api/gameApi';
import GameTile, { TileStats } from '../GameTile';

const game = (over: Partial<GameSummary> = {}) =>
  ({ id: 1, slug: 'g1', title: '게임', titleEn: 'Game', thumbnailUrl: '', genre: 'DEFENSE', tags: [], status: 'PUBLISHED', playCount: 12345, ratingAvg: 9, ratingCount: 3, ...over }) as GameSummary;

function tile(g: GameSummary, lang: 'ko' | 'en' = 'ko') {
  return render(
    <MemoryRouter>
      <GameTile game={g} lang={lang} badge="NEW" corner="디펜스" meta={<TileStats game={g} lang={lang} />} />
    </MemoryRouter>,
  );
}

describe('GameTile', () => {
  it('장르는 표지 오른쪽 위, 평점은 왼쪽 아래, 플레이 수는 짧게 오른쪽 아래에 적는다', () => {
    const { container } = tile(game());
    expect(container.querySelector('.gh-tile > .gh-tile-corner')?.textContent).toBe('디펜스');
    const meta = container.querySelector('.gh-tile-meta')!;
    expect(meta.firstElementChild?.className).toBe('gh-rating');
    expect(meta.lastElementChild?.className).toBe('gh-plays');
    expect(screen.getByLabelText('평점 4.5')).toBeTruthy();
    expect(screen.getByLabelText('플레이 12,345회')).toHaveTextContent('1.2만');
  });

  it('평가가 없으면 평점 자리를 비우고 플레이 수만 남긴다', () => {
    const { container } = tile(game({ ratingCount: 0, playCount: 5 }));
    expect(container.querySelector('.gh-rating')).toBeNull();
    expect(screen.getByLabelText('플레이 5회')).toHaveTextContent('5');
  });

  it('영어 화면은 K 단위로 줄인다', () => {
    tile(game({ playCount: 1234 }), 'en');
    expect(screen.getByLabelText('1,234 plays')).toHaveTextContent('1.2K');
  });
});

it('keeps catalog filters in the detail navigation state', async () => {
  const { fireEvent } = await import('@testing-library/react');
  const { Routes, Route, useLocation } = await import('react-router-dom');
  function Destination() { return <output>{JSON.stringify(useLocation().state)}</output>; }
  render(<MemoryRouter initialEntries={['/games/genre/defense?q=castle&sort=NEW#results']}>
    <Routes>
      <Route path="/games/genre/:genre" element={<GameTile game={game()} lang="ko" />} />
      <Route path="/games/:slug" element={<Destination />} />
    </Routes>
  </MemoryRouter>);
  fireEvent.click(screen.getByRole('link', { name: '게임' }));
  expect(screen.getByRole('status')).toHaveTextContent('/games/genre/defense?q=castle&sort=NEW#results');
});
