import { cleanup, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, expect, it, vi } from 'vitest';
import type { CafeDrink } from '../../../api/rankingApi';
import CafeCompactRows from '../CafeCompactRows';
import css from '../CafePage.css?raw';

vi.mock('../useCafeDesktop', () => ({ useCafeDesktop: () => window.innerWidth >= 1024 }));
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
it.each([390, 1440])('keeps the evidence label visible after the serving small at width %i', width => {
  vi.stubGlobal('innerWidth', width);
  // Load the real stylesheet, including the compact small+small suppression rule.
  const style = document.createElement('style'); style.textContent = css; document.head.append(style);
  try {
    const drink = { drinkKey: 'verified', brandSlug: 'a', brandName: 'A', menuName: '라떼', temperature: 'ICE', sizeLabel: 'R', cupVolumeMl: 360, volumeMl: 360, volumeSource: 'ROW', sugarG: 10, kcal: 100, caffeineMg: 30, caffeineStatus: 'DISCLOSED', milkOptions: { status: 'verified', options: ['lactose-free', 'oat'], sourceUrl: 'https://example.com/recipe', checkedAt: '2026-12-06' } } as CafeDrink;
    render(<MemoryRouter><main className="cafe-page"><CafeCompactRows rows={[drink]} basis="serving" /></main></MemoryRouter>);
    const label = screen.getByText('락토프리·오트 변경 가능');
    expect(label.previousElementSibling?.tagName).toBe('SMALL');
    expect(getComputedStyle(label).display).toBe('block');
    expect(label).toBeVisible();
  } finally { style.remove(); }
});
