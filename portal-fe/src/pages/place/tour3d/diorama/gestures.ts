/** Finger travel in CSS pixels after which a press is a drag, not a tap. */
const SLIP = 6;

/**
 * Labels and markers lie over the canvas. A wheel, drag or pinch that starts on one belongs to the map all the same,
 * while a plain tap stays with the button. Returns the function that removes the listeners.
 */
export function relayGestures(host: HTMLElement, canvas: HTMLCanvasElement): () => void {
  const held = new Map<number, PointerEvent>(), down = new Set<number>();
  let passing = false, moved = false;
  const pass = (event: PointerEvent) => {
    held.delete(event.pointerId);
    moved = passing = true;
    // The controls capture the pointer here, so the rest of the gesture reaches the canvas by itself.
    canvas.dispatchEvent(new PointerEvent('pointerdown', event));
    passing = false;
  };
  const press = (event: PointerEvent) => {
    if (passing) return;
    if (event.isPrimary) { down.clear(); held.clear(); moved = false; }
    down.add(event.pointerId);
    if (event.target !== canvas) held.set(event.pointerId, event);
    if (down.size > 1) [...held.values()].forEach(pass);
  };
  const move = (event: PointerEvent) => {
    const first = held.get(event.pointerId);
    if (first && Math.hypot(event.clientX - first.clientX, event.clientY - first.clientY) > SLIP) pass(first);
  };
  const lift = (event: PointerEvent) => {
    down.delete(event.pointerId); held.delete(event.pointerId);
    // Some browsers still send a click after a drag. It comes right behind the lift; later clicks are real.
    if (!down.size) setTimeout(() => { moved = false; });
  };
  const click = (event: MouseEvent) => { if (moved && event.target !== canvas) { event.stopPropagation(); event.preventDefault(); } };
  const wheel = (event: WheelEvent) => {
    if (event.target === canvas) return;
    event.preventDefault();
    canvas.dispatchEvent(new WheelEvent('wheel', event));
  };
  host.addEventListener('pointerdown', press, true);
  host.addEventListener('pointermove', move, true);
  host.addEventListener('pointerup', lift, true);
  host.addEventListener('pointercancel', lift, true);
  host.addEventListener('click', click, true);
  host.addEventListener('wheel', wheel, { capture: true, passive: false });
  return () => {
    host.removeEventListener('pointerdown', press, true);
    host.removeEventListener('pointermove', move, true);
    host.removeEventListener('pointerup', lift, true);
    host.removeEventListener('pointercancel', lift, true);
    host.removeEventListener('click', click, true);
    host.removeEventListener('wheel', wheel, true);
  };
}
