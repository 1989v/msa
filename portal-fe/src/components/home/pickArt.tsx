import type { ReactNode } from 'react';
import placeArt from '../../assets/art/home/pick-place.webp';
import gameArt from '../../assets/art/home/pick-game.webp';
import blogArt from '../../assets/art/home/pick-blog.webp';

/**
 * 뽑기 단추의 그림 — 주사위가 놓인 여행 보드 · 캡슐 기계 · 겹친 카드.
 * 시안의 그림을 그대로 쓴다. 단추의 이름이 바로 아래 글자로 있으므로 그림은 읽기 도구에 숨긴다.
 */

const art = (src: string, width: number, height: number): ReactNode => (
  <img src={src} alt="" width={width} height={height} loading="lazy" decoding="async" />
);

/** 관광지 — 풀밭 위의 여행 보드와 주사위 */
export const placePickArt: ReactNode = art(placeArt, 636, 354);

/** 게임 — 캡슐 기계 */
export const gamePickArt: ReactNode = art(gameArt, 306, 324);

/** 글 — 겹쳐 놓은 카드 */
export const blogPickArt: ReactNode = art(blogArt, 390, 324);
