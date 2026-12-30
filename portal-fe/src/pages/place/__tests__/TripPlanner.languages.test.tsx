import { beforeEach, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { TripPlanner } from '../TripPlanner';
import { TRIP_KEY, tripPresentation, tripShareText, validateTrip, type TripStop } from '../tripPlan';
const original: TripStop = { id: '1', name: '경복궁', lang: 'ko', latitude: 37.57, longitude: 126.97 };
beforeEach(() => {
  localStorage.clear();
  HTMLDialogElement.prototype.showModal = function () { this.setAttribute('open', ''); };
});
it('projects known Japanese and Chinese stops with correct links and untouched originals', () => {
  expect(tripPresentation(original, 'ja')).toMatchObject({ name: '景福宮', href: '/ja/attractions/gyeongbokgung' });
  expect(tripPresentation(original, 'zh-CN')).toMatchObject({ name: '景福宫', href: '/zh-cn/attractions/gyeongbokgung' });
  expect(tripShareText([original], 'ja')).toContain('https://place.1989v.com/ja/attractions/gyeongbokgung');
  expect(original).toMatchObject({ id: '1', name: '경복궁', lang: 'ko' });
});
it('never translates an unlinked stop into a landmark with missing alternate id', () => {
  const unlinked: TripStop = { ...original, id: null, lang: 'en', name: 'Unlinked' };
  expect(tripPresentation(unlinked, 'ja')).toMatchObject({ name: 'Unlinked', href: '', fallback: true });
  expect(tripShareText([unlinked], 'zh-CN')).not.toContain('https://');
});
it('preserves Korean identity with reviewed coordinates while editing Japanese and Chinese', async () => {
  const view = render(<TripPlanner lang="ja" itinerary={[original]} />);
  fireEvent.click(screen.getByRole('button', { name: 'コースを旅程に追加' }));
  expect(await screen.findByRole('link', { name: '景福宮' })).toBeTruthy();
  expect(JSON.parse(localStorage.getItem(TRIP_KEY)!)).toEqual([{...original,latitude:37.5796,longitude:126.977}]);
  view.rerender(<TripPlanner lang="zh-CN" itinerary={[original]} />);
  expect(await screen.findByRole('link', { name: '景福宫' })).toBeTruthy();
  fireEvent.click(screen.getByRole('button', { name: '将路线加入行程' }));
  expect(JSON.parse(localStorage.getItem(TRIP_KEY)!)).toEqual([{...original,latitude:37.5796,longitude:126.977}]);
});
it('clears stale copy fallback after share language changes', async () => {
  Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: vi.fn().mockRejectedValue(new Error('denied')) } });
  render(<TripPlanner lang="ko" itinerary={[original]} />);
  fireEvent.click(screen.getByRole('button', { name: '코스 방문지를 내 일정에 추가' }));
  fireEvent.change(screen.getByRole('combobox', { name: '공유 언어' }), { target: { value: 'ja' } });
  fireEvent.click(screen.getByRole('button', { name: '여행 일정 복사' }));
  await waitFor(() => expect(screen.getByRole('textbox').textContent).toContain('景福宮'));
  fireEvent.change(screen.getByRole('combobox', { name: '공유 언어' }), { target: { value: 'zh-CN' } });
  expect(screen.queryByRole('textbox')).toBeNull();
});

it('preserves coordinates for unregistered places and hand-entered custom stops',()=>{
 const unrelated:TripStop={...original,id:'999999999999',name:'Unregistered'};
 const custom:TripStop={...original,id:null,name:'Custom'};
 expect(validateTrip([unrelated,custom])).toEqual([unrelated,custom]);
 expect(original).toMatchObject({id:'1',name:'경복궁',lang:'ko',latitude:37.57,longitude:126.97});
});
