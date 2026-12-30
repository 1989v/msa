import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import { TripPlanner } from '../TripPlanner';
import { importedStops, tripDistance, validateTrip, TRIP_KEY } from '../tripPlan';
import { itineraryArea, itineraryRegion, requestedDuration } from '../searchIntent';
import type { Attraction } from '../../../api/placeApi';
const course = { id:'99', lang:'ko', title:'코스', contentTypeId:'25', courseStops:[
  { order:0, attractionId:90000001, name:'첫 곳', latitude:37, longitude:127 },
  { order:1, attractionId:null, name:'미연계 장소' },
  { order:2, attractionId:90000002, name:'둘째 곳', latitude:37.01, longitude:127 },
  { order:3, attractionId:90000001, name:'첫 곳', latitude:37, longitude:127 },
] } as Attraction;
beforeEach(() => {
  localStorage.clear();
  HTMLDialogElement.prototype.showModal = function () { this.setAttribute('open',''); };
  HTMLDialogElement.prototype.close = function () { this.removeAttribute('open'); };
});
describe('personal trip', () => {
  it('keeps the header trigger in its heading and portals the editor outside headings and action groups', () => {
    render(<h1>Places <span className="place-detail-actions-more"><TripPlanner lang="en" /></span></h1>);
    const trigger = screen.getByRole('button', {name:'My trip'});
    expect(trigger.closest('h1')).not.toBeNull();
    fireEvent.click(trigger);
    const editor = screen.getByRole('dialog');
    expect(editor.parentElement).toBe(document.body);
    expect(editor.closest('h1,h2,h3,.place-detail-actions-more')).toBeNull();
    fireEvent.click(within(editor).getByRole('button', {name:'Close'}));
    expect(editor.hasAttribute('open')).toBe(false);
  });
  it('preserves ordered loops and unmatched placeholders, never bridges missing coordinates', () => {
    const stops = importedStops(course).stops;
    expect(stops.map(s => s.id)).toEqual(['90000001',null,'90000002','90000001']);
    expect(tripDistance(stops[0],stops[1])).toBeNull();
    expect(tripDistance(stops[1],stops[2])).toBeNull();
    expect(tripDistance(stops[2],stops[3])).toBeCloseTo(1.112,2);
  });
  it('validates minimal bounded storage and strips arbitrary fields', () => {
    expect(validateTrip([{ id:'javascript:bad', name:'bad', lang:'ko' }])).toEqual([]);
    expect(validateTrip([{ id:'1', name:'a', lang:'en', latitude:999, longitude:2, token:'secret' }])).toEqual([{id:'1',name:'a',lang:'en',latitude:null,longitude:null}]);
  });
  it('imports, persists, reorders, removes and prevents repeated course imports', () => {
    const view = render(<TripPlanner lang="ko" attraction={course}/>);
    fireEvent.click(screen.getByRole('button',{name:'코스 방문지를 내 일정에 추가'}));
    const dialog = screen.getByRole('dialog');
    expect(within(dialog).getAllByRole('listitem')).toHaveLength(4);
    expect(within(dialog).getByText('미연계 장소')).toBeTruthy();
    expect(within(dialog).getByText('상세 정보 없음')).toBeTruthy();
    fireEvent.click(within(dialog).getByRole('button',{name:'닫기'}));
    fireEvent.click(screen.getByRole('button',{name:'코스 방문지를 내 일정에 추가'}));
    expect(JSON.parse(localStorage.getItem(TRIP_KEY)!)).toHaveLength(4);
    expect(within(dialog).getByRole('status').textContent).toBe('이미 추가한 코스입니다.');
    fireEvent.click(within(dialog).getByRole('button',{name:'둘째 곳 더보기'}));
    fireEvent.click(within(dialog).getByRole('button',{name:'둘째 곳 위로'}));
    expect(JSON.parse(localStorage.getItem(TRIP_KEY)!)[1].id).toBe('90000002');
    fireEvent.click(within(dialog).getByRole('button',{name:'미연계 장소 더보기'}));
    fireEvent.click(within(dialog).getByRole('button',{name:'미연계 장소 삭제'}));
    view.unmount();
    render(<TripPlanner lang="en"/>);
    fireEvent.click(screen.getByRole('button',{name:'My trip'}));
    expect(screen.getAllByRole('listitem')).toHaveLength(3);
  });
  it('declines a whole course if capacity would be exceeded', () => {
    localStorage.setItem(TRIP_KEY, JSON.stringify(Array.from({length:48}, (_,i) => ({id:String(i+100),name:`Place ${i}`,lang:'ko',latitude:null,longitude:null}))));
    render(<TripPlanner lang="en" attraction={course}/>);
    fireEvent.click(screen.getByRole('button',{name:'Add course stops to my trip'}));
    expect(JSON.parse(localStorage.getItem(TRIP_KEY)!)).toHaveLength(48);
    expect(screen.getByRole('status').textContent).toContain('exceed 50');
    expect(screen.getByText(/Known legs only/).textContent).toContain('Unavailable');
  });
  it('keeps a session fallback if browser storage fails', () => {
    localStorage.setItem(TRIP_KEY, JSON.stringify([{id:'42',name:'Old',lang:'en',latitude:null,longitude:null}]));
    const spy = vi.spyOn(Storage.prototype,'setItem').mockImplementation(() => { throw new Error('blocked'); });
    const view = render(<TripPlanner lang="en" attraction={{...course,contentTypeId:'12',id:'33',title:'Single'}}/>);
    fireEvent.click(screen.getByRole('button',{name:'Add to my trip'}));
    expect(screen.getByRole('alert').textContent).toContain('could not save');
    view.unmount();
    render(<TripPlanner lang="en"/>);
    fireEvent.click(screen.getByRole('button',{name:'My trip'}));
    expect(screen.getByRole('link',{name:'Single'})).toBeTruthy();
    spy.mockRestore();
  });
});
it('recognizes unambiguous regional itineraries and exact requested durations', () => {
  expect(itineraryArea('강릉 당일치기')).toEqual({sidoCode:'51',sigunguCode:'150'});
  expect(itineraryArea('전남 1박2일')).toEqual({sidoCode:'12'});
  expect(itineraryRegion('제주 카페 코스')).toBeNull();
  expect(requestedDuration('당일')).toBe('당일');
  expect(requestedDuration('1박 2일')).toBe('1박2일');
  expect(requestedDuration('11박2일')).toBeNull();
});
