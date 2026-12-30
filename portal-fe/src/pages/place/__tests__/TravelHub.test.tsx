import {cleanup,fireEvent,render,screen,waitFor,within} from '@testing-library/react';
import {afterEach,beforeEach,expect,it,vi} from 'vitest';
import {TripPlanner} from '../TripPlanner';
import {TRIP_KEY} from '../tripPlan';
import {changeVisit,readVisits} from '../visitPassportStore';
import {candidateRecord,writeTravelRecords} from '../travel-records/records';
import {travelHubCopy} from '../travelHubCopy';
import type {TravelLang} from '../travel/paths';
beforeEach(()=>{localStorage.clear();sessionStorage.clear();HTMLDialogElement.prototype.showModal=function(){this.open=true;};HTMLDialogElement.prototype.close=function(){this.open=false;};});
afterEach(()=>{cleanup();vi.restoreAllMocks();});
const seed=()=>{
 localStorage.setItem(TRIP_KEY,JSON.stringify([{id:'9000001',name:'Schedule only',lang:'ko',latitude:37,longitude:127}]));
 changeVisit({id:'4666',name:'Stamped only',lang:'ko'});
 const record=candidateRecord({id:'1'},'Candidate only',{latitude:37.5796,longitude:126.977,accuracy:10,timestamp:Date.now()},[])!;writeTravelRecords([record]);return record;
};
it.each(['ko','en','ja','zh-CN'] as TravelLang[])('opens one localized hub with separate counts and panels in %s',async(lang)=>{
 seed();const t=travelHubCopy[lang];render(<TripPlanner lang={lang}/>);fireEvent.click(screen.getByRole('button',{name:t.title}));
 const tabs=screen.getByRole('tablist',{name:t.nav});await waitFor(()=>expect(within(tabs).getByRole('tab',{name:new RegExp(t.stamps)})).toHaveTextContent('1'));
 expect(within(tabs).getByRole('tab',{name:new RegExp(t.records)})).toHaveTextContent('1');
 fireEvent.click(within(tabs).getByRole('tab',{name:new RegExp(t.stamps)}));expect(screen.getByRole('link',{name:'Stamped only'})).toBeInTheDocument();expect(screen.getAllByRole('dialog')).toHaveLength(1);
 fireEvent.click(within(tabs).getByRole('tab',{name:new RegExp(t.records)}));await screen.findByRole('checkbox',{name:/Candidate only/});expect(screen.queryByText(t.emptyRecords)).not.toBeInTheDocument();
 expect(screen.queryByRole('button',{name:/Share trip|여행 일정 공유|旅程を共有|分享行程/})).not.toBeInTheDocument();
});
it('supports roving arrows, Home and End and resets the panel scroll',()=>{
 render(<TripPlanner lang="en"/>);fireEvent.click(screen.getByRole('button',{name:'My trip'}));
 const schedule=screen.getByRole('tab',{name:/Itinerary/}),stamps=screen.getByRole('tab',{name:/Visit stamps/}),records=screen.getByRole('tab',{name:/Travel records/});
 document.querySelector('.place-trip-body')!.scrollTop=400;fireEvent.keyDown(schedule,{key:'ArrowRight'});expect(stamps).toHaveFocus();expect(document.querySelector('.place-trip-body')!.scrollTop).toBe(0);expect(schedule).toHaveAttribute('tabindex','-1');
 fireEvent.keyDown(stamps,{key:'End'});expect(records).toHaveFocus();fireEvent.keyDown(records,{key:'Home'});expect(schedule).toHaveFocus();
});
it('retains actual stamp management without nesting a dialog or sharing visits',async()=>{
 const record=seed();const copy=vi.fn().mockResolvedValue(undefined);Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:copy}});
 render(<TripPlanner lang="en"/>);fireEvent.click(screen.getByRole('button',{name:'My trip'}));fireEvent.click(screen.getByRole('tab',{name:/Visit stamps/}));
 fireEvent.click(await screen.findByRole('button',{name:'Delete record: Stamped only'}));expect(readVisits().entries).toEqual([]);
 fireEvent.click(screen.getByRole('tab',{name:/Itinerary/}));fireEvent.click(screen.getByRole('button',{name:'Copy trip text'}));await waitFor(()=>expect(copy).toHaveBeenCalled());
 const shared=copy.mock.calls[0][0];expect(shared).toContain('Schedule only');expect(shared).not.toContain('Stamped only');expect(shared).not.toContain('Candidate only');expect(shared).not.toContain(String(record.observedAt));
});
it('quick-add always opens the itinerary editor',()=>{
 render(<TripPlanner lang="en" initialSection="records" itinerary={[{id:'9000001',name:'New stop',lang:'en',latitude:null,longitude:null}]}/>);
 fireEvent.click(screen.getByRole('button',{name:'Add course stops to my trip'}));expect(screen.getByRole('tab',{name:/Itinerary/})).toHaveAttribute('aria-selected','true');expect(screen.getByRole('link',{name:'New stop'})).toBeInTheDocument();
});
it('opens records from onsite without appending the detail attraction or touching shared schedule',async()=>{
 seed();const before=localStorage.getItem(TRIP_KEY);render(<><TripPlanner lang="en" itinerary={[{id:'1',name:'Do not append',lang:'ko',latitude:null,longitude:null}]}/><TripPlanner lang="en"/></>);fireEvent(window,new CustomEvent('place-open-records',{detail:{lang:'en'},cancelable:true}));expect(screen.getAllByRole('dialog')).toHaveLength(1);expect(screen.getByRole('tab',{name:/Travel records/})).toHaveAttribute('aria-selected','true');await screen.findByRole('checkbox',{name:/Candidate only/});expect(localStorage.getItem(TRIP_KEY)).toBe(before);
});
