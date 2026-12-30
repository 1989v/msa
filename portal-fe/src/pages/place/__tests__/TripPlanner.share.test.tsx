import pairs from '../tripLocalePairs.json';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { TripPlanner } from '../TripPlanner';
import { TRIP_KEY, tripShareText } from '../tripPlan';
vi.mock('../../../api/placeApi', () => ({fetchAttraction: vi.fn().mockRejectedValue(new Error('Unavailable'))}));
const stops = [
  { id: '1', name: '경복궁', lang: 'ko', latitude: 37, longitude: 127, token: 'secret' },
  { id: null, name: '연결 없는 곳', lang: 'ko' },
  { id: '1', name: '경복궁', lang: 'ko' },
  { id: '2', name: 'Museum', lang: 'en' },
];
beforeEach(() => {
  HTMLDialogElement.prototype.close = function () { this.removeAttribute('open'); };
  localStorage.clear();
  localStorage.setItem(TRIP_KEY, JSON.stringify(stops));
  HTMLDialogElement.prototype.showModal = function () { this.setAttribute('open', ''); };
});
afterEach(() => { cleanup(); vi.unstubAllGlobals(); vi.restoreAllMocks(); });
function open() { render(<TripPlanner lang="ko" />); fireEvent.click(screen.getByRole('button', { name: '내 여행 일정' })); }
it('shares only ordered public names and canonical links; preserves repeated and unlinked stops', () => {
  expect(tripShareText(stops, 'ko')).toBe('내 여행 일정\n1. 경복궁\nhttps://place.1989v.com/attractions/1\n2. 연결 없는 곳\n3. 경복궁\nhttps://place.1989v.com/attractions/1\n4. Museum\nhttps://place.1989v.com/en/attractions/2');
  expect(tripShareText([{ id: 'https://bad', name: 'bad', lang: 'ko' }], 'en')).toBe('');
  expect(tripShareText(null, 'en')).toBe('');
});
it('invokes native sharing only on a click and handles cancellation without clipboard writes', async () => {
  const share = vi.fn().mockRejectedValue(new DOMException('cancelled', 'AbortError'));
  const writeText = vi.fn();
  vi.stubGlobal('navigator', { share, clipboard: { writeText } });
  open(); expect(share).not.toHaveBeenCalled(); expect(writeText).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole('button', { name: '여행 일정 공유' }));
  await screen.findByText('공유를 취소했습니다.');
  expect(share).toHaveBeenCalledWith({ title: '내 여행 일정', text: tripShareText(stops, 'ko') });
  expect(writeText).not.toHaveBeenCalled();
});
it('falls back to clipboard and provides selectable text if copying fails', async () => {
  const writeText = vi.fn().mockRejectedValue(new Error('denied'));
  vi.stubGlobal('navigator', { clipboard: { writeText } });
  open();
  fireEvent.click(screen.getByRole('button', { name: '여행 일정 공유' }));
  expect(await screen.findByRole('textbox', { name: '복사할 여행 일정' })).toHaveValue(tripShareText(stops, 'ko'));
  writeText.mockResolvedValue(undefined);
  fireEvent.click(screen.getByRole('button', { name: '여행 일정 복사' }));
  await screen.findByText('여행 일정을 복사했습니다.');
});
it('clears in-memory copies when another tab deletes storage and does not resurrect on reopen', async () => {
  open();
  localStorage.removeItem(TRIP_KEY);
  fireEvent(window, new StorageEvent('storage', { key: TRIP_KEY, newValue: null }));
  await waitFor(() => expect(screen.queryByRole('link', { name: 'Museum' })).toBeNull());
  expect(screen.getByRole('button', { name: '여행 일정 공유' })).toBeDisabled();
  fireEvent.click(screen.getByRole('button', { name: '내 여행 일정' }));
  expect(screen.queryByRole('link', { name: 'Museum' })).toBeNull();
});
it('discards malformed storage rather than recovering an old in-memory itinerary', () => {
  open();
  localStorage.setItem(TRIP_KEY, '{bad');
  fireEvent.click(screen.getByRole('button', { name: '내 여행 일정' }));
  expect(screen.queryByRole('link', { name: 'Museum' })).toBeNull();
});
it('shares the English itinerary and falls back to copying after native failure', async () => {
  const share = vi.fn().mockResolvedValue(undefined);
  const writeText = vi.fn().mockResolvedValue(undefined);
  vi.stubGlobal('navigator', { share, clipboard: { writeText } });
  render(<TripPlanner lang="en" />);
  fireEvent.click(screen.getByRole('button', { name: 'My trip' }));
  fireEvent.click(screen.getByRole('button', { name: 'Share trip' }));
  await screen.findByText('Trip shared.');
  expect(share).toHaveBeenCalledWith({ title: 'My trip', text: tripShareText(stops, 'en', pairs) });
  share.mockRejectedValue(new Error('Unavailable'));
  fireEvent.click(screen.getByRole('button', { name: 'Share trip' }));
  await screen.findByText('Trip copied.');
  expect(writeText).toHaveBeenCalledWith(tripShareText(stops, 'en', pairs));
});
it('does not restore cached places after storage is removed while unmounted', () => {
  open(); cleanup();
  localStorage.removeItem(TRIP_KEY);
  open();
  expect(screen.queryByRole('link', { name: 'Museum' })).toBeNull();
});
it('uses one distance notice when all consecutive stops lack coordinates', () => {
  open();
  expect(screen.queryByText(/앞 장소부터 거리/)).toBeNull();
  expect(screen.getAllByText(/장소 위치 정보가 없어 직선거리를 계산할 수 없습니다/)).toHaveLength(1);
});
it('shares a compact URL natively and copies the link while retaining text copy', async () => {
 const linked = [{ id:'1', name:'Place', lang:'ko',latitude:null,longitude:null }];
 localStorage.setItem(TRIP_KEY,JSON.stringify(linked));
 const share = vi.fn().mockResolvedValue(undefined), writeText = vi.fn().mockResolvedValue(undefined);
 vi.stubGlobal('navigator',{share,clipboard:{writeText}});
 open(); fireEvent.click(screen.getByRole('button',{name:'여행 일정 공유'}));
 await waitFor(()=>expect(share).toHaveBeenCalledWith({title:'내 여행 일정',url:'https://place.1989v.com#trip=1.ko.k1'}));
 fireEvent.click(screen.getByRole('button',{name:'링크 복사'}));
 await waitFor(()=>expect(writeText).toHaveBeenCalledWith('https://place.1989v.com#trip=1.ko.k1'));
 fireEvent.click(screen.getByRole('button',{name:'여행 일정 복사'}));
 await waitFor(()=>expect(writeText).toHaveBeenCalledWith(tripShareText(linked,'ko',pairs)));
});
it('opens the recipient preview through the root trip entry on a same-document link', async () => {
 localStorage.setItem(TRIP_KEY,JSON.stringify([{id:'1',name:'Place',lang:'ko'}]));
 const writeText=vi.fn().mockResolvedValue(undefined); vi.stubGlobal('navigator',{clipboard:{writeText}});
 open(); fireEvent.click(screen.getByRole('button',{name:'링크 복사'}));
 await waitFor(()=>expect(writeText).toHaveBeenCalled());
 const copied = writeText.mock.calls[0][0] as string;
 history.replaceState(null,'',new URL(copied).hash); fireEvent(window,new Event('hashchange'));
 expect(await screen.findByRole('dialog',{name:'공유받은 여행 일정'})).toBeTruthy();
 expect(screen.getByText('아직 내 일정은 바뀌지 않았습니다.')).toBeTruthy();
 history.replaceState(null,'','/'); fireEvent(window,new Event('hashchange'));
});
