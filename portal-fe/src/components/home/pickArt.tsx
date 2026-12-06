import type { ReactNode } from 'react';

/**
 * 뽑기 단추의 그림 — 풍경 위의 주사위 · 캡슐 · 카드 · 선물 상자.
 * 전부 이 화면을 위해 새로 그린 도형이다. 색은 Home.css 의 클래스가 토큰으로 준다.
 */

const art = (children: ReactNode) => (
  <svg viewBox="0 0 96 64" preserveAspectRatio="xMidYMid slice" focusable="false" aria-hidden="true">
    {children}
  </svg>
);

/** 관광지 — 물과 언덕 위에 놓인 주사위 */
export const placePickArt: ReactNode = art(
  <>
    <rect className="pa-sky" width="96" height="64" />
    <ellipse className="pa-cloud" cx="20" cy="12" rx="12" ry="4" />
    <ellipse className="pa-cloud" cx="78" cy="9" rx="10" ry="3.500" />
    <path className="pa-hill-far" d="M0 40c10-12 22-16 34-10 10 5 16 3 26-4 12-8 24-6 36 6v32H0z" />
    <path className="pa-water" d="M0 46c16-6 30-4 46 0s34 4 50-2v20H0z" />
    <path className="pa-hill-near" d="M0 54c14-6 26-6 38-2 16 5 36 6 58-2v14H0z" />
    <circle className="pa-tree" cx="10" cy="40" r="6" />
    <circle className="pa-tree" cx="86" cy="38" r="7" />
    {/* 주사위 — 세 면 */}
    <ellipse className="pa-shadow" cx="50" cy="56" rx="19" ry="4" />
    <path className="pa-die-top" d="M48 14 66 23 48 32 30 23z" />
    <path className="pa-die-left" d="M30 23 48 32v22L30 45z" />
    <path className="pa-die-right" d="M48 32 66 23v22L48 54z" />
    <g className="pa-pip">
      <ellipse cx="48" cy="18.500" rx="2.200" ry="1.300" />
      <ellipse cx="57" cy="23" rx="2.200" ry="1.300" />
      <ellipse cx="48" cy="23" rx="2.200" ry="1.300" />
      <ellipse cx="39" cy="23" rx="2.200" ry="1.300" />
      <ellipse cx="48" cy="27.500" rx="2.200" ry="1.300" />
      <ellipse cx="34.500" cy="30.800" rx="1.600" ry="2.100" />
      <ellipse cx="39" cy="38.500" rx="1.600" ry="2.100" />
      <ellipse cx="43.500" cy="46.200" rx="1.600" ry="2.100" />
      <ellipse cx="53.400" cy="35.900" rx="1.600" ry="2.100" />
      <ellipse cx="60.600" cy="41.100" rx="1.600" ry="2.100" />
    </g>
  </>,
);

/** 게임 — 위는 빨갛고 아래는 비치는 캡슐 */
export const gamePickArt: ReactNode = art(
  <>
    <rect className="pa-bg-pink" width="96" height="64" />
    <ellipse className="pa-shadow" cx="48" cy="57" rx="18" ry="3.500" />
    <circle className="pa-capsule-clear" cx="48" cy="31" r="23" />
    {/* 안에 든 것 */}
    <circle className="pa-toy-a" cx="41" cy="42" r="7" />
    <circle className="pa-toy-b" cx="54" cy="43" r="6" />
    <path className="pa-capsule-top" d="M25 31a23 23 0 0 1 46 0z" />
    <rect className="pa-capsule-band" x="24" y="29" width="48" height="5.500" rx="2.750" />
    <path className="pa-shine" d="M34 20c3-6 9-9 15-9" />
  </>,
);

/** 글 — 겹쳐 놓은 카드 두 장 */
export const blogPickArt: ReactNode = art(
  <>
    <rect className="pa-bg-peach" width="96" height="64" />
    <ellipse className="pa-shadow" cx="50" cy="57" rx="22" ry="3.500" />
    <rect className="pa-card-back" x="24" y="11" width="30" height="42" rx="5" transform="rotate(-10 39 32)" />
    <rect className="pa-card-front" x="42" y="11" width="30" height="42" rx="5" transform="rotate(8 57 32)" />
    <g transform="rotate(8 57 32)">
      <rect className="pa-card-edge" x="45" y="14" width="24" height="36" rx="3" />
      <circle className="pa-card-dot" cx="57" cy="32" r="5" />
    </g>
  </>,
);

/** 상품 — 리본을 맨 상자 */
export const shopPickArt: ReactNode = art(
  <>
    <rect className="pa-bg-lilac" width="96" height="64" />
    <ellipse className="pa-shadow" cx="48" cy="57" rx="21" ry="3.500" />
    <rect className="pa-box" x="26" y="32" width="44" height="25" rx="3" />
    <rect className="pa-box-lid" x="23" y="24" width="50" height="11" rx="3" />
    <rect className="pa-ribbon" x="43.500" y="24" width="9" height="33" />
    <path className="pa-ribbon" d="M48 24c-11 2-19-3-18-9 1-6 10-6 18 9zM48 24c11 2 19-3 18-9-1-6-10-6-18 9z" />
    <circle className="pa-ribbon-knot" cx="48" cy="23" r="4" />
  </>,
);
