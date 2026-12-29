import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, it } from 'vitest';
import TourIntroduction from '../TourIntroduction';
afterEach(cleanup);
it('expands a word-safe preview into one continuous full paragraph and collapses it', () => {
  const intro = 'An opening sentence about the palace grounds. ' + 'A beautiful courtyard offers a place to pause. '.repeat(10);
  const { rerender } = render(<TourIntroduction key="one-ko" intro={intro} en={false} pending={false} hasPoints detailId="1" detailLang="ko" />);
  const toggle = screen.getByRole('button', { name: '소개 전체 읽기' });
  const paragraph = document.getElementById(toggle.getAttribute('aria-controls')!);
  expect(paragraph?.textContent).toMatch(/\. …$|\. …|\.\u2026$/);
  expect(screen.getByRole('link', {name:'TourAPI 원자료 안내'})).toHaveAttribute('href', 'https://www.data.go.kr/data/15101578/openapi.do');
  fireEvent.click(toggle);
  expect(paragraph?.textContent).toBe(intro);
  expect(screen.getByRole('button', { name: '소개 접기' })).toHaveAttribute('aria-expanded', 'true');
  fireEvent.click(screen.getByRole('button', { name: '소개 접기' }));
  expect(paragraph?.textContent).not.toBe(intro);
  fireEvent.click(screen.getByRole('button', { name: '소개 전체 읽기' }));
  rerender(<TourIntroduction key="one-en" intro={intro} en pending={false} hasPoints detailLang="en" />);
  expect(screen.getByRole('button', { name: 'Read the full introduction' })).toHaveAttribute('aria-expanded', 'false');
});
it('does not refer map-only visitors to a missing list', () => {
  render(<TourIntroduction intro="" en={false} pending={false} hasPoints={false} detailLang="ko" />);
  expect(screen.getByText('지도에서 건물과 길의 배치를 살펴보세요.')).toBeInTheDocument();
  expect(screen.queryByText(/목록/)).toBeNull();
});
