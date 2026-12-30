import { render,screen,fireEvent,waitFor,cleanup } from '@testing-library/react';
import { QueryClient,QueryClientProvider } from '@tanstack/react-query';
import { afterEach,expect,it,vi } from 'vitest';
import PlaceAmenities from '../PlaceAmenities';
afterEach(()=>{cleanup();vi.unstubAllGlobals();vi.useRealTimers();});
const show=(lang:'en'|'ja'|'ko'|'zh-CN',lat=37.5,lon=127,client=new QueryClient())=>render(<QueryClientProvider client={client}><PlaceAmenities lang={lang} lat={lat} lon={lon}/></QueryClientProvider>);
function expand(){const summary=screen.getByText(/^(Nearby toilets|周辺のトイレ|주변 화장실|附近公厕)$/);const details=summary.closest('details')!;details.open=true;fireEvent(details,new Event('toggle'));}
it('single disclosure loads OSM; raw version cache is shared between attractions',async()=>{
 const fetch=vi.fn().mockResolvedValue({ok:true,json:async()=>[]});vi.stubGlobal('fetch',fetch);const client=new QueryClient();
 const first=show('en',37.5,127,client);expect(fetch).not.toHaveBeenCalled();expand();
 await waitFor(()=>expect(fetch).toHaveBeenCalledWith('/place-osm/toilets.json'));
 expect(await screen.findByText('No nearby mapped records.')).toBeTruthy();
 first.unmount();show('en',37.6,127,client);expand();await screen.findByText('No nearby mapped records.');expect(fetch).toHaveBeenCalledTimes(1);
});
it('hides Seoul-only controls outside Seoul across languages',()=>{
 for(const lang of ['en','ko','ja','zh-CN'] as const){const view=show(lang,33.5,126.5);expect(screen.queryByRole('button')).toBeNull();view.unmount();}
});
it('hides heat controls in winter, shows them in valid summer, expires after one year',()=>{
 vi.useFakeTimers();vi.setSystemTime(new Date('2026-12-30T03:00:00Z'));let v=show('en');expect(screen.queryByText('View summer heat shelter records')).toBeNull();v.unmount();
 vi.setSystemTime(new Date('2027-07-01T03:00:00Z'));v=show('en');expect(screen.getByText('View summer heat shelter records')).toBeTruthy();expect(screen.getByText('Nearby toilets & heat shelters')).toBeTruthy();v.unmount();
 vi.setSystemTime(new Date('2028-07-01T03:00:00Z'));v=show('en');expect(screen.queryByText('View summer heat shelter records')).toBeNull();
});
it('collapses unspecified OSM fields to one localized note and groups location actions',async()=>{
 vi.stubGlobal('fetch',vi.fn().mockResolvedValue({ok:true,json:async()=>[{id:'n1',lat:37.5,lon:127}]}));
 for(const lang of ['en','ko','ja','zh-CN'] as const){
  const v=show(lang);expand();
  const note={en:'Hours and facilities unconfirmed',ko:'개방시간과 편의시설 정보 미확인',ja:'開放時間と設備は未確認','zh-CN':'开放时间及设施未确认'}[lang];
  expect(await screen.findByText(note)).toBeTruthy();
  expect(v.container.querySelectorAll('li dt')).toHaveLength(0);
  expect(v.container.querySelectorAll('.place-amenities-actions a')).toHaveLength(2);v.unmount();
 }
});
