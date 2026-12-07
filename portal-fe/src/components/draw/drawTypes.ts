import { useCallback, useEffect, useRef, type ReactNode, type Ref } from 'react';
import type { Random } from './drawLogic';

export type DrawLang = 'ko' | 'en';

/** 결과 화면에 그리는 한 건 */
export interface DrawCard {
  title: string;
  meta: string;
  /** 대표 그림 — 없으면 그림 칸 대신 장치 아이콘이 선다 */
  image: string | null;
  badge: string | null;
  summary?: string | null;
}

export interface DrawDeviceHandle {
  /** 한 번 뽑는다 — 뽑는 중이면 아무 일도 하지 않는다 */
  draw: () => void;
}

export interface DrawDeviceProps<T> {
  items: T[];
  lang: DrawLang;
  random?: Random;
  name: (item: T) => string;
  /** 묶음 이름(지역·장르) — 같은 묶음은 같은 색을 받는다 */
  group: (item: T) => string;
  icon?: (item: T) => ReactNode;
  /** 뽑는 버튼의 문구 — 없으면 장치의 기본 문구를 쓴다 */
  cta?: string;
  /** 뽑기가 시작됐다 — 앞선 결과는 이때부터 결과가 아니다 */
  onStart: () => void;
  onResult: (item: T, note: string | null) => void;
  ref?: Ref<DrawDeviceHandle>;
}

export const DRAW_TEXT = {
  ko: {
    loading: '불러오는 중',
    error: '목록을 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.',
    empty: '지금은 뽑을 항목이 없습니다.',
    close: '닫기',
    board: {
      label: '여행 보드',
      start: '출발',
      cta: '주사위 굴리기',
      busy: '굴리는 중…',
      hint: '주사위를 굴려 보세요',
      moving: (n: number) => `${n}칸 이동`,
      onStart: '출발 칸입니다. 한 번 더 굴려 주세요',
      bonus: '한 번 더',
      onBonus: '한 번 더 굴려 주세요',
      arrived: (name: string) => `${name} 도착`,
      dice: (n: number) => `주사위 ${n}`,
      dieIdle: '주사위',
      hidden: '아직 가려진 칸',
    },
    capsule: { label: '캡슐 기계', cta: '캡슐 뽑기', busy: '뽑는 중…' },
    giftbox: { label: '선물 상자', cta: '상자 열기', busy: '여는 중…' },
    /** 넓은 화면에서 결과가 설 자리에 미리 적어 두는 한 줄 */
    waiting: {
      board: '주사위를 굴리면 도착한 곳이 여기에 나옵니다',
      capsule: '캡슐을 뽑으면 게임이 여기에 나옵니다',
      giftbox: '상자를 열면 상품이 여기에 나옵니다',
    },
  },
  en: {
    loading: 'Loading',
    error: "Couldn't load the list. Please try again shortly.",
    empty: 'Nothing to pick right now.',
    close: 'Close',
    board: {
      label: 'Travel board',
      start: 'START',
      cta: 'Roll the dice',
      busy: 'Rolling…',
      hint: 'Roll the dice to begin',
      moving: (n: number) => `Move ${n}`,
      onStart: 'Start square. Roll again',
      bonus: 'Roll again',
      onBonus: 'Roll again',
      arrived: (name: string) => `Arrived: ${name}`,
      dice: (n: number) => `Dice ${n}`,
      dieIdle: 'Dice',
      hidden: 'Hidden square',
    },
    capsule: { label: 'Capsule machine', cta: 'Get a capsule', busy: 'Drawing…' },
    giftbox: { label: 'Gift box', cta: 'Open the box', busy: 'Opening…' },
    waiting: {
      board: 'Roll the dice and the place you land on shows up here',
      capsule: 'Get a capsule and the game shows up here',
      giftbox: 'Open the box and the product shows up here',
    },
  },
} as const;

/** 움직임을 줄이라는 설정이면 0 — 연출 시간에 곱한다. 결과는 그대로다 */
export function motionScale(): number {
  if (typeof window === 'undefined' || !window.matchMedia) return 1;
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 1;
}

/** 장치가 건 타이머 — 시트가 닫히면 남은 것을 전부 지운다 */
export function useTimers(): (ms: number, fn: () => void) => void {
  const ids = useRef<number[]>([]);
  useEffect(
    () => () => {
      ids.current.forEach((id) => window.clearTimeout(id));
      ids.current = [];
    },
    [],
  );
  return useCallback((ms: number, fn: () => void) => {
    ids.current.push(window.setTimeout(fn, ms));
  }, []);
}
