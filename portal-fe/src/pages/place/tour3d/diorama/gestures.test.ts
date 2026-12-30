import { afterEach, describe, expect, it, vi } from 'vitest';
import { relayGestures } from './gestures';

/** The test DOM has no pointer events. */
class Pointer extends MouseEvent {
  readonly pointerId: number; readonly isPrimary: boolean;
  constructor(type: string, init: PointerEventInit) { super(type, init); this.pointerId = init.pointerId ?? 0; this.isPrimary = init.isPrimary ?? false; }
}
vi.stubGlobal('PointerEvent', Pointer);
const pointer = (type: string, id: number, x: number, y: number, primary = true) => new PointerEvent(type, { bubbles: true, cancelable: true, pointerId: id, isPrimary: primary, clientX: x, clientY: y });

describe('gestures that start on a marker', () => {
  const host = document.createElement('div'), canvas = document.createElement('canvas'), marker = document.createElement('button');
  host.append(canvas, marker);
  document.body.append(host);
  const pressed = vi.fn(), wheeled = vi.fn(), opened = vi.fn();
  canvas.addEventListener('pointerdown', (event) => pressed(event.pointerId, event.clientX));
  canvas.addEventListener('wheel', (event) => wheeled(event.deltaY));
  marker.addEventListener('click', opened);
  let stop = relayGestures(host, canvas);
  afterEach(() => { vi.clearAllMocks(); stop(); stop = relayGestures(host, canvas); });

  it('zooms the map with the wheel and keeps the page still', () => {
    const event = new WheelEvent('wheel', { bubbles: true, cancelable: true, deltaY: -120 });
    marker.dispatchEvent(event);
    expect(wheeled.mock.calls).toEqual([[-120]]);
    expect(event.defaultPrevented).toBe(true);
  });

  it('leaves a tap to the marker', () => {
    marker.dispatchEvent(pointer('pointerdown', 1, 50, 50));
    marker.dispatchEvent(pointer('pointermove', 1, 52, 51));
    marker.dispatchEvent(pointer('pointerup', 1, 52, 51));
    marker.click();
    expect(pressed).not.toHaveBeenCalled();
    expect(opened).toHaveBeenCalledOnce();
  });

  it('turns a drag into a drag of the map, without opening the marker', () => {
    marker.dispatchEvent(pointer('pointerdown', 1, 50, 50));
    marker.dispatchEvent(pointer('pointermove', 1, 70, 50));
    expect(pressed.mock.calls).toEqual([[1, 50]]);
    marker.dispatchEvent(pointer('pointerup', 1, 70, 50));
    marker.click();
    expect(opened).not.toHaveBeenCalled();
  });

  it('hands both fingers to the map when either one lands on a marker', () => {
    marker.dispatchEvent(pointer('pointerdown', 1, 50, 50));
    canvas.dispatchEvent(pointer('pointerdown', 2, 90, 50, false));
    expect(pressed.mock.calls.map(([id]) => id).sort()).toEqual([1, 2]);
  });
});
