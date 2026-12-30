import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { tripLink, parseTripLink, mergeTrip } from '../tripLink';
import { TripLinkPreview } from '../TripLinkPreview';
import { TRIP_KEY, type TripStop } from '../tripPlan';
import { fetchAttraction } from '../../../api/placeApi';
vi.mock('../../../api/placeApi', () => ({ fetchAttraction: vi.fn() }));
const a: TripStop = {id:'1',lang:'ko',name:'Private name',latitude:37,longitude:127};
beforeEach(() => {localStorage.clear(); history.replaceState(null,'','/'); HTMLDialogElement.prototype.showModal = function(){this.setAttribute('open','');}; HTMLDialogElement.prototype.close = function(){this.removeAttribute('open');}; vi.mocked(fetchAttraction).mockReset();});
afterEach(() => {cleanup(); vi.restoreAllMocks();});
it('roundtrips all languages with only public IDs, languages and order', () => {
 for(const lang of ['ko','en','ja','zh-CN'] as const) {
 const link = tripLink([a,a],lang)!; const payload = parseTripLink(new URL(link).hash)!;
 expect(payload).toEqual({v:1,lang,stops:[{id:'1',lang:'ko'},{id:'1',lang:'ko'}]});
 expect(decodeURIComponent(link)).not.toContain(a.name); expect(link).not.toContain('latitude');
 }
 expect(tripLink([{...a,id:null}],'ko')).toBeNull();
});
it('rejects malformed, oversized and extra fields',()=>{
 for(const value of [{v:2,lang:'ko',stops:[]},{v:1,lang:'ko',stops:[{id:'../1',lang:'ko'}]},{v:1,lang:'ko',stops:Array(51).fill({id:'1',lang:'ko'})},{v:1,lang:'ko',stops:[{id:'1',lang:'ko',name:'private'}]}]) expect(parseTripLink('#trip='+encodeURIComponent(JSON.stringify(value)))).toBeNull();
 expect(parseTripLink('#trip=%')).toBeNull();
});
it('preserves repeats and existing order with occurrence deduplication and refuses overflow',()=>{
 const b={...a,id:'2'}; expect(mergeTrip([b],[a,b,a])).toEqual([b,a,a]);
 expect(mergeTrip([a,b,a],[a,b,a])).toEqual([a,b,a]); expect(mergeTrip([a],[{...a,id:'21',lang:'en'}])).toEqual([a]);
 expect(mergeTrip(Array(50).fill(a),[b])).toBeNull();
});
it('preview never writes before append and supports undo',async()=>{
 history.replaceState(null,'',new URL(tripLink([a],'ko')!).hash);
 const write=vi.spyOn(Storage.prototype,'setItem');
 vi.mocked(fetchAttraction).mockResolvedValue({id:'1',lang:'ko',title:'Public title'} as never);
 render(<TripLinkPreview lang="ko"/>); expect(write).not.toHaveBeenCalled(); expect(fetchAttraction).not.toHaveBeenCalled();
 await screen.findByText('Public title'); expect(write).not.toHaveBeenCalled();
 fireEvent.click(screen.getByText('확인된 장소만 내 일정에 추가 (1)')); expect(JSON.parse(localStorage.getItem(TRIP_KEY)!)[0].name).toBe('Public title');
 fireEvent.click(screen.getByText('되돌리기')); expect(localStorage.getItem(TRIP_KEY)).toBeNull();
});
it('keeps failed and wrong-identity stops visible; bounds batches; reacts to same-document changes',async()=>{
 history.replaceState(null,'',new URL(tripLink(Array.from({length:8},(_,i)=>({...a,id:String(i+1)})),'en')!).hash);
 vi.mocked(fetchAttraction).mockResolvedValue({id:'999',lang:'en',title:'Wrong'} as never);
 render(<TripLinkPreview lang="en"/>);
 await waitFor(()=>expect(fetchAttraction).toHaveBeenCalledTimes(5)); await waitFor(()=>expect(screen.getByText('Load next places')).not.toBeDisabled());
 expect(screen.getAllByText(/Place unavailable/)).toHaveLength(5); expect(screen.getAllByText(/Not loaded/)).toHaveLength(3); expect(localStorage.getItem(TRIP_KEY)).toBeNull();
 history.replaceState(null,'','#trip=bad'); fireEvent(window,new Event('hashchange')); expect(await screen.findByText('Invalid trip link.')).toBeTruthy();
});
it('validates compact versions, language, IDs and length bounds', () => {
 for (const hash of ['#trip=2.ko.k1','#trip=1.fr.k1','#trip=1.ko.k0','#trip=1.ko.e-1','#trip=1.ko.k1.extra','#trip=1.ko.' + Array(51).fill('k1').join('.'), '#trip=1.ko.k12345678901234567890']) expect(parseTripLink(hash)).toBeNull();
 expect(tripLink(Array(50).fill({...a,id:'1234567890123456789'}),'zh-CN')!.length).toBeLessThan(1200);
});
it.each(['ja','zh-CN'] as const)('shows localized preview and original public place names for %s', async lang => {
 history.replaceState(null,'',new URL(tripLink([{...a,id:'999999999'}],lang)!).hash);
 vi.mocked(fetchAttraction).mockResolvedValue({id:'999999999',lang:'ko',title:'원문 이름'} as never);
 render(<TripLinkPreview lang={lang}/>);
 expect(await screen.findByRole('link',{name:'원문 이름'})).toBeTruthy();
 expect(screen.getByText('(한국어)')).toBeTruthy();
});
it('leaves blocked or invalid storage unchanged and does not silently overwrite it', async () => {
 history.replaceState(null,'',new URL(tripLink([a],'en')!).hash);
 localStorage.setItem(TRIP_KEY,'broken');
 vi.mocked(fetchAttraction).mockResolvedValue({id:'1',lang:'ko',title:'Place'} as never);
 render(<TripLinkPreview lang="en"/>); await screen.findByRole('link');
 fireEvent.click(screen.getByText('Append available places to my trip (1)'));
 expect(localStorage.getItem(TRIP_KEY)).toBe('broken'); expect(screen.getByText('Could not save your trip.')).toBeTruthy();
});
it('close removes only its current fragment and stops queued resolution requests',async()=>{
 history.replaceState(null,'',new URL(tripLink(Array.from({length:8},(_,i)=>({...a,id:String(i+1)})),'en')!).hash);
 let finish!: (value: never) => void;
 vi.mocked(fetchAttraction).mockImplementation(()=>new Promise(resolve=>{finish=resolve;}));
 render(<TripLinkPreview lang="en"/>);
 await waitFor(()=>expect(fetchAttraction).toHaveBeenCalledTimes(2));
 history.replaceState(null,'','#other');
 fireEvent.click(screen.getByRole('button',{name:'Close'}));
 finish({id:'1',lang:'ko',title:'Place'} as never);
 expect(window.location.hash).toBe('#other'); expect(fetchAttraction).toHaveBeenCalledTimes(2);
});
