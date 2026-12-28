import { describe, it, expect } from 'vitest';
import { guideAtSurface, tapGesture } from './guide-picking';
const building = { ring: [-10,-10,10,-10,10,10,-10,10] };
const mapped = new Map([['guide', building]]);
const pointer = (x = 0, id = 1, primary = true) => ({ pointerId:id, clientX:x, clientY:0, isPrimary:primary, button:0 });
describe('closest surface building selection', () => {
 it('accepts a mapped roof or wall but rejects trees, ground and out-of-footprint hits', () => {
  expect(guideAtSurface('tile', 0, 0, [building], mapped)).toBe('guide');
  for (const material of ['leaf','bark','paving','soil','grass','water']) expect(guideAtSurface(material,0,0,[building],mapped)).toBeUndefined();
  expect(guideAtSurface('tile',30,30,[building],mapped)).toBeUndefined();
 });
 it('rejects overlapping buildings and an unmapped obstruction', () => {
  const obstruction = {...building};
  expect(guideAtSurface('tile',0,0,[building,obstruction],mapped)).toBeUndefined();
  expect(guideAtSurface('tile',0,0,[obstruction],mapped)).toBeUndefined();
 });
});
describe('tap gesture', () => {
 it('accepts a tap once', () => { const g=tapGesture(); g.down(pointer()); expect(g.up(pointer())).toBe(true); expect(g.up(pointer())).toBe(false); });
 it('rejects drags even after returning to the start', () => { const g=tapGesture(); g.down(pointer()); g.move(pointer(30)); g.move(pointer()); expect(g.up(pointer())).toBe(false); });
 it('rejects pinch, cancellation and a mismatched pointer', () => {
  const g=tapGesture(); g.down(pointer()); g.down(pointer(0,2,false)); expect(g.up(pointer())).toBe(false);
  g.down(pointer()); g.cancel(); expect(g.up(pointer())).toBe(false);
  g.down(pointer()); expect(g.up(pointer(0,2))).toBe(false);
 });
});
