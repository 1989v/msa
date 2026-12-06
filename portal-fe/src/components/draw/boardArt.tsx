import type { ReactNode } from 'react';

/**
 * 주사위 보드의 칸에 놓는 분류 그림. 말(열기구)은 BalloonToken 에 있다.
 *
 * 전부 이 화면을 위해 새로 그린 도형이다. 다른 보드게임의 칸·말·캐릭터를 본뜨지 않는다.
 * 색은 draw.css 의 클래스가 토큰으로 준다(`.dart-w` 흰 면, `.dart-s` 그늘, `.dart-l` 흰 선).
 */

const art = (children: ReactNode) => (
  <svg viewBox="0 0 32 32" focusable="false" aria-hidden="true">
    {children}
  </svg>
);

/** 역사 — 기와지붕과 기둥 */
const palace = art(
  <>
    <path className="dart-w" d="M3 14c4-1 8-4 13-9 5 5 9 8 13 9v2H3z" />
    <rect className="dart-w" x="7" y="17" width="3" height="8" />
    <rect className="dart-w" x="14.5" y="17" width="3" height="8" />
    <rect className="dart-w" x="22" y="17" width="3" height="8" />
    <rect className="dart-s" x="4" y="25" width="24" height="3" rx="1" />
  </>,
);

/** 자연 — 산과 해 */
const mountain = art(
  <>
    <circle className="dart-s" cx="24" cy="8" r="4" />
    <path className="dart-w" d="M2 27 12 9l6 10 3-5 9 13z" />
    <path className="dart-s" d="m12 9 3 5-3 2-3-2z" />
  </>,
);

/** 문화 — 기둥이 선 전시관 */
const museum = art(
  <>
    <path className="dart-w" d="M3 13 16 5l13 8v2H3z" />
    <rect className="dart-w" x="6" y="16" width="3" height="8" />
    <rect className="dart-w" x="11.5" y="16" width="3" height="8" />
    <rect className="dart-w" x="17.5" y="16" width="3" height="8" />
    <rect className="dart-w" x="23" y="16" width="3" height="8" />
    <rect className="dart-s" x="3" y="24" width="26" height="4" rx="1" />
  </>,
);

/** 레포츠 — 천막과 깃발 */
const tent = art(
  <>
    <path className="dart-w" d="M16 7 29 27H3z" />
    <path className="dart-s" d="m16 14 6 13H10z" />
    <path className="dart-l" d="M16 7V3" />
    <path className="dart-w" d="M16 3h6l-2 2 2 2h-6z" />
  </>,
);

/** 음식 — 김이 오르는 그릇 */
const bowl = art(
  <>
    <path className="dart-w" d="M3 15h26c0 7-5 12-13 12S3 22 3 15z" />
    <rect className="dart-s" x="10" y="27" width="12" height="2" rx="1" />
    <path className="dart-l" d="M11 11c-2-2 2-3 0-6M17 11c-2-2 2-3 0-6M23 11c-2-2 2-3 0-6" />
  </>,
);

/** 쇼핑·시장 — 손잡이 달린 가방 */
const bag = art(
  <>
    <path className="dart-w" d="M5 11h22l-2 17H7z" />
    <path className="dart-l" d="M11 14V9a5 5 0 0 1 10 0v5" />
    <rect className="dart-s" x="9" y="19" width="14" height="2.5" rx="1" />
  </>,
);

/** 숙박 — 문이 달린 집 */
const house = art(
  <>
    <path className="dart-w" d="M16 4 30 16h-4v12H6V16H2z" />
    <rect className="dart-s" x="13" y="19" width="6" height="9" rx="1" />
  </>,
);

/** 행사 — 술이 달린 등 */
const lantern = art(
  <>
    <path className="dart-l" d="M16 2v4M16 24v6" />
    <rect className="dart-s" x="11" y="5" width="10" height="3" rx="1" />
    <rect className="dart-w" x="8" y="8" width="16" height="14" rx="6" />
    <rect className="dart-s" x="11" y="22" width="10" height="3" rx="1" />
    <path className="dart-s" d="M13 9h1.5v12H13zM17.5 9H19v12h-1.5z" />
  </>,
);

/** 여행 코스 — 갈림길 표지판 */
const signpost = art(
  <>
    <rect className="dart-s" x="14.5" y="3" width="3" height="26" rx="1" />
    <path className="dart-w" d="M6 6h16l4 4-4 4H6z" />
    <path className="dart-w" d="M26 16H12l-4 4 4 4h14z" />
  </>,
);

/** 그 밖 — 지도 위의 핀 */
const pin = art(
  <>
    <path className="dart-w" d="M16 3a9 9 0 0 1 9 9c0 6-9 17-9 17S7 18 7 12a9 9 0 0 1 9-9z" />
    <circle className="dart-s" cx="16" cy="12" r="3.5" />
  </>,
);

/** 출발 칸 — 깃발 */
export const startArt: ReactNode = art(
  <>
    <rect className="dart-s" x="7" y="4" width="3" height="25" rx="1" />
    <path className="dart-w" d="M10 5h16l-4 5.500 4 5.500H10z" />
  </>,
);

/** 한 번 더 칸 — 별 */
export const bonusArt: ReactNode = art(
  <path className="dart-w" d="m16 3 3.800 8.200 8.900 1-6.600 6.100 1.800 8.800L16 22.700 8.100 27.100l1.800-8.800L3.300 12.200l8.900-1z" />,
);

/** 판 둘레의 나무 — 뭉게뭉게 겹친 잎과 갈라진 줄기. 왼쪽 위에서 빛을 받는다 */
export const boardTree: ReactNode = (
  <svg viewBox="0 0 64 68" focusable="false" aria-hidden="true">
    <ellipse className="dtree-shadow" cx="32" cy="65" rx="17" ry="3" />
    <path className="dtree-trunk" d="M28 64c1-8 0-14-3-20l5-1 2 6 3-8 5 2c-4 6-5 13-4 21z" />
    <circle className="dtree-crown" cx="18" cy="34" r="14" />
    <circle className="dtree-crown" cx="46" cy="33" r="15" />
    <circle className="dtree-crown" cx="33" cy="20" r="17" />
    <circle className="dtree-mid" cx="15" cy="29" r="9" />
    <circle className="dtree-mid" cx="42" cy="26" r="10" />
    <circle className="dtree-mid" cx="29" cy="15" r="12" />
    <circle className="dtree-light" cx="25" cy="11" r="6" />
    <circle className="dtree-light" cx="12" cy="26" r="4" />
    <circle className="dtree-light" cx="40" cy="21" r="4.500" />
  </svg>
);

const BY_CATEGORY: Record<string, ReactNode> = {
  history: palace,
  nature: mountain,
  culture: museum,
  leisure: tent,
  food: bowl,
  shopping: bag,
  market: bag,
  stay: house,
  festival: lantern,
  course: signpost,
};

export function placeArt(category: string | null | undefined): ReactNode {
  return BY_CATEGORY[category ?? ''] ?? pin;
}
