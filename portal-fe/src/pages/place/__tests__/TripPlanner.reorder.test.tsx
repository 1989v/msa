import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { TripPlanner } from '../TripPlanner';
import { containsCourse, TRIP_KEY, type TripStop } from '../tripPlan';
import type { Attraction } from '../../../api/placeApi';
const stops: TripStop[] = ['A', 'B', 'C', 'D'].map((name, i) => ({ id: String(i + 1), name, lang: 'en', latitude: null, longitude: null }));
const order = () => JSON.parse(localStorage.getItem(TRIP_KEY)!).map((s: TripStop) => s.name);
beforeEach(() => {
  localStorage.setItem(TRIP_KEY, JSON.stringify(stops));
  HTMLDialogElement.prototype.showModal = function () { this.setAttribute('open', ''); };
  HTMLDialogElement.prototype.close = function () { this.removeAttribute('open'); };
  class TestPointerEvent extends MouseEvent { pointerId = 1; }
  vi.stubGlobal('PointerEvent', TestPointerEvent);
  vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function (this: HTMLElement) {
    const index = this.hasAttribute('data-trip-row') ? [...this.parentElement!.children].indexOf(this) : 0;
    return { x: 0, y: index * 80, top: index * 80, bottom: this.classList.contains('place-trip-body') ? 400 : index * 80 + 80, left: 0, right: 500, width: 500, height: this.classList.contains('place-trip-body') ? 400 : 80, toJSON() {} };
  });
});
afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.unstubAllGlobals(); });
function open() { render(<TripPlanner lang="en" />); fireEvent.click(screen.getByRole('button', { name: 'My trip' })); }
it('keeps occurrence counts while recognizing reordered courses', () => {
  expect(containsCourse([stops[1], stops[0], stops[0]], [stops[0], stops[1], stops[0]])).toBe(true);
  expect(containsCourse(stops, [stops[0], stops[0]])).toBe(false);
  expect(containsCourse([{ ...stops[0], id: null, name: 'one' }], [{ ...stops[0], id: null, name: 'two' }])).toBe(false);
});
it('keyboard reorders with stable focus and undo restores the previous order', async () => {
  open(); const handle = screen.getByRole('button', { name: 'A reorder' }); handle.focus();
  fireEvent.keyDown(handle, { key: 'ArrowDown' });
  expect(order()).toEqual(['B', 'A', 'C', 'D']);
  expect(screen.getByRole('button', { name: 'A reorder' })).toBe(handle);
  expect(screen.getByRole('status')).toHaveTextContent('A moved to stop 2.');
  fireEvent.click(screen.getByRole('button', { name: 'Undo' }));
  expect(order()).toEqual(['A', 'B', 'C', 'D']);
});
it('drags first to center of third, persists only once, and uses release coordinates', () => {
  open(); const write = vi.spyOn(Storage.prototype, 'setItem');
  fireEvent.pointerDown(screen.getByRole('button', { name: 'A reorder' }), { button: 0, clientY: 40, clientX: 100 });
  fireEvent.pointerMove(window, { clientY: 120, clientX: 100 });
  expect(write).not.toHaveBeenCalled();
  fireEvent.pointerUp(window, { clientY: 200, clientX: 100 });
  expect(order()).toEqual(['B', 'C', 'A', 'D']);
  expect(write).toHaveBeenCalledTimes(1);
});
it('keeps slight movement in its row and cancels outside, Escape, pointercancel and lost capture', () => {
  open(); const write = vi.spyOn(Storage.prototype, 'setItem');
  const handle = screen.getByRole('button', { name: 'A reorder' });
  for (const end of ['slight', 'outside', 'Escape', 'pointercancel', 'lostpointercapture']) {
    fireEvent.pointerDown(handle, { button: 0, clientY: 40, clientX: 100 });
    fireEvent.pointerMove(window, { clientY: end === 'slight' ? 48 : 200, clientX: 100 });
    if (end === 'Escape') fireEvent.keyDown(window, { key: 'Escape' });
    else if (end === 'pointercancel') fireEvent.pointerCancel(window);
    else if (end === 'lostpointercapture') fireEvent.lostPointerCapture(handle);
    else fireEvent.pointerUp(window, { clientY: end === 'outside' ? 500 : 48, clientX: 100 });
  }
  expect(write).not.toHaveBeenCalled(); expect(order()).toEqual(['A', 'B', 'C', 'D']);
});
it('clears undo and pending drag on cross-tab changes', () => {
  open(); fireEvent.keyDown(screen.getByRole('button', { name: 'A reorder' }), { key: 'ArrowDown' });
  fireEvent.pointerDown(screen.getByRole('button', { name: 'A reorder' }), { button: 0, clientY: 120, clientX: 100 });
  localStorage.removeItem(TRIP_KEY);
  fireEvent(window, new StorageEvent('storage', { key: TRIP_KEY, newValue: null }));
  fireEvent.pointerUp(window, { clientY: 200, clientX: 100 });
  expect(screen.queryByRole('button', { name: 'Undo' })).toBeNull();
  expect(localStorage.getItem(TRIP_KEY)).toBeNull();
});
it('reopening a reordered imported course does not add duplicates', () => {
  const course = { id: '99', lang: 'en', contentTypeId: '25', courseStops: stops.map((stop, order) => ({ order, attractionId: Number(stop.id), name: stop.name })) } as Attraction;
  render(<TripPlanner lang="en" attraction={course} />);
  fireEvent.click(screen.getByRole('button', { name: 'Add course stops to my trip' }));
  fireEvent.keyDown(screen.getByRole('button', { name: 'A reorder' }), { key: 'ArrowDown' });
  fireEvent.click(screen.getByRole('button', { name: 'Close' }));
  fireEvent.click(screen.getByRole('button', { name: 'Add course stops to my trip' }));
  expect(order()).toEqual(['B', 'A', 'C', 'D']);
  expect(screen.getByRole('status')).toHaveTextContent('This course is already in your trip.');
});
it('drags the third stop to the first and exposes a pointer-following preview without writing', () => {
  open(); const write = vi.spyOn(Storage.prototype, 'setItem');
  fireEvent.pointerDown(screen.getByRole('button', { name: 'C reorder' }), { button: 0, clientY: 200, clientX: 100 });
  fireEvent.pointerMove(window, { clientY: 40, clientX: 100 });
  expect(document.querySelector('.is-dragging .place-trip-row')).toHaveStyle({ transform: 'translateY(-160px) scale(1.015)' });
  expect(write).not.toHaveBeenCalled();
  fireEvent.pointerUp(window, { clientY: 40, clientX: 100 });
  expect(order()).toEqual(['C', 'A', 'B', 'D']);
});
it('auto-scrolls only the internal body near its edge and does not save on cancel', () => {
  open(); const write = vi.spyOn(Storage.prototype, 'setItem');
  const body = document.querySelector('.place-trip-body')!;
  fireEvent.pointerDown(screen.getByRole('button', { name: 'A reorder' }), { button: 0, clientY: 40, clientX: 100 });
  fireEvent.pointerMove(window, { clientY: 390, clientX: 100 });
  expect(body.scrollTop).toBeGreaterThan(0);
  expect(document.documentElement.scrollTop).toBe(0);
  fireEvent.pointerCancel(window);
  expect(write).not.toHaveBeenCalled();
});
it('hides row actions until More is opened and undo restores a deleted occurrence', () => {
  open();
  expect(screen.queryByRole('button', { name: 'B remove' })).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: 'B More' }));
  fireEvent.click(screen.getByRole('button', { name: 'B remove' }));
  expect(order()).toEqual(['A', 'C', 'D']);
  fireEvent.click(screen.getByRole('button', { name: 'Undo' }));
  expect(order()).toEqual(['A', 'B', 'C', 'D']);
});
