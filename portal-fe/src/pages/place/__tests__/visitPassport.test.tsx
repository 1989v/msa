import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import VisitPassport from '../VisitPassport';
import { changeVisit, readVisits, sameVisit, VISIT_KEY, VISIT_LIMIT, type VisitStamp } from '../visitPassportStore';
const place = { id: '1', name: '경복궁', lang: 'ko' as const, alternateId: '21' };
beforeEach(() => localStorage.clear());
afterEach(() => { cleanup(); vi.restoreAllMocks(); });
describe('explicit local visit stamps', () => {
  it('persists only approved fields, does not write on mount, and restores dates', () => {
    const setter = vi.spyOn(Storage.prototype, 'setItem');
    const { unmount } = render(<VisitPassport lang="ko" place={place} />);
    expect(setter).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole('button', { name: '방문 도장 찍기' }));
    const saved = JSON.parse(localStorage.getItem(VISIT_KEY)!);
    expect(saved).toHaveLength(1);
    expect(Object.keys(saved[0]).sort()).toEqual(['alternateId', 'id', 'lang', 'name', 'visitedAt']);
    unmount();
    render(<VisitPassport lang="ko" place={place} />);
    expect(screen.getByRole('button', { name: '방문 도장 지우기' })).toHaveAttribute('aria-pressed', 'true');
    expect(document.querySelector('time')).toHaveAttribute('datetime', saved[0].visitedAt);
    expect(screen.getByText('경복궁')).toHaveAttribute('href', '/attractions/1');
    expect(screen.getByText(/이 기기에만 저장/)).toBeInTheDocument();
  });
  it('undoes deletion with the original recorded date', () => {
    const visitedAt = '2026-01-02T03:04:05.000Z';
    changeVisit(place, false, visitedAt);
    render(<VisitPassport lang="en" place={place} />);
    fireEvent.click(screen.getByRole('button', { name: 'Remove visit stamp' }));
    expect(readVisits().entries).toEqual([]);
    fireEvent.click(screen.getByRole('button', { name: 'Undo' }));
    expect(readVisits().entries[0].visitedAt).toBe(visitedAt);
  });
  it('deduplicates locale counterparts, including explicit alternate IDs outside the static map', () => {
    changeVisit(place);
    changeVisit({ id: '21', name: 'Gyeongbokgung', lang: 'en', alternateId: '1' });
    expect(readVisits().entries).toHaveLength(1);
    expect(sameVisit({ id: '990001', name: 'One', lang: 'ko', alternateId: '990002' }, { id: '990002', name: 'Two', lang: 'en' })).toBe(true);
  });
  it('fails without losing existing entries when storage is full or blocked', () => {
    changeVisit(place);
    const original = localStorage.getItem(VISIT_KEY);
    vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => { throw new Error('quota'); });
    expect(changeVisit({ id: '500000', name: 'Other', lang: 'ko' }).error).toBe('storage');
    expect(localStorage.getItem(VISIT_KEY)).toBe(original);
    render(<VisitPassport lang="en" place={place} />);
    fireEvent.click(screen.getByRole('button', { name: 'Remove visit stamp' }));
    expect(screen.getByRole('status')).toHaveTextContent('Could not read or save');
    expect(readVisits().entries).toHaveLength(1);
  });
  it('rejects malformed and oversized records without overwriting them', () => {
    for (const value of ['{bad', '[{"id":"javascript:bad"}]', JSON.stringify(Array(VISIT_LIMIT + 1).fill({}))]) {
      localStorage.setItem(VISIT_KEY, value);
      expect(readVisits().error).toBeTruthy();
      expect(changeVisit(place).error).toBeTruthy();
      expect(localStorage.getItem(VISIT_KEY)).toBe(value);
    }
  });
  it('never silently evicts entries at the limit', () => {
    const stamps: VisitStamp[] = Array.from({ length: VISIT_LIMIT }, (_, index) => ({ id: String(900000 + index), name: 'Place', lang: 'ko', visitedAt: new Date().toISOString() }));
    localStorage.setItem(VISIT_KEY, JSON.stringify(stamps));
    expect(changeVisit(place).error).toBe('full');
    expect(readVisits().entries).toHaveLength(VISIT_LIMIT);
    expect(changeVisit(stamps[0], true).entries).toHaveLength(VISIT_LIMIT - 1);
  });
  it.each(['ja', 'zh-CN'] as const)('offers local labels and valid site links in %s with reversible deletion', lang => {
    changeVisit(place);
    render(<VisitPassport lang={lang} place={place} />);
    const link = screen.getByText('경복궁');
    expect(link).toHaveAttribute('href', `${lang === 'ja' ? '/ja' : '/zh-cn'}/attractions/gyeongbokgung`);
    const list = document.querySelector('.visit-passport ul') as HTMLElement;
    fireEvent.click(within(list).getByRole('button', { hidden: true }));
    expect(readVisits().entries).toEqual([]);
    fireEvent.click(screen.getByRole('button', { name: lang === 'ja' ? '訪問スタンプを押す' : '盖上到访印章' }));
    expect(readVisits().entries).toHaveLength(1);
  });
});
