import {act,cleanup,renderHook,waitFor} from '@testing-library/react';
import {afterEach,beforeEach,expect,it,vi} from 'vitest';
import {useTravelObservation} from '../useTravelObservation';
import {setRecordingEnabled,RECORD_OPT_IN_KEY} from '../recordSession';
import {appendTravelRecord,candidateRecord,clearTravelRecords,deleteTravelRecord,TRAVEL_RECORD_KEY,readTravelRecords} from '../records';
let successes:PositionCallback[],failures:PositionErrorCallback[],getPosition:ReturnType<typeof vi.fn>,permission:ReturnType<typeof vi.fn>;
const position=()=>({coords:{latitude:37.5797,longitude:126.9771,accuracy:10},timestamp:Date.now()} as GeolocationPosition);
beforeEach(()=>{
 localStorage.clear();sessionStorage.clear();setRecordingEnabled(false);successes=[];failures=[];
 getPosition=vi.fn((success:PositionCallback,failure:PositionErrorCallback)=>{successes.push(success);failures.push(failure);});permission=vi.fn().mockResolvedValue({state:'granted'});
 vi.stubGlobal('navigator',{geolocation:{getCurrentPosition:getPosition},permissions:{query:permission}});
 vi.spyOn(document,'visibilityState','get').mockReturnValue('visible');
});
afterEach(()=>{cleanup();setRecordingEnabled(false);vi.restoreAllMocks();vi.unstubAllGlobals();});
it('stays off until explicit enable, checks once, and stores no device coordinates',async()=>{
 const {result,rerender}=renderHook(()=>useTravelObservation({id:'1'},'Palace'));
 expect(getPosition).not.toHaveBeenCalled();expect(permission).not.toHaveBeenCalled();expect(sessionStorage.getItem(RECORD_OPT_IN_KEY)).toBeNull();
 act(()=>result.current.enable());await waitFor(()=>expect(getPosition).toHaveBeenCalledOnce());expect(permission).not.toHaveBeenCalled();expect(getPosition.mock.calls[0][2]).toEqual({enableHighAccuracy:true,maximumAge:0,timeout:10000});
 act(()=>successes[0](position()));expect(result.current.status).toBe('saved');
 const raw=localStorage.getItem(TRAVEL_RECORD_KEY)!;expect(raw).not.toContain('37.5797');expect(raw).not.toContain('126.9771');expect(raw).not.toContain('accuracy');
 rerender();expect(getPosition).toHaveBeenCalledOnce();
});
it('checks subsequent attractions only with already-granted permission',async()=>{
 const {result,rerender}=renderHook(({id})=>useTravelObservation({id},'Palace'),{initialProps:{id:'1'}});
 act(()=>result.current.enable());await waitFor(()=>expect(getPosition).toHaveBeenCalledOnce());act(()=>successes[0](position()));
 permission.mockResolvedValue({state:'prompt'});rerender({id:'21'});await waitFor(()=>expect(result.current.status).toBe('permission'));expect(getPosition).toHaveBeenCalledOnce();
});
it('reports genuine denial and allows explicit OFF then ON retry',async()=>{
 const {result}=renderHook(()=>useTravelObservation({id:'1'},'Palace'));
 act(()=>result.current.enable());await waitFor(()=>expect(getPosition).toHaveBeenCalledOnce());act(()=>failures[0]({code:1} as GeolocationPositionError));expect(result.current.status).toBe('denied');
 act(()=>result.current.stop());act(()=>result.current.enable());await waitFor(()=>expect(getPosition).toHaveBeenCalledTimes(2));
});
it.each(['stop','clear','delete','hide','unmount'] as const)('discards a late location response after %s',async(action)=>{
 const initial=candidateRecord({id:'1'},'Earlier',{latitude:37.5796,longitude:126.977,accuracy:10,timestamp:Date.now()-1000},[],Date.now())!;appendTravelRecord(initial);
 const {result,unmount}=renderHook(()=>useTravelObservation({id:'1'},'Palace'));
 act(()=>result.current.enable());await waitFor(()=>expect(getPosition).toHaveBeenCalledOnce());
 if(action==='stop')act(()=>result.current.stop());
 if(action==='clear')act(()=>{clearTravelRecords();});
 if(action==='delete')act(()=>{deleteTravelRecord(initial.placeId,initial.observedAt);});
 if(action==='hide'){vi.spyOn(document,'visibilityState','get').mockReturnValue('hidden');act(()=>document.dispatchEvent(new Event('visibilitychange')));}
 if(action==='unmount')unmount();
 const before=localStorage.getItem(TRAVEL_RECORD_KEY);act(()=>successes[0](position()));expect(localStorage.getItem(TRAVEL_RECORD_KEY)).toBe(before);
});
it('does not check while another modal occludes the detail and never prompts after a tab-restored opt-in',async()=>{
 const dialog=document.createElement('dialog');dialog.open=true;document.body.append(dialog);
 act(()=>setRecordingEnabled(true));const {unmount}=renderHook(()=>useTravelObservation({id:'1'},'Palace'));
 await act(async()=>{await Promise.resolve();});expect(getPosition).not.toHaveBeenCalled();dialog.remove();unmount();
 permission.mockResolvedValue({state:'denied'});renderHook(()=>useTravelObservation({id:'21'},'Palace'));
 await waitFor(()=>expect(permission).toHaveBeenCalled());expect(getPosition).not.toHaveBeenCalled();expect(readTravelRecords().records).toEqual([]);
});
it('retries a failed check only once with already granted permission without renewing tab expiry',async()=>{
 const {result}=renderHook(()=>useTravelObservation({id:'1'},'Palace'));act(()=>result.current.enable());await waitFor(()=>expect(getPosition).toHaveBeenCalledOnce());act(()=>failures[0]({code:2} as GeolocationPositionError));const expiry=sessionStorage.getItem(RECORD_OPT_IN_KEY);expect(result.current.canRetry).toBe(true);act(()=>result.current.retry());await waitFor(()=>expect(getPosition).toHaveBeenCalledTimes(2));expect(permission).toHaveBeenCalledOnce();expect(sessionStorage.getItem(RECORD_OPT_IN_KEY)).toBe(expiry);act(()=>failures[1]({code:2} as GeolocationPositionError));expect(result.current.canRetry).toBe(false);act(()=>result.current.retry());expect(getPosition).toHaveBeenCalledTimes(2);
});
it('retry never prompts for denied permission or accepts a late callback after stopping',async()=>{
 const {result}=renderHook(()=>useTravelObservation({id:'1'},'Palace'));act(()=>result.current.enable());await waitFor(()=>expect(getPosition).toHaveBeenCalledOnce());act(()=>failures[0]({code:1} as GeolocationPositionError));permission.mockResolvedValue({state:'denied'});act(()=>result.current.retry());await waitFor(()=>expect(permission).toHaveBeenCalledOnce());expect(getPosition).toHaveBeenCalledOnce();act(()=>result.current.stop());act(()=>successes[0](position()));expect(readTravelRecords().records).toEqual([]);
});
