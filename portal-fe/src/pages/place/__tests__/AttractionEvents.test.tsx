import {cleanup,fireEvent,render,screen} from '@testing-library/react';
import {afterEach,expect,it,vi} from 'vitest';
import AttractionEvents from '../AttractionEvents';
import {nearbyScheduledEvents,regionalEventsHref} from '../nearbyEventWindow';
import type {NearbyPlace} from '../../../api/placeApi';
vi.mock('../TripPlanner',()=>({TripPlanner:()=> <button>Add to trip</button>}));
afterEach(cleanup);
const center={lat:37.5796,lon:126.977};
const event=(id:string,start:string,end:string,lat=center.lat)=>({id,title:`Event ${id}`,lang:'ko',latitude:lat,longitude:center.lon,eventStart:start,eventEnd:end} as NearbyPlace);
const rows=[event('1','2026-12-01','2026-12-31'),event('2','2027-01-01','2027-01-05'),event('3','2026-11-01','2026-11-03'),event('4','2026-12-01','2026-12-31',36)];
it('filters actual event coordinates and dates, including malformed inputs without throwing',()=>{
 expect(nearbyScheduledEvents(rows,center,'2026-12-30','today').map(row=>row.event.id)).toEqual(['1']);
 expect(nearbyScheduledEvents(rows,center,'2026-12-30','today','1')).toEqual([]);
 for(const start of ['2026-99-40','2026-02-30','not-a-date'])expect(nearbyScheduledEvents([event('5',start,start)],center,'2026-12-30','month')).toEqual([]);
 expect(nearbyScheduledEvents([event('6','2026-12-01','2026-12-31',NaN)],center,'2026-12-30','today')).toEqual([]);
});
it('builds service-supported regional period links without claiming regional events are nearby',()=>{
 const url=new URL(regionalEventsHref('26','weekend'));expect(url.hostname).toBe('rank.1989v.com');expect(url.pathname).toBe('/events');expect(url.searchParams.get('region')).toBe('26');expect(url.searchParams.get('period')).toBe('weekend');
 expect(new URL(regionalEventsHref('12')).searchParams.has('region')).toBe(false);
});
it('reveals cached nearby events only on demand and offers the existing itinerary action',()=>{
 const open=vi.fn(),fetcher=vi.fn();vi.stubGlobal('fetch',fetcher);
 const {container}=render(<AttractionEvents lang="en" region="11" events={rows} center={center} today="2026-12-30" onOpen={open}/>);
 expect(screen.queryByText('Event 1')).not.toBeInTheDocument();expect(open).not.toHaveBeenCalled();
 const details=container.querySelector('details')!;details.open=true;fireEvent(details,new Event('toggle'));
 expect(screen.getByRole('link',{name:'Event 1'})).toHaveAttribute('href','/attractions/1');expect(screen.queryByText('Event 2')).not.toBeInTheDocument();expect(open).toHaveBeenCalledOnce();expect(fetcher).not.toHaveBeenCalled();expect(screen.getByRole('button',{name:'Add to trip'})).toBeInTheDocument();vi.unstubAllGlobals();
});
it.each([['ko','행사 함께 보기'],['ja','旅行とあわせて楽しむイベント'],['zh-CN','旅途中的活动']] as const)('localizes regional event links in %s',(lang,title)=>{
 render(<AttractionEvents lang={lang} region="11" center={null} today="2026-12-30"/>);expect(screen.getByRole('region',{name:title})).toBeInTheDocument();
});
