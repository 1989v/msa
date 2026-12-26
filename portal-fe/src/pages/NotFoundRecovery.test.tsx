import { cleanup, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import NotFoundPage from './NotFoundPage';

function renderPage(host = '1989v.com', path = '/missing') {
  vi.stubGlobal('location', new URL(`https://${host}${path}`));
  return render(<MemoryRouter initialEntries={[path]}><NotFoundPage /></MemoryRouter>);
}

beforeEach(() => {
  document.head.innerHTML = '';
  vi.stubGlobal('matchMedia', vi.fn().mockReturnValue({ matches: false }));
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe('404 recovery', () => {
  it.each([
    ['1989v.com', '메인으로', ['/tech', '/shop', '/portfolio']],
    ['localhost', '메인으로', ['/tech', '/shop', '/portfolio']],
    ['constructor.test', '메인으로', ['/tech', '/shop', '/portfolio']],
    ['__proto__.test', '메인으로', ['/tech', '/shop', '/portfolio']],
    ['game.1989v.com', '게임 허브로', ['/games', '/history']],
    ['place.1989v.com', '관광지 탐색으로', ['/markets', '/favorites']],
    ['blog.1989v.com', '블로그 홈으로', ['/search', '/favorites']],
    ['deal.1989v.com', '혜택 허브로', ['/search', '/favorites']],
    ['rank.1989v.com', '랭킹 홈으로', ['/cafe', '/favorites']],
    ['resume.1989v.com', '이력서 홈으로', ['/about', '/contact']],
    ['ads.1989v.com', '광고주 콘솔로', ['/about', '/contact']],
  ])('offers same-host recovery on %s', (host, home, secondary) => {
    renderPage(host);
    expect(screen.getByRole('main', { name: '페이지를 찾을 수 없습니다' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: home })).toHaveAttribute('href', '/');
    expect(screen.getByRole('navigation', { name: '다른 메뉴에서 찾기' })).toBeInTheDocument();
    const links = screen.getAllByRole('link');
    expect(links.map(link => link.getAttribute('href'))).toEqual(['/', ...secondary]);
    links.forEach(link => {
      expect(new URL(link.getAttribute('href')!, window.location.href).host).toBe(host);
      expect(link).not.toHaveAttribute('target');
    });
  });

  it.each([
    ['game.1989v.com', ['/en', '/en/games', '/en/history']],
    ['place.1989v.com', ['/en', '/en/markets', '/en/favorites']],
    ['1989v.com', ['/', '/tech', '/shop', '/portfolio']],
    ['blog.1989v.com', ['/', '/search', '/favorites']],
    ['rank.1989v.com', ['/', '/cafe', '/favorites']],
    ['resume.1989v.com', ['/', '/about', '/contact']],
    ['ads.1989v.com', ['/', '/about', '/contact']],
  ])('keeps English recovery routes valid on %s', (host, destinations) => {
    renderPage(host, '/en/missing');
    expect(screen.getByRole('heading', { level: 1, name: 'Page not found' })).toBeInTheDocument();
    expect(screen.getAllByRole('link').map(link => link.getAttribute('href'))).toEqual(destinations);
    expect(document.documentElement.lang).toBe('en');
  });

  it.each(['/english', '/enough', '/EN/missing', '/other/en/missing'])('does not treat %s as the English segment', path => {
    renderPage('game.1989v.com', path);
    expect(screen.getByRole('heading', { level: 1, name: '페이지를 찾을 수 없습니다' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: '게임 허브로' })).toHaveAttribute('href', '/');
    expect(document.documentElement.lang).toBe('ko');
  });

  it.each([
    ['/missing', 'ko', '찾을 수 없는 페이지 | 1989v'],
    ['/en/missing', 'en', 'Page not found | 1989v'],
  ])('preserves noindex and localized SEO on %s', (path, lang, title) => {
    renderPage('1989v.com', path);
    expect(document.title).toBe(title);
    expect(document.documentElement.lang).toBe(lang);
    expect(document.querySelector('meta[name="robots"]')).toHaveAttribute('content', 'noindex, follow');
    expect(document.querySelector('meta[name="description"]')?.getAttribute('content')).toBeTruthy();
    expect(screen.getAllByRole('heading', { level: 1 })).toHaveLength(1);
  });

  it('never reflects unknown path, query, or fragment into the page or links', () => {
    const { container } = renderPage('1989v.com', '/private-token?next=https://outside.invalid#secret-value');
    const output = container.innerHTML + document.head.innerHTML;
    for (const fragment of ['private-token', 'outside.invalid', 'secret-value']) expect(output).not.toContain(fragment);
    expect(screen.getAllByRole('link').every(link => link.getAttribute('href')?.startsWith('/'))).toBe(true);
  });

  it('puts home first in keyboard order and follows the recovery route', async () => {
    vi.stubGlobal('location', new URL('https://game.1989v.com/en/missing'));
    const user = userEvent.setup();
    render(<MemoryRouter initialEntries={['/en/missing']}><Routes>
      <Route path="/en/missing" element={<NotFoundPage />} />
      <Route path="/en" element={<h1>Games home</h1>} />
    </Routes></MemoryRouter>);
    await user.tab();
    expect(screen.getByRole('link', { name: 'Back to games' })).toHaveFocus();
    await user.keyboard('{Enter}');
    expect(screen.getByRole('heading', { name: 'Games home' })).toBeInTheDocument();
  });
});
