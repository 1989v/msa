import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
vi.mock('../../../seo/useSeo', () => ({ useSeo: vi.fn() }));
vi.mock('../../../hooks/useHeritageSurface', () => ({ useHeritageSurface: () => undefined }));
vi.mock('../../../components/Footer', () => ({ default: () => null }));
vi.mock('../guides', () => ({ GUIDES: {
  palace: { slug: 'palace', title: '서울 고궁 여행', description: '반나절 산책 코스', status: 'published', attractionIds: ['1', '2'], reviewedAt: '2026-10-10' },
  coast: { slug: 'coast', title: '부산 바다 여행', description: '해변 산책', status: 'published', attractionIds: ['3'], reviewedAt: null },
  draft: { slug: 'draft', title: '미공개 글', description: '준비 중', status: 'draft', attractionIds: [], reviewedAt: null },
} }));
import GuideIndexPage from '../GuideIndexPage';
const show = () => render(<MemoryRouter><GuideIndexPage /></MemoryRouter>);
beforeEach(() => { localStorage.clear(); });
afterEach(() => { cleanup(); vi.restoreAllMocks(); });
it('keeps published URLs and metadata', () => {
  show();
  expect(screen.getByRole('link', { name: '서울 고궁 여행' }).getAttribute('href')).toBe('/guides/palace');
  expect(screen.queryByText('미공개 글')).toBeNull();
  expect(screen.getByText('관광지 2곳')).toBeTruthy();
  expect(screen.getByText('2026-10-10')).toBeTruthy();
});
it('searches description with multiple words and resets zero results', () => {
  show();
  const input = screen.getByRole('searchbox', { name: '가이드 검색' });
  fireEvent.change(input, { target: { value: '  반나절  산책 ' } });
  expect(screen.getByText('가이드 1개')).toBeTruthy();
  fireEvent.change(input, { target: { value: '제주' } });
  expect(screen.getByText('조건에 맞는 가이드가 없습니다')).toBeTruthy();
  fireEvent.click(screen.getByRole('button', { name: '전체 가이드 보기' }));
  expect(screen.getByText('가이드 2개')).toBeTruthy();
});
it('persists favorites across visits and filters and removes them', () => {
  const view = show();
  fireEvent.click(screen.getByRole('button', { name: '서울 고궁 여행 찜' }));
  view.unmount(); show();
  expect(screen.getByRole('button', { name: '서울 고궁 여행 찜' }).getAttribute('aria-pressed')).toBe('true');
  fireEvent.click(screen.getByRole('button', { name: '찜한 가이드만' }));
  expect(screen.getByText('가이드 1개')).toBeTruthy();
  fireEvent.click(screen.getByRole('button', { name: '서울 고궁 여행 찜' }));
  expect(screen.getByText('찜한 가이드가 없습니다')).toBeTruthy();
});
it('ignores malformed favorites', () => {
  localStorage.setItem('travel-guide-favorites-v1', '{broken'); show();
  fireEvent.click(screen.getByRole('button', { name: '찜한 가이드만' }));
  expect(screen.getByText('찜한 가이드가 없습니다')).toBeTruthy();
});
it('keeps favorites usable in memory when storage is blocked', () => {
  vi.spyOn(Storage.prototype, 'getItem').mockImplementation(() => { throw new Error('blocked'); });
  vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => { throw new Error('blocked'); });
  show();
  fireEvent.click(screen.getByRole('button', { name: '부산 바다 여행 찜' }));
  expect(screen.getByText('찜은 이 페이지를 떠나기 전까지만 유지됩니다.')).toBeTruthy();
  fireEvent.click(screen.getByRole('button', { name: '찜한 가이드만' }));
  expect(screen.getByText('가이드 1개')).toBeTruthy();
});
