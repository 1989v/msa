import { fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { nearestIndoor, wetPeriods } from '../indoorAlternativeData';
import { replaceTripPlace, TRIP_KEY, type TripStop } from '../tripPlan';
import IndoorAlternatives from '../IndoorAlternatives';
import type { Attraction, WeatherOutlook } from '../../../api/placeApi';
const now = Date.parse('2026-12-29T15:00:00+09:00');
const weather = (source: 'SHORT' | 'MID' = 'SHORT'): WeatherOutlook => ({ sigunguCode: '11110', shortBaseAt: '2026-12-29T11:00', midTmFc: '2026-12-28T18:00', days: [{ date: '2026-12-29', source, min: null, max: null, am: { sky: '비', pop: 80 }, pm: { sky: '흐림', pop: 60 }, allDay: null }] });
const current: TripStop = { id: '1', name: '경복궁', lang: 'ko', latitude: 37.5796, longitude: 126.977 };
const next: TripStop = { id: '17693', name: '대한민국역사박물관', lang: 'ko', latitude: 37.5741, longitude: 126.9775 };
afterEach(() => { vi.restoreAllMocks(); vi.unstubAllGlobals(); localStorage.clear(); });
describe('offline weather alternatives', () => {
  it('uses fresh KST periods, skips finished mornings, rejects stale and invalid data', () => {
    expect(wetPeriods(weather(), now)).toMatchObject([{ period: 'pm', date: '2026-12-29', pop: 60 }]);
    expect(wetPeriods({ ...weather(), shortBaseAt: '2026-12-28T14:59' }, now)).toEqual([]);
    expect(wetPeriods({ ...weather(), shortBaseAt: '2026-12-29T25:00' }, now)).toEqual([]);
    expect(wetPeriods(weather('MID'), now)).toHaveLength(1);
    expect(wetPeriods({ ...weather('MID'), midTmFc: '2026-12-28T08:59' }, now)).toEqual([]);
    const invalid = weather(); invalid.days[0].pm!.pop = 101;
    expect(wetPeriods(invalid, now)).toEqual([]);
  });
  it('finds three nearby candidates, excludes locale self, and honors recovered weekly closures', async () => {
    const { default: snapshot } = await import('../../../../public/place-courses/indoor.json');
    const center = { id: '1', latitude: 37.5796, longitude: 126.977 };
    const matches = nearestIndoor(snapshot.items, center, '2026-12-29');
    expect(matches).toHaveLength(3);
    expect(matches.some(row => row.place.id === '17693')).toBe(true);
    expect(matches.every(row => row.distance <= 5)).toBe(true);
    expect(nearestIndoor(snapshot.items, { ...center, id: '18077', alternateId: '17693' }, '2026-12-29').some(row => row.place.id === '17693')).toBe(false);
    const assembly = snapshot.items.find(row => row.id === '15474')!;
    expect(assembly.closedWeekdays).toEqual(expect.arrayContaining(['SUN', 'MON']));
    expect(nearestIndoor([assembly], { ...center, latitude: assembly.latitude, longitude: assembly.longitude }, '2027-01-03')).toEqual([]);
    expect(nearestIndoor([assembly], { ...center, latitude: assembly.latitude, longitude: assembly.longitude }, '2027-01-04')).toEqual([]);
  });
  it('preserves position and other stops, adds if absent, and guards duplicate replacement', () => {
    const other = { ...current, id: '99999', name: 'Other' };
    expect(replaceTripPlace([other, current, other], current, next).stops).toEqual([other, next, other]);
    expect(replaceTripPlace([other], current, next).stops).toEqual([other, next]);
    expect(replaceTripPlace([current, next], current, next)).toMatchObject({ changed: false, reason: 'duplicate' });
    expect(replaceTripPlace([{ ...current, id: '21', lang: 'en' }], current, next, '21').stops).toEqual([next]);
  });
  it('loads only after a click, explicitly swaps in saved trip and offers undo', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => ({ items: [{ id: next.id, title: next.name, latitude: next.latitude, longitude: next.longitude, closedWeekdays: [] }] }) }));
    HTMLDialogElement.prototype.showModal = function () { this.setAttribute('open', ''); };
    HTMLDialogElement.prototype.close = function () { this.removeAttribute('open'); };
    localStorage.setItem(TRIP_KEY, JSON.stringify([current]));
    render(<IndoorAlternatives lang="ko" attraction={{ ...current, title: current.name, contentTypeId: '12' } as unknown as Attraction} />);
    expect(fetch).not.toHaveBeenCalled();
    document.querySelector('details')!.open = true;
    fireEvent.click(screen.getByRole('button', { name: '실내 여행지 찾기' }));
    await screen.findByText('대한민국역사박물관');
    expect(JSON.parse(localStorage.getItem(TRIP_KEY)!)).toEqual([current]);
    fireEvent.click(screen.getByRole('button', { name: '현재 장소 대신 일정에 담기' }));
    expect(JSON.parse(localStorage.getItem(TRIP_KEY)!)).toEqual([next]);
    fireEvent.click(screen.getByRole('button', { name: '되돌리기' }));
    expect(JSON.parse(localStorage.getItem(TRIP_KEY)!)).toEqual([current]);
  });
});
