import type { ReactNode } from 'react';

/**
 * 뽑기 단추의 그림 — 풍경 위의 주사위 · 캡슐 · 카드.
 * 전부 이 화면을 위해 새로 그린 그림이다. 색은 Home.css 의 클래스가 그림 색(--art-*)으로 준다.
 */

const art = (children: ReactNode) => (
  <svg viewBox="0 0 96 64" preserveAspectRatio="xMidYMid slice" focusable="false" aria-hidden="true">
    {children}
  </svg>
);

/** 관광지 — 산과 물이 있는 풍경 앞에 놓인 주사위 */
export const placePickArt: ReactNode = art(
  <>
    <defs>
      <linearGradient id="pa-g-sky" x1="0" y1="0" x2="0" y2="1">
        <stop className="pa-sky-a" offset="0" />
        <stop className="pa-sky-b" offset="1" />
      </linearGradient>
      <linearGradient id="pa-g-water" x1="0" y1="0" x2="0" y2="1">
        <stop className="pa-water-a" offset="0" />
        <stop className="pa-water-b" offset="1" />
      </linearGradient>
      <linearGradient id="pa-g-hill" x1="0" y1="0" x2="0" y2="1">
        <stop className="pa-hill-a" offset="0" />
        <stop className="pa-hill-b" offset="1" />
      </linearGradient>
    </defs>
    <rect fill="url(#pa-g-sky)" width="96" height="64" />
    <ellipse className="pa-cloud" cx="18" cy="10" rx="11" ry="3.500" />
    <ellipse className="pa-cloud" cx="80" cy="8" rx="9" ry="3" />
    <path className="pa-peak" d="M-2 36 16 18c2-2 5-2 7 0l10 10 6-5c2-2 5-2 7 0l14 13z" />
    <path className="pa-peak" opacity="0.7" d="M52 36 70 20c2-2 5-2 7 0l21 18z" />
    <path fill="url(#pa-g-hill)" d="M-2 42c8-10 18-13 28-9 8 3 12 6 20 8l-48 3z" />
    <path fill="url(#pa-g-hill)" d="M98 44c-8-12-20-15-30-10-8 4-12 7-20 8z" />
    <circle className="pa-leaf" cx="8" cy="33" r="4.500" />
    <circle className="pa-leaf" cx="14" cy="31" r="3.500" />
    <circle className="pa-leaf" cx="88" cy="32" r="5" />
    <path fill="url(#pa-g-water)" d="M-2 40c18-3 34-3 50 0s34 3 50 0v26H-2z" />
    <path className="pa-ripple" d="M10 52c5-1.500 10-1.500 15 0M70 55c5-1.500 11-1.500 16 0M18 60c4-1 8-1 12 0" />
    {/* 주사위 — 윗면은 희고 옆면은 그늘진다 */}
    <ellipse className="pa-shadow" cx="49" cy="57" rx="20" ry="4" />
    <g className="pa-die">
      <path className="pa-die-top" d="M48 13 67 22.500 48 32 29 22.500z" />
      <path className="pa-die-left" d="M29 22.500 48 32v23L29 45.500z" />
      <path className="pa-die-right" d="M48 32 67 22.500v23L48 55z" />
    </g>
    <g className="pa-pip">
      <ellipse cx="48" cy="17.600" rx="2.300" ry="1.300" />
      <ellipse cx="57.500" cy="22.500" rx="2.300" ry="1.300" />
      <ellipse cx="48" cy="22.500" rx="2.300" ry="1.300" />
      <ellipse cx="38.500" cy="22.500" rx="2.300" ry="1.300" />
      <ellipse cx="48" cy="27.400" rx="2.300" ry="1.300" />
      <ellipse cx="33.800" cy="31" rx="1.600" ry="2.200" />
      <ellipse cx="38.500" cy="39" rx="1.600" ry="2.200" />
      <ellipse cx="43.200" cy="47" rx="1.600" ry="2.200" />
      <ellipse cx="53" cy="36.500" rx="1.600" ry="2.200" />
      <ellipse cx="62" cy="40.500" rx="1.600" ry="2.200" />
    </g>
  </>,
);

/** 게임 — 가운데 띠로 안이 비치는 캡슐 */
export const gamePickArt: ReactNode = art(
  <>
    <defs>
      <radialGradient id="pa-g-ball" cx="0.34" cy="0.26" r="0.9">
        <stop className="pa-ball-a" offset="0" />
        <stop className="pa-ball-b" offset="0.55" />
        <stop className="pa-ball-c" offset="1" />
      </radialGradient>
      <clipPath id="pa-c-ball">
        <circle cx="48" cy="31" r="23" />
      </clipPath>
    </defs>
    <rect className="pa-bg" data-tint="pink" width="96" height="64" />
    <ellipse className="pa-shadow" cx="48" cy="58" rx="18" ry="3.500" />
    <circle fill="url(#pa-g-ball)" cx="48" cy="31" r="23" />
    {/* 가운데 띠 — 안이 비친다 */}
    <g clipPath="url(#pa-c-ball)">
      <path className="pa-window" d="M22 25c16-4 36-4 52 0v13c-16 4-36 4-52 0z" />
      <circle className="pa-toy-a" cx="40" cy="33" r="5.500" />
      <circle className="pa-toy-b" cx="52" cy="34" r="4.500" />
      <path className="pa-toy-c" d="m60 28 1.600 3.300 3.600.500-2.600 2.500.600 3.600-3.200-1.700-3.200 1.700.600-3.600-2.600-2.500 3.600-.500z" />
      <path className="pa-seam" d="M22 25c16-4 36-4 52 0M22 38c16 4 36 4 52 0" />
    </g>
    <path className="pa-shine" d="M33 19c3-6 9-9 15-9.500" />
    <circle className="pa-glint" cx="31.500" cy="24" r="1.600" />
  </>,
);

/** 글 — 겹쳐 놓은 카드 두 장 */
export const blogPickArt: ReactNode = art(
  <>
    <defs>
      <linearGradient id="pa-g-card" x1="0" y1="0" x2="1" y2="1">
        <stop className="pa-card-a" offset="0" />
        <stop className="pa-card-b" offset="1" />
      </linearGradient>
      <linearGradient id="pa-g-card-back" x1="0" y1="0" x2="1" y2="1">
        <stop className="pa-card-c" offset="0" />
        <stop className="pa-card-d" offset="1" />
      </linearGradient>
    </defs>
    <rect className="pa-bg" data-tint="gold" width="96" height="64" />
    <ellipse className="pa-shadow" cx="50" cy="58" rx="23" ry="3.500" />
    <g transform="rotate(-11 38 33)">
      <rect fill="url(#pa-g-card-back)" x="22" y="11" width="31" height="43" rx="5" />
      <rect className="pa-card-edge" x="25" y="14" width="25" height="37" rx="3" />
    </g>
    <g transform="rotate(8 58 33)">
      <rect fill="url(#pa-g-card)" x="42" y="10" width="31" height="43" rx="5" />
      <rect className="pa-card-edge" x="45" y="13" width="25" height="37" rx="3" />
      <circle className="pa-card-dot" cx="57.500" cy="31.500" r="5.500" />
      <circle className="pa-card-dot-light" cx="56" cy="30" r="2" />
      <circle className="pa-card-pin" cx="48.500" cy="16.500" r="1.200" />
      <circle className="pa-card-pin" cx="66.500" cy="46.500" r="1.200" />
    </g>
  </>,
);
