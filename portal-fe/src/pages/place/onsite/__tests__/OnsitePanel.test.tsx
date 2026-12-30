import {cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react';
import {afterEach,beforeEach,expect,it,vi} from 'vitest';
import OnsitePanel from '../OnsitePanel';
import TravelRecordControl from '../../travel-records/TravelRecordControl';
import {representativeCenter} from '../../../../lib/placeCenters';
import {onsiteCopy} from '../copy';
import {TRIP_KEY} from '../../tripPlan';
import {candidateRecord,writeTravelRecords} from '../../travel-records/records';
import {setRecordingEnabled} from '../../travel-records/recordSession';
import {openTourPoint} from '../../tour3d/TourEntry';
vi.mock('../../tour3d/TourEntry',()=>({openTourPoint:vi.fn(),LocalizedTourHost:()=>null}));
const center=representativeCenter({id:'1'})!;
const props={center,label:'Palace',lang:'en' as const,canRetry:false,retry:vi.fn(),saved:false,onRecords:vi.fn()};
beforeEach(()=>{localStorage.clear();setRecordingEnabled(false);window.history.replaceState(null,'','/attractions/1');});
afterEach(()=>{cleanup();vi.restoreAllMocks();vi.unstubAllGlobals();});
it.each(['ko','en','ja','zh-CN'] as const)('has useful manual guide mode without requests or permission in %s',lang=>{
 const fetcher=vi.fn(),permission=vi.fn();vi.stubGlobal('fetch',fetcher);vi.stubGlobal('navigator',{permissions:{query:permission}});render(<OnsitePanel {...props} lang={lang}/>);const t=onsiteCopy[lang];expect(screen.getByText(t.intro)).toBeInTheDocument();expect(screen.getByText(t.noTrip)).toBeInTheDocument();fireEvent.click(screen.getByRole('button',{name:new RegExp(t.first)}));expect(openTourPoint).toHaveBeenCalledWith(expect.objectContaining({id:center.siteId}),expect.any(String));expect(fetcher).not.toHaveBeenCalled();expect(permission).not.toHaveBeenCalled();
});
it('does not load facilities or request location before the mode or explicit facility action',async()=>{
 const fetcher=vi.fn().mockResolvedValue({ok:true,json:async()=>[{id:'wc',lat:center.lat+.001,lon:center.lon,name:'WC'}]});vi.stubGlobal('fetch',fetcher);const geo=vi.fn();vi.stubGlobal('navigator',{geolocation:{getCurrentPosition:geo}});render(<TravelRecordControl identity={{id:'1'}} label="Palace" lang="en"/>);expect(fetcher).not.toHaveBeenCalled();fireEvent.click(screen.getByRole('button',{name:'On-site mode'}));await screen.findByText(onsiteCopy.en.intro);expect(fetcher).not.toHaveBeenCalled();expect(geo).not.toHaveBeenCalled();fireEvent.click(screen.getByRole('button',{name:'Nearby toilets'}));await screen.findByText('111 m');expect(fetcher).toHaveBeenCalledOnce();expect(fetcher).toHaveBeenCalledWith('/place-osm/toilets.json',expect.objectContaining({signal:expect.any(AbortSignal)}));expect(screen.getByText(onsiteCopy.en.distance)).toBeInTheDocument();
});
it('preserves custom next stops without inventing coordinates or links',()=>{
 localStorage.setItem(TRIP_KEY,JSON.stringify([{id:'1',name:'Palace',lang:'ko',latitude:37.5,longitude:127},{id:null,name:'Meet friends',lang:'en',latitude:null,longitude:null}]));render(<OnsitePanel {...props}/>);expect(screen.getByText(/Meet friends/)).toHaveTextContent('No detail link');expect(screen.queryByRole('link')).not.toBeInTheDocument();
});
it('retries only on demand and gives a visible review shortcut after a saved candidate',()=>{const retry=vi.fn(),records=vi.fn();writeTravelRecords([candidateRecord({id:'1'},'Palace',{latitude:center.lat,longitude:center.lon,accuracy:10,timestamp:Date.now()},[])!]);render(<OnsitePanel {...props} canRetry retry={retry} saved onRecords={records}/>);expect(retry).not.toHaveBeenCalled();fireEvent.click(screen.getByRole('button',{name:onsiteCopy.en.retry}));expect(retry).toHaveBeenCalledOnce();fireEvent.click(screen.getByRole('button',{name:onsiteCopy.en.records}));expect(records).toHaveBeenCalledOnce();});
it('shows an honest empty state and supports retry after a public facility error',async()=>{
 const fetcher=vi.fn().mockResolvedValueOnce({ok:false}).mockResolvedValue({ok:true,json:async()=>[]});vi.stubGlobal('fetch',fetcher);render(<OnsitePanel {...props}/>);fireEvent.click(screen.getByRole('button',{name:'Nearby toilets'}));await screen.findByRole('alert');fireEvent.click(screen.getByRole('button',{name:'Nearby toilets'}));fireEvent.click(screen.getByRole('button',{name:'Nearby toilets'}));await waitFor(()=>expect(screen.getByText(onsiteCopy.en.empty)).toBeInTheDocument());
});

it('updates the next stop after a same-tab schedule edit',()=>{
 localStorage.setItem(TRIP_KEY,JSON.stringify([{id:'1',name:'Palace',lang:'ko',latitude:null,longitude:null}]));render(<OnsitePanel {...props}/>);expect(screen.getByText(onsiteCopy.en.noTrip)).toBeInTheDocument();localStorage.setItem(TRIP_KEY,JSON.stringify([{id:'1',name:'Palace',lang:'ko',latitude:null,longitude:null},{id:null,name:'New next stop',lang:'ko',latitude:null,longitude:null}]));fireEvent(window,new Event('place-trip-changed'));expect(screen.getByText(/New next stop/)).toBeInTheDocument();
});
it('selects the actual facility on a local preview without activating an SDK',async()=>{
 const fetcher=vi.fn().mockResolvedValue({ok:true,json:async()=>[{id:'wc',lat:center.lat+.001,lon:center.lon,name:'WC'}]});vi.stubGlobal('fetch',fetcher);render(<OnsitePanel {...props}/>);fireEvent.click(screen.getByRole('button',{name:'Nearby toilets'}));const choice=await screen.findByRole('button',{name:'W1 · Nearby toilets'});fireEvent.click(choice);expect(choice).toHaveAttribute('aria-pressed','true');expect(screen.getByRole('group',{name:'Place location preview'})).toBeInTheDocument();expect(screen.queryByText('Activate interactive map')).not.toBeInTheDocument();expect(fetcher).toHaveBeenCalledOnce();
});
