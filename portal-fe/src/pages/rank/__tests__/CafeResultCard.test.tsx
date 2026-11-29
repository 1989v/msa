import { fireEvent, render, screen, within } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import type { CafeDrink } from '../../../api/rankingApi';
import CafeResultCard from '../CafeResultCard';

const drink = {
  drinkKey: 'decaf-latte', menuName: '디카페인 라떼', brandSlug: 'starbucks', brandName: '스타벅스',
  drinkGroup: '라떼', temperature: 'ICE', sizeLabel: 'Tall', cupVolumeMl: 400,
  volumeSource: 'WEIGHT_ESTIMATE', servingBasis: '제공량(g) 400', sugarG: 8, caffeineMg: 5,
  caffeineStatus: 'DECAF', kcal: 160, sugarPer100ml: 2, caffeinePer100ml: 1.25, kcalPer100ml: 40,
  sourceUrl: 'https://example.com/menu', checkedAt: '2026-11-29',
} as CafeDrink;

function card(value: CafeDrink | null, basis: 'serving' | '100ml' = 'serving') {
  return render(<MemoryRouter><CafeResultCard drink={value} brandSlug="starbucks" brandName="스타벅스" metric="caffeine" basis={basis} rank={2} fallbackMenuName="라떼" /></MemoryRouter>);
}

describe('shared café recipe card', () => {
  it('combines menu artwork, brand, rank, variant and the active metric while folding secondary facts', () => {
    const view = card(drink);
    expect(view.container.querySelector('.cafe-result-card .cafe-drink-image')).not.toBeNull();
    expect(view.container.querySelector('.cafe-brand-badge img')).toHaveAttribute('src', '/cafe/brands/starbucks.png');
    expect(screen.getByLabelText('순위 2')).toHaveTextContent('2');
    expect(screen.getByLabelText('카페인 5mg')).toHaveTextContent('디카페인');
    expect(screen.getByText(/400g\(≈400ml 추정\)/)).toBeInTheDocument();
    expect(screen.getByRole('link', { name: '디카페인 라떼' })).toHaveAttribute('href', '/cafe/drinks/decaf-latte?basis=serving');
    const details = screen.getByText('상세 영양정보 · 출처').closest('details')!;
    expect(details).not.toHaveAttribute('open');
    fireEvent.click(within(details).getByText('상세 영양정보 · 출처'));
    expect(within(details).getByRole('link', { name: '공식 영양정보 원문 ↗' })).toHaveAttribute('href', drink.sourceUrl);
  });
  it('does not invent a recipe or zero metric while a nearby variant still needs choosing', () => {
    const view = card(null);
    expect(screen.getByRole('heading', { name: '음료 선택 필요' })).toBeInTheDocument();
    expect(screen.getByLabelText('카페인 선택 필요')).toBeInTheDocument();
    expect(screen.queryByRole('link')).not.toBeInTheDocument();
    expect(view.container.querySelector('.cafe-drink-image')).not.toBeNull();
  });
  it('keeps missing 100ml values distinct from zero and preserves the decaf status', () => {
    card({ ...drink, volumeSource: 'ROW', servingBasis: null, cupVolumeMl: null, caffeinePer100ml: null }, '100ml');
    const metric = screen.getByLabelText('카페인 산출 불가 / 100ml');
    expect(metric).toHaveTextContent('산출 불가');
    expect(metric).toHaveTextContent('디카페인');
    expect(screen.getByText(/용량 미표시|400g/)).toBeInTheDocument();
  });
});
