import {cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react';
import {afterEach,beforeEach,expect,it,vi} from 'vitest';
import TravelRecordReview from '../TravelRecordReview';
import {candidateRecord,writeTravelRecords,readTravelRecords} from '../records';
import {setRecordingEnabled} from '../recordSession';
beforeEach(()=>{localStorage.clear();setRecordingEnabled(false);const row=candidateRecord({id:'1'},'Palace',{latitude:37.5796,longitude:126.977,accuracy:10,timestamp:Date.now()},[])!;writeTravelRecords([row,{...row,placeId:'4666',label:'Forest',observedAt:Date.now()}]);});
afterEach(()=>{cleanup();setRecordingEnabled(false);vi.unstubAllGlobals();});
it('shows copyable public map text only after an explicit action and resets it when selection changes or closes',async()=>{
 const fetcher=vi.fn();vi.stubGlobal('fetch',fetcher);
 const {container}=render(<TravelRecordReview lang="en"/>);const details=container.querySelector('details')!;details.open=true;fireEvent(details,new Event('toggle'));
 await screen.findByRole('button',{name:'Show Google Maps links'});expect(screen.queryByRole('textbox',{name:'Google Maps links to copy'})).not.toBeInTheDocument();
 fireEvent.click(screen.getByRole('button',{name:'Show Google Maps links'}));const text=screen.getByRole('textbox',{name:'Google Maps links to copy'});expect(text).toHaveAttribute('readonly');expect((text as HTMLTextAreaElement).value).toContain('https://www.google.com/maps/dir/');expect(container.querySelector('a[href*="google.com"]')).toBeNull();expect(fetcher).not.toHaveBeenCalled();
 fireEvent.click(screen.getByRole('checkbox',{name:/1\. Palace/}));await waitFor(()=>expect(screen.queryByRole('textbox',{name:'Google Maps links to copy'})).not.toBeInTheDocument());fireEvent.click(screen.getByRole('button',{name:'Show Google Maps links'}));expect((screen.getByRole('textbox',{name:'Google Maps links to copy'}) as HTMLTextAreaElement).value).toContain('/maps/search/');
 details.open=false;fireEvent(details,new Event('toggle'));expect(screen.queryByRole('textbox',{name:'Google Maps links to copy'})).not.toBeInTheDocument();
});
it('deletes single/all records immediately and exposes a separate stop control',async()=>{
 setRecordingEnabled(true);const {container}=render(<TravelRecordReview lang="en"/>);const details=container.querySelector('details')!;details.open=true;fireEvent(details,new Event('toggle'));
 fireEvent.click(await screen.findByRole('button',{name:'Palace · Delete this record'}));expect(readTravelRecords().records).toHaveLength(1);
 fireEvent.click(screen.getByRole('button',{name:'Stop travel records'}));expect(screen.queryByRole('button',{name:'Stop travel records'})).not.toBeInTheDocument();
 fireEvent.click(screen.getByRole('button',{name:'Clear all travel records'}));expect(readTravelRecords().records).toEqual([]);
});
it.each([['ko','Google 지도 링크 보기'],['ja','Googleマップのリンクを見る'],['zh-CN','查看Google地图链接']] as const)('localizes review actions in %s',(lang,label)=>{
 const {container}=render(<TravelRecordReview lang={lang}/>);const details=container.querySelector('details')!;details.open=true;fireEvent(details,new Event('toggle'));expect(screen.getByRole('button',{name:label})).toBeInTheDocument();
});

it('keeps selected notes across added selections and preview, and removes deselected notes',async()=>{
 render(<TravelRecordReview lang="en" embedded/>);await screen.findByRole('checkbox',{name:/1\. Palace/});const forest=screen.getByRole('checkbox',{name:/2\. Forest/});
 fireEvent.click(forest);fireEvent.change(screen.getByRole('textbox',{name:'Photo / place note'}),{target:{value:'Keep me'}});fireEvent.click(forest);expect(screen.getAllByRole('textbox',{name:'Photo / place note'})[0]).toHaveValue('Keep me');
 fireEvent.click(screen.getByRole('button',{name:/Preview report/}));expect(screen.getAllByText('Keep me')).toHaveLength(2);fireEvent.click(screen.getByRole('button',{name:'Close preview'}));expect(screen.getAllByRole('textbox',{name:'Photo / place note'})[0]).toHaveValue('Keep me');fireEvent.click(screen.getByRole('checkbox',{name:/1\. Palace/}));fireEvent.click(screen.getByRole('checkbox',{name:/1\. Palace/}));expect(screen.getAllByRole('textbox',{name:'Photo / place note'})[0]).toHaveValue('');
});
it('invalidates a preview after another tab deletes the underlying records',async()=>{
 render(<TravelRecordReview lang="en" embedded/>);await screen.findByRole('button',{name:/Preview report/});fireEvent.click(screen.getByRole('button',{name:/Preview report/}));localStorage.clear();fireEvent(window,new StorageEvent('storage',{key:null}));await waitFor(()=>expect(screen.queryByRole('button',{name:'Print / save PDF'})).not.toBeInTheDocument());expect(screen.getByRole('button',{name:/Preview report/})).toBeDisabled();
});
