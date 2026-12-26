import { fireEvent, render, screen, waitFor, cleanup } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import AttractionAccess from './AttractionAccess';
import { ACCESS_COPY, accessView } from './accessLines';
import type { AttractionAccess as Access } from '../../api/placeApi';
const access: Access = { busCovered: true, stops: [
  { kind: 'RAIL', rank: 1, name: '아주긴이름의중앙환승센터', nameEn: 'A very long interchange station', lines: '1·4호선', distanceM: 1200, baseDate: '2026-12-01' },
  { kind: 'BUS', rank: 1, name: '중앙정류장', nameEn: null, lines: null, distanceM: 150, baseDate: '2026-12-02' },
] };
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
describe('AttractionAccess stop list', () => {
  it.each(['ko', 'en'] as const)('copies visible %s lines, caveat, date and attribution', async (lang) => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    vi.stubGlobal('navigator', { clipboard: { writeText } });
    render(<AttractionAccess access={access} lang={lang} directionsHref="#directions" />);
    const view = accessView(access, lang)!;
    for (const line of view.items) expect(screen.getAllByRole('listitem').some((item) => item.textContent === line)).toBe(true);
    expect(document.querySelector('.place-access-stops-name')).toBeTruthy();
    expect(document.querySelector('.place-access-stops-distance')?.textContent).toContain('1.2km');
    const button = screen.getByRole('button');
    button.focus();
    expect(document.activeElement).toBe(button);
    fireEvent.click(button);
    await waitFor(() => expect(screen.getByRole('status').textContent).toContain(lang === 'ko' ? '복사했습니다' : 'copied'));
    expect(writeText).toHaveBeenCalledWith([ACCESS_COPY[lang].title, ...view.items, view.note, view.source].join('\n'));
  });
  it('reports clipboard rejection', async () => {
    vi.stubGlobal('navigator', { clipboard: { writeText: vi.fn().mockRejectedValue(new Error('denied')) } });
    render(<AttractionAccess access={access} lang="ko" directionsHref="#directions" />);
    fireEvent.click(screen.getByRole('button'));
    await waitFor(() => expect(screen.getByRole('status').textContent).toContain('복사하지 못했습니다'));
  });
  it('reports unavailable clipboard in English', async () => {
    vi.stubGlobal('navigator', {});
    render(<AttractionAccess access={access} lang="en" directionsHref="#directions" />);
    fireEvent.click(screen.getByRole('button'));
    await waitFor(() => expect(screen.getByRole('status').textContent).toContain('Could not copy'));
  });
  it('preserves directions callback and section focus', () => {
    const onDirectionsClick = vi.fn();
    render(<AttractionAccess access={access} lang="ko" directionsHref="#directions" onDirectionsClick={onDirectionsClick} sectionId="transport" />);
    expect(screen.getByRole('region').id).toBe('transport');
    expect(screen.getByRole('region').tabIndex).toBe(-1);
    fireEvent.click(screen.getByRole('link'));
    expect(onDirectionsClick).toHaveBeenCalledOnce();
  });
  it('preserves no-data attribution without offering to copy hidden bus stops', () => {
    render(<AttractionAccess access={{ busCovered: false, stops: [access.stops[1]] }} lang="ko" directionsHref="#directions" />);
    expect(screen.getByText('이 지역은 버스정류장 위치 자료가 없습니다')).toBeTruthy();
    expect(screen.queryByRole('button')).toBeNull();
    expect(screen.getByText(/출처:/)).toBeTruthy();
    expect(screen.queryByText(/자료 기준일/)).toBeNull();
  });
  it('hides absent and empty access', () => {
    const { container, rerender } = render(<AttractionAccess access={null} lang="ko" directionsHref="#directions" />);
    expect(container.innerHTML).toBe('');
    rerender(<AttractionAccess access={{ busCovered: true, stops: [] }} lang="ko" directionsHref="#directions" />);
    expect(container.innerHTML).toBe('');
  });
});
