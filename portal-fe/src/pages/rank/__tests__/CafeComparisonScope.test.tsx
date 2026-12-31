import { render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { expect, it, vi } from 'vitest';
import type { CafeDrink } from '../../../api/rankingApi';
import CafeCompactRows from '../CafeCompactRows';
import { cafeComparison, cafeExtremaKeys } from '../cafeComparison';
vi.mock('../useCafeDesktop', () => ({ useCafeDesktop: () => false }));
vi.mock('../cafeFavorites', () => ({ useCafeFavorites: () => ({ saved: [], toggle: vi.fn() }) }));
const row = (key: string, patch: Partial<CafeDrink> = {}) => ({ drinkKey: key, brandSlug: 'same-brand', brandName: '같은 브랜드', menuName: key, sugarG: 0, caffeineMg: 0, kcal: 0, caffeineStatus: 'ZERO', temperature: 'ICE', sizeLabel: 'R', checkedAt: '2026-12-01', ...patch } as CafeDrink);
it('does not decorate singleton metrics, preserves zero, and does not render a crown', () => {
  const single = row('one');
  expect(cafeExtremaKeys(cafeComparison([single, single], 'serving')).sugar.min.size).toBe(0);
  render(<MemoryRouter><CafeCompactRows rows={[single]} basis="serving" /></MemoryRouter>);
  expect(screen.queryByLabelText('당류 최저')).toBeNull();
  expect(screen.getAllByText('수치가 1개뿐이라 비교하지 않음')).toHaveLength(3);
  expect(document.querySelector('.lucide-crown')).toBeNull();
});
it('compares hidden off-page recipes and same-brand HOT variants globally, without duplicate recipe rows', () => {
  const ice = row('ICE recipe', { sugarG: 10 });
  const hot = row('HOT recipe', { temperature: 'HOT', sugarG: 0 });
  render(<MemoryRouter><CafeCompactRows rows={[ice]} minimumRows={[ice, hot, hot]} scope="전체 레시피 · 전체 페이지" basis="serving" /></MemoryRouter>);
  const table = screen.getByRole('table');
  expect(within(table).queryByLabelText('당류 최저')).toBeNull();
  expect(screen.getByText(/ICE 1개 · HOT 1개/)).toBeInTheDocument();
  expect(screen.getByText(/현재 조건의 메뉴 2개/)).toBeInTheDocument();
  expect(screen.getByText(/전체 레시피 · 전체 페이지/)).toBeInTheDocument();
});
