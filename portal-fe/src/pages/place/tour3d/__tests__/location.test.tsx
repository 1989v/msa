import { act, cleanup, renderHook } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { distanceBearing, localMeters, useLiveLocation, validFix } from '../location';
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
const position = (latitude = 37.58, longitude = 126.98, accuracy = 12) => ({ coords: { latitude, longitude, accuracy }, timestamp: 123 }) as GeolocationPosition;
describe('local location without persistence or transmission', () => {
  it('maps east and south consistently and measures north bearing', () => {
    const origin = { lat: 37, lon: 127 };
    expect(localMeters(origin, origin)).toEqual({ x: 0, z: -0 });
    expect(localMeters({ lat: 36.999, lon: 127.001 }, origin).x).toBeGreaterThan(0);
    expect(localMeters({ lat: 36.999, lon: 127.001 }, origin).z).toBeCloseTo(110.574);
    expect(distanceBearing(origin, { lat: 38, lon: 127 }).bearing).toBe(0);
    expect(distanceBearing(origin, origin).distance).toBe(0);
    expect(validFix(position(NaN))).toBeNull(); expect(validFix(position(37, 127, -1))).toBeNull();
  });
  it('waits for an explicit request, updates fixes and clears on stop and unmount', () => {
    let success!: PositionCallback;
    const watchPosition = vi.fn((callback: PositionCallback) => { success = callback; return 7; });
    const clearWatch = vi.fn();
    vi.stubGlobal('navigator', { geolocation: { watchPosition, clearWatch } });
    const { result, unmount } = renderHook(useLiveLocation);
    expect(watchPosition).not.toHaveBeenCalled();
    act(() => result.current.start());
    expect(watchPosition.mock.calls[0]).toHaveLength(3);
    act(() => success(position())); expect(result.current.fix?.accuracy).toBe(12);
    act(() => result.current.stop()); expect(clearWatch).toHaveBeenCalledWith(7); expect(result.current.fix).toBeNull();
    act(() => success(position())); expect(result.current.fix).toBeNull();
    act(() => result.current.start()); unmount(); expect(clearWatch).toHaveBeenCalledTimes(2);
  });
  it('clears stale coordinates and stops the watch on errors', () => {
    let success!: PositionCallback; let failure!: PositionErrorCallback;
    const clearWatch = vi.fn();
    vi.stubGlobal('navigator', { geolocation: { watchPosition: (a: PositionCallback, b: PositionErrorCallback) => { success = a; failure = b; return 9; }, clearWatch } });
    const { result } = renderHook(useLiveLocation);
    act(() => result.current.start()); act(() => success(position()));
    act(() => failure({ code: 1 } as GeolocationPositionError));
    expect(result.current.fix).toBeNull(); expect(result.current.active).toBe(false); expect(result.current.error).toBe(1); expect(clearWatch).toHaveBeenCalledWith(9);
  });
});
it('stops and clears coordinates on document hiding, without resuming automatically', () => {
 let success!: PositionCallback;
 const watchPosition=vi.fn((cb:PositionCallback)=>{success=cb;return 8;});
 const clearWatch=vi.fn();
 vi.stubGlobal('navigator',{geolocation:{watchPosition,clearWatch}});
 const {result}=renderHook(useLiveLocation);
 act(()=>result.current.start());act(()=>success(position()));
 const spy=vi.spyOn(document,'visibilityState','get').mockReturnValue('hidden');
 act(()=>document.dispatchEvent(new Event('visibilitychange')));
 expect(result.current.active).toBe(false);expect(result.current.fix).toBeNull();expect(clearWatch).toHaveBeenCalledWith(8);
 spy.mockReturnValue('visible');act(()=>document.dispatchEvent(new Event('visibilitychange')));
 expect(watchPosition).toHaveBeenCalledTimes(1);spy.mockRestore();
});
