import { beforeEach, describe, expect, it, vi } from 'vitest';
import { cafeShortcutFallback, countCommittedCafeShortcut, resolveCafeShortcut } from '../cafeShortcuts';
import { recordCafeShortcut } from '../../../api/rankingApi';
vi.mock('../../../api/rankingApi',()=>({recordCafeShortcut:vi.fn()}));
beforeEach(()=>{vi.mocked(recordCafeShortcut).mockReset().mockResolvedValue(undefined);});
describe('anonymous committed shortcut selection',()=>{
 it('sends only canonical allowlisted code/action and deduplicates retries, separate actions, and day rollover',()=>{
  const term=resolveCafeShortcut(' Green Tea Latte ',cafeShortcutFallback)!;
  expect(term.key).toBe('green-tea');
  expect(resolveCafeShortcut('ICE 말차 라테',cafeShortcutFallback)?.key).toBe('green-tea');
  const before=new Date('2026-12-04T14:59:59Z'); const after=new Date('2026-12-04T15:00:00Z');
  countCommittedCafeShortcut(term,'SEARCH',before);countCommittedCafeShortcut(term,'SEARCH',before);
  countCommittedCafeShortcut(term,'SHORTCUT',before);countCommittedCafeShortcut(term,'SEARCH',after);
  expect(recordCafeShortcut).toHaveBeenCalledTimes(3);
  expect(recordCafeShortcut).toHaveBeenNthCalledWith(1,'green-tea','SEARCH');
  expect(recordCafeShortcut).toHaveBeenNthCalledWith(2,'green-tea','SHORTCUT');
  expect(recordCafeShortcut).toHaveBeenNthCalledWith(3,'green-tea','SEARCH');
 });
 it('does not map unregistered raw free text to an invented popularity term',()=>{
  expect(resolveCafeShortcut('my private unusual recipe',cafeShortcutFallback)).toBeUndefined();
  expect(cafeShortcutFallback.map(term=>term.key)).toHaveLength(8);
 });
});
