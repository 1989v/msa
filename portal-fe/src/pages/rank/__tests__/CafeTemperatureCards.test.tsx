import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, expect, it, vi } from 'vitest';
import type { CafeDrink } from '../../../api/rankingApi';
import CafeCompactRows from '../CafeCompactRows';
import { cafeTemperatureCards } from '../cafeTemperatureCards';
import { clearCafeComparisonSelection, useCafeComparisonSelection } from '../cafeCompareSelectionStore';
import pageCss from '../CafePage.css?raw';
const { favorite } = vi.hoisted(() => ({ favorite: vi.fn() }));
vi.mock('../cafeFavorites', () => ({ useCafeFavorites: () => ({ saved: [], toggle: favorite }) }));
vi.mock('../useCafeDesktop', () => ({ useCafeDesktop: () => window.innerWidth >= 1024 }));
const recipe = (drinkKey: string, temperature: 'HOT' | 'ICE', patch: Partial<CafeDrink> = {}) => ({ drinkKey, temperature, brandSlug: 'hollys', brandName: '할리스', menuName: '아메리카노', sizeLabel: 'Regular', volumeMl: 354, cupVolumeMl: 354, volumeSource: 'ROW', kcal: 12, sugarG: 0, caffeineMg: 114, caffeineStatus: 'DISCLOSED', sourceUrl: `https://example.com/${drinkKey}`, checkedAt: '2026-12-07', ...patch } as CafeDrink);
const hot = recipe('hot', 'HOT'), ice = recipe('ice', 'ICE');
function SelectionProbe() { return <output aria-label="비교 선택 키">{useCafeComparisonSelection().map(row => row.drinkKey).join(',')}</output>; }
afterEach(() => { cleanup(); clearCafeComparisonSelection(); vi.clearAllMocks(); vi.unstubAllGlobals(); });
it.each([390, 1280])('keeps independent source/action identity when ICE is selected at width %i without fake pair minima', width => {
  vi.stubGlobal('innerWidth', width);
  const style = document.createElement('style'); style.textContent = pageCss; document.head.append(style);
  try {
    const cards = cafeTemperatureCards([hot, ice]);
    render(<MemoryRouter><main className="cafe-page"><CafeCompactRows rows={[cards[0].representative]} temperatureCards={cards} basis="serving" /><SelectionProbe /></main></MemoryRouter>);
    expect(screen.getByText('현재 조건의 메뉴 1개')).toBeInTheDocument();
    expect(screen.getByText(/온도 옵션 2개 · ICE 1개 · HOT 1개/)).toBeInTheDocument();
    expect(screen.getAllByText('수치가 1개뿐이라 비교하지 않음')).toHaveLength(3);
    expect(screen.queryByRole('img', { name: '당류 최저' })).not.toBeInTheDocument();
    const hotButton = screen.getByRole('button', { name: 'HOT' });
    const iceButton = screen.getByRole('button', { name: 'ICE' });
    expect(hotButton).toBeVisible(); expect(iceButton).toBeVisible();
    expect(hotButton).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(iceButton);
    expect(iceButton).toHaveAttribute('aria-pressed', 'true');
    expect(hotButton).toHaveAttribute('aria-pressed', 'false');
    const table = screen.getByRole('table');
    expect(within(table).getByRole('link')).toHaveAttribute('href', '/cafe/drinks/ice?basis=serving');
    expect(within(table).getByText('ICE · Regular · 354ml')).toBeInTheDocument();
    fireEvent.click(within(table).getByRole('button', { name: '할리스 아메리카노 찜' }));
    expect(favorite).toHaveBeenCalledWith('ice');
    fireEvent.click(within(table).getByRole('button', { name: '할리스 아메리카노 ICE Regular 비교 선택' }));
    expect(screen.getByLabelText('비교 선택 키')).toHaveTextContent('ice');
    const details = table.querySelector('.cafe-compact-actions details') as HTMLDetailsElement;
    expect(details.querySelector("summary")).toBeVisible();
    expect(getComputedStyle(details.closest(".cafe-compact-actions")!).display).toBe("block");
    details.open = true; fireEvent(details, new Event('toggle'));
    const source = within(table).getByRole('link', { name: /공식 홈페이지 ↗$/ });
    expect(source).toHaveAttribute('href', 'https://example.com/ice');
    expect(source).toBeVisible();
  } finally { style.remove(); }
});
it('counts tied comparable cards rather than both temperatures and decorates either active identity', () => {
  const other = recipe('other', 'ICE', { brandSlug: 'other', brandName: '다른 카페' });
  const higher = recipe('higher', 'ICE', { brandSlug: 'higher', brandName: '수치가 높은 카페', kcal: 300, sugarG: 30, caffeineMg: 300 });
  const cards = cafeTemperatureCards([hot, other, ice, higher]);
  render(<MemoryRouter><CafeCompactRows rows={[hot]} minimumRows={cards.map(card => card.representative)} temperatureCards={cards} basis="100ml" /></MemoryRouter>);
  expect(screen.getAllByText('공동 최저 2개 레시피', { selector: '.cafe-summary-comparison-status' })).toHaveLength(3);
  expect(within(screen.getByRole('table')).getByRole('img', { name: '당류 최저' })).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'ICE' }));
  expect(within(screen.getByRole('table')).getByRole('link')).toHaveAttribute('href', '/cafe/drinks/ice?basis=100ml');
  expect(within(screen.getByRole('table')).getByRole('img', { name: '당류 최저' })).toBeInTheDocument();
});
it('leaves unrelated legacy/named rows and single-temperature filtered results unchanged', () => {
  const { rerender } = render(<MemoryRouter><CafeCompactRows rows={[hot, ice]} basis="serving" /></MemoryRouter>);
  expect(screen.getAllByRole('rowgroup')).toHaveLength(2);
  expect(screen.queryByRole('button', { name: 'ICE' })).not.toBeInTheDocument();
  const cards = cafeTemperatureCards([ice]);
  rerender(<MemoryRouter><CafeCompactRows rows={[ice]} temperatureCards={cards} basis="serving" /></MemoryRouter>);
  expect(screen.getAllByRole('rowgroup')).toHaveLength(1);
  expect(screen.queryByRole('button', { name: 'HOT' })).not.toBeInTheDocument();
  expect(within(screen.getByRole('table')).getByRole('link')).toHaveAttribute('href', '/cafe/drinks/ice?basis=serving');
});
