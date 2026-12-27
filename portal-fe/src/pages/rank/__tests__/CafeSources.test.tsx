import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { CafeSources } from '../CafeSources';

describe('official source and correction provenance', () => {
  it('labels original official source separately from corrected field evidence', () => {
    const drink = { brandName: '달콤커피', sourceUrl: 'https://corrected.example/row', checkedAt: '2026-10-21', officialSourceUrl: 'https://official.example/original', officialCheckedAt: '2026-10-19', correctionEvidence: { sugarG: { evidenceUrl: 'https://evidence.example/table', evidenceCheckedAt: '2026-10-20', reason: '표 판독 교정' } } };
    render(<CafeSources drink={drink} />);
    expect(screen.getByRole('link', { name: '달콤커피 공식 홈페이지 ↗' })).toHaveAttribute('href', 'https://official.example/original');
    expect(screen.getByRole('link', { name: '공식 자료 ↗' })).toHaveAttribute('href', 'https://evidence.example/table');
    expect(screen.getByText(/당류 교정 근거/)).toHaveTextContent('2026-10-20');
    expect(screen.getByText(/수집일/)).toHaveTextContent('2026-10-19');
  });
  it('names the public dataset when the numbers came from it', () => {
    render(<CafeSources drink={{ brandName: '바나프레소', sourceUrl: 'https://www.data.go.kr/data/15127578/openapi.do', checkedAt: '2026-12-01', notes: '자료 기준일 2025-11-20' }} />);
    expect(screen.getByRole('link', { name: '식약처 식품영양성분 공공데이터 ↗' })).toBeVisible();
    expect(screen.getByText(/수집일/)).toHaveTextContent('자료 기준일 2025-11-20 · 수집일 2026-12-01');
  });
});
