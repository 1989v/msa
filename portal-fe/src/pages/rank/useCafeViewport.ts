import { useEffect, type RefObject } from 'react';

/** User-requested cafe-only zoom policy. Browser accessibility overrides may still allow zoom. */
export function useCafeViewport(root: RefObject<HTMLElement | null>, route: string): void {
  useEffect(() => {
    const element = root.current; if (!element) return;
    const existing = document.querySelector<HTMLMetaElement>('meta[name="viewport"]');
    const meta = existing ?? document.createElement('meta');
    const original = meta.getAttribute('content');
    if (!existing) { meta.name='viewport'; document.head.append(meta); }
    const content='width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover';
    meta.content=content;
    const gesture = (event: Event) => event.preventDefault();
    const pinch = (event: TouchEvent) => { if (event.touches.length>1) event.preventDefault(); };
    let lastTap=0; let lastTarget: EventTarget | null=null;
    const doubleTap = (event: TouchEvent) => { const now=Date.now(); const interactive=event.target instanceof Element?event.target.closest('button,a,input,select,textarea,label,summary'):null; if (!interactive && event.target===lastTarget && event.changedTouches.length===1 && now-lastTap<300) event.preventDefault(); lastTap=now; lastTarget=event.target; };
    element.addEventListener('gesturestart',gesture,{passive:false});
    element.addEventListener('gesturechange',gesture,{passive:false});
    element.addEventListener('touchstart',pinch,{passive:false});
    element.addEventListener('touchend',doubleTap,{passive:false});
    return () => {
      element.removeEventListener('gesturestart',gesture);element.removeEventListener('gesturechange',gesture);
      element.removeEventListener('touchstart',pinch);element.removeEventListener('touchend',doubleTap);
      if (meta.content===content) { if (!existing) meta.remove(); else if (original===null) meta.removeAttribute('content'); else meta.content=original; }
    };
  },[root,route]);
}
