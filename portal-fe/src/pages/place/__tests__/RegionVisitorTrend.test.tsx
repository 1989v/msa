import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import type { RegionVisitorTrend as Trend } from '../../../api/placeApi';
import RegionVisitorTrend from '../RegionVisitorTrend';
afterEach(cleanup);
const trend: Trend = { code: '11', level: 'SIDO', latestDate: '2026-09-02', months: [
  { month: '2026-08', local: 1200.7, outsider: 300.2, foreigner: 25.8 },
  { month: '2026-07', local: 0, outsider: 0, foreigner: 0 },
] };
const reading = () => screen.getByText('월 방문자 합계(추정)').closest('dl')!;
describe('RegionVisitorTrend monthly reading', () => {
  it('shows latest month despite response order, whole estimated totals and repeated-count basis', () => {
    render(<RegionVisitorTrend trend={trend} lang="ko" />);
    expect(screen.getByRole('combobox', { name: '조회 월' })).toHaveValue('2026-08');
    for (const value of ['1,526명', '1,200명', '300명', '25명']) expect(within(reading()).getByText(value)).toBeInTheDocument();
    expect(screen.getByText(/같은 사람이 사흘 방문하면 3명/)).toBeInTheDocument();
    expect(screen.getByText(/출처: 한국관광공사/)).toBeInTheDocument();
    expect(screen.getByText(/2026-09-02까지 공개/)).toBeInTheDocument();
  });
  it('selects another month using a native control, with visible zero values and live announcement', () => {
    render(<RegionVisitorTrend trend={trend} lang="ko" />);
    fireEvent.change(screen.getByRole('combobox', { name: '조회 월' }), { target: { value: '2026-07' } });
    expect(within(reading()).getAllByText('0명')).toHaveLength(4);
    expect(reading().parentElement).toHaveAttribute('aria-live', 'polite');
    expect(screen.getByRole('option', { name: '2026년 7월' })).toBeInTheDocument();
  });
  it('resets the selected month for another region', () => {
    const { rerender } = render(<RegionVisitorTrend trend={trend} lang="ko" />);
    fireEvent.change(screen.getByRole('combobox'), { target: { value: '2026-07' } });
    rerender(<RegionVisitorTrend trend={{ ...trend, code: '26' }} lang="ko" />);
    expect(screen.getByRole('combobox')).toHaveValue('2026-08');
  });
  it('supports English labels and explains repeated daily counts', () => {
    render(<RegionVisitorTrend trend={trend} lang="en" />);
    expect(screen.getByRole('combobox', { name: 'Month to view' })).toHaveValue('2026-08');
    expect(screen.getByRole('option', { name: 'Aug 2026' })).toBeInTheDocument();
    expect(screen.getByText('Monthly visitor total (estimated)')).toBeInTheDocument();
    expect(screen.getByText(/One person visiting on three days counts as 3/)).toBeInTheDocument();
  });
  it('avoids misleading totals when no complete month is available', () => {
    render(<RegionVisitorTrend trend={{ ...trend, months: [] }} lang="ko" />);
    expect(screen.queryByRole('combobox')).not.toBeInTheDocument();
    expect(screen.queryByText('월 방문자 합계(추정)')).not.toBeInTheDocument();
  });
});
