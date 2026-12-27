import { useSyncExternalStore } from 'react';

/** 사람이 화면을 만지면 오는 신호. scroll 은 스크립트도 만들 수 있어 넣지 않는다. */
const SIGNALS = ['pointerdown', 'pointermove', 'touchstart', 'wheel', 'keydown'] as const;
const LISTEN = { capture: true, passive: true } as const;

let acted = false;
const waiting = new Set<() => void>();

function hear(event: Event) {
  // 스크립트가 만든 이벤트는 isTrusted 가 false 다
  if (!event.isTrusted) return;
  acted = true;
  stop();
  waiting.forEach((run) => run());
}
const stop = () => SIGNALS.forEach((name) => window.removeEventListener(name, hear, LISTEN));

if (typeof window !== 'undefined') SIGNALS.forEach((name) => window.addEventListener(name, hear, LISTEN));

/** userActivation 은 이 파일이 로드되기 전에 다른 화면에서 누른 것까지 기억한다. */
const personActed = () => acted || navigator.userActivation?.hasBeenActive === true;
const subscribe = (run: () => void) => { waiting.add(run); return () => { waiting.delete(run); }; };

/** 이 탭에서 사람이 화면을 만진 적이 있는가 — 화면만 열고 가는 자동 방문을 가른다. */
export const usePersonActed = (): boolean => useSyncExternalStore(subscribe, personActed, () => false);
