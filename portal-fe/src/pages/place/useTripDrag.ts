import { useCallback, useEffect, useRef, useState, type PointerEvent as ReactPointerEvent, type RefObject } from 'react';
interface Drag { key: string; pointer: number; startY: number; y: number; active: boolean; target: number; handle: HTMLElement; startScroll: number; height: number }
function nearestRow(rows: HTMLElement[], y: number) {
  let picked = 0, distance = Infinity;
  rows.forEach((row, index) => { const rect = row.getBoundingClientRect(); const delta = Math.abs(y - (rect.top + rect.height / 2)); if (delta < distance) { picked = index; distance = delta; } });
  return picked;
}
/** Handle-only pointer interaction; committed order never changes during preview. */
export function useTripDrag(body: RefObject<HTMLDivElement | null>, commit: (key: string, target: number) => void) {
  const current = useRef<Drag | null>(null);
  const callback = useRef(commit);
  useEffect(() => { callback.current = commit; });
  const [preview, setPreview] = useState<{ key: string; target: number; offset: number; height: number } | null>(null);
  const cancel = useCallback(() => {
    const drag = current.current;
    current.current = null;
    setPreview(null);
    if (drag?.handle.hasPointerCapture?.(drag.pointer)) drag.handle.releasePointerCapture(drag.pointer);
  }, []);
  useEffect(() => {
    let frame = 0;
    function update() {
      const drag = current.current, container = body.current;
      if (!drag?.active || !container) return;
      const rect = container.getBoundingClientRect();
      const rows = [...container.querySelectorAll<HTMLElement>('[data-trip-row]')];
      const edge = 48;
      if (drag.y < rect.top + edge) container.scrollTop = Math.max(0, container.scrollTop - Math.min(14, (rect.top + edge - drag.y) / 3));
      else if (drag.y > rect.bottom - edge) container.scrollTop += Math.min(14, (drag.y - rect.bottom + edge) / 3);
      drag.target = nearestRow(rows, drag.y);
      const offset = drag.y - drag.startY + container.scrollTop - drag.startScroll;
      setPreview(old => old?.key === drag.key && old.target === drag.target && old.offset === offset ? old : { key: drag.key, target: drag.target, offset, height: drag.height });
      frame = requestAnimationFrame(update);
    }
    function move(event: PointerEvent) {
      const drag = current.current;
      if (!drag || event.pointerId !== drag.pointer) return;
      drag.y = event.clientY;
      if (!drag.active && Math.abs(drag.y - drag.startY) >= 7) { drag.active = true; update(); }
      if (drag.active) event.preventDefault();
    }
    function finish(event: PointerEvent) {
      const drag = current.current, rect = body.current?.getBoundingClientRect();
      if (!drag || event.pointerId !== drag.pointer) return;
      const inside = rect && event.clientX >= rect.left && event.clientX <= rect.right && event.clientY >= rect.top && event.clientY <= rect.bottom;
      if (drag.active && inside && body.current) {
        const rows = [...body.current.querySelectorAll<HTMLElement>('[data-trip-row]')];
        callback.current(drag.key, nearestRow(rows, event.clientY));
      }
      cancel(); cancelAnimationFrame(frame);
    }
    const stop = () => { cancel(); cancelAnimationFrame(frame); };
    const key = (event: KeyboardEvent) => { if (event.key === 'Escape' && current.current) { event.preventDefault(); event.stopPropagation(); stop(); } };
    window.addEventListener('pointermove', move, { passive: false });
    window.addEventListener('pointerup', finish);
    window.addEventListener('pointercancel', stop);
    window.addEventListener('keydown', key, true);
    return () => { stop(); window.removeEventListener('pointermove', move); window.removeEventListener('pointerup', finish); window.removeEventListener('pointercancel', stop); window.removeEventListener('keydown', key, true); };
  }, [body, cancel]);
  function start(event: ReactPointerEvent<HTMLElement>, key: string, index: number) {
    if (event.button !== 0 || current.current) return;
    const handle = event.currentTarget;
    current.current = { key, pointer: event.pointerId, startY: event.clientY, y: event.clientY, active: false, target: index, handle, startScroll: body.current?.scrollTop ?? 0, height: handle.closest('[data-trip-row]')?.getBoundingClientRect().height ?? 0 };
    handle.setPointerCapture?.(event.pointerId);
  }
  return { preview, start, cancel, lostCapture: () => { if (current.current) cancel(); } };
}
