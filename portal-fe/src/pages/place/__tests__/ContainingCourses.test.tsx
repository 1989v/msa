import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, expect, it, vi } from 'vitest';
import ContainingCourses from '../ContainingCourses';
import { coursePositions, loadContainingCourses, type ContainingCourse } from '../courseMembership';

const course: ContainingCourse = { id: '61693', title: '여행 코스', stops: [
  { id: null, contentId: null, name: '출발' },
  { id: '20670', contentId: '2586827', name: '단양패러마을' },
  { id: null, contentId: null, name: '연결 없는 경유지' },
  { id: '20670', contentId: '2586827', name: '단양패러마을' },
] };
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
it('matches identifiers exactly and preserves repeated positions', () => {
  expect(coursePositions(course, '20670', '2586827')).toEqual([1, 3]);
  expect(coursePositions(course, '20670', 'other')).toEqual([]);
  expect(coursePositions(course, '20670')).toEqual([]);
  expect(coursePositions(course, 'other', '2586827')).toEqual([]);
});
it('does not fetch an unsupported identifier', async () => {
  const fetch = vi.fn(); vi.stubGlobal('fetch', fetch);
  expect(await loadContainingCourses('not-an-id', '2586827')).toEqual([]);
  expect(await loadContainingCourses('999999999999', '2586827')).toEqual([]);
  expect(fetch).not.toHaveBeenCalled();
});
it('shows positions, unlinked neighbors, original full sequence, and expandable cap', async () => {
  const fetch = vi.fn().mockResolvedValue({ ok: true, json: async () => ({ '20670': Array.from({ length: 4 }, (_, i) => ({ ...course, id: String(61693 + i) })) }) });
  vi.stubGlobal('fetch', fetch);
  render(<MemoryRouter><ContainingCourses id="20670" contentId="2586827" lang="ko" /></MemoryRouter>);
  await screen.findByRole('heading', { name: '이곳이 포함된 여행 코스' });
  expect(screen.getAllByRole('link', { name: '여행 코스' })).toHaveLength(3);
  expect(screen.getAllByText('4곳 중 2번째 · 이전: 출발 · 다음: 연결 없는 경유지')).toHaveLength(3);
  expect(screen.getAllByText('4곳 중 4번째 · 이전: 연결 없는 경유지')).toHaveLength(3);
  expect(screen.getAllByRole('link', { name: '여행 코스' })[0].getAttribute('href')).toBe('/attractions/61693');
  fireEvent.click(screen.getByRole('button', { name: '여행 코스 1개 더 보기' }));
  expect(screen.getAllByRole('link', { name: '여행 코스' })).toHaveLength(4);
  expect(fetch).toHaveBeenCalledWith('/place-courses/bucket-62.json');
});
it('hides English and failed data', async () => {
  const fetch = vi.fn().mockRejectedValue(new Error('offline')); vi.stubGlobal('fetch', fetch);
  const { rerender } = render(<MemoryRouter><ContainingCourses id="20670" lang="en" /></MemoryRouter>);
  expect(fetch).not.toHaveBeenCalled();
  rerender(<MemoryRouter><ContainingCourses id="20670" lang="ko" /></MemoryRouter>);
  expect(screen.queryByRole('heading')).toBeNull();
});
