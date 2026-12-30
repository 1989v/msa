import {afterEach,beforeEach,expect,it,vi} from 'vitest';
beforeEach(()=>{vi.useFakeTimers();sessionStorage.clear();vi.resetModules();});
afterEach(()=>{vi.clearAllTimers();vi.useRealTimers();sessionStorage.clear();});
it('defaults off and persists only a four-hour consent expiry for the same tab document transition',async()=>{
 const first=await import('../recordSession');expect(first.recordingEnabled()).toBe(false);
 first.setRecordingEnabled(true);const raw=sessionStorage.getItem(first.RECORD_OPT_IN_KEY)!;expect(Number(raw)).toBe(Date.now()+first.RECORD_OPT_IN_MS);expect(raw).toMatch(/^\d+$/);
 vi.resetModules();const next=await import('../recordSession');expect(next.recordingEnabled()).toBe(true);
 next.setRecordingEnabled(false);expect(sessionStorage.getItem(next.RECORD_OPT_IN_KEY)).toBeNull();expect(next.recordingEnabled()).toBe(false);first.setRecordingEnabled(false);
});
it('expires without requiring another navigation and an empty new tab stays off',async()=>{
 const session=await import('../recordSession');session.setRecordingEnabled(true);vi.advanceTimersByTime(session.RECORD_OPT_IN_MS+1);expect(session.recordingEnabled()).toBe(false);expect(sessionStorage.getItem(session.RECORD_OPT_IN_KEY)).toBeNull();
 sessionStorage.clear();vi.resetModules();const other=await import('../recordSession');expect(other.recordingEnabled()).toBe(false);
});
