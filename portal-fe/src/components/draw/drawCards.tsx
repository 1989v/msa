import type { ReactNode } from 'react';
import { BedDouble, Bike, Landmark, MapPin, Palette, Route, Store, Ticket, Trees, Utensils } from 'lucide-react';
import type { Attraction } from '../../api/placeApi';
import { displayTitle, genreLabel, type GameSummary } from '../../api/gameApi';
import { secureImageUrl, sourceText } from '../../seo/copy.mjs';
import type { DrawCard, DrawLang } from './drawTypes';

/**
 * 뽑힌 항목을 결과 화면에 어떻게 보일지 — 서비스 화면과 메인이 같은 것을 쓴다.
 */

const PLACE_ICON: Record<string, ReactNode> = {
  nature: <Trees />,
  history: <Landmark />,
  culture: <Palette />,
  leisure: <Bike />,
  shopping: <Store />,
  market: <Store />,
  food: <Utensils />,
  stay: <BedDouble />,
  festival: <Ticket />,
  course: <Route />,
};

export function attractionIcon(a: Attraction): ReactNode {
  return PLACE_ICON[a.category ?? ''] ?? <MapPin />;
}

/** 보드 칸의 띠 색을 가르는 묶음 — 시군구 */
export function attractionGroup(a: Attraction): string {
  return a.sigunguName ?? a.address?.split(' ')[1] ?? '';
}

export function attractionCard(a: Attraction, categoryLabel: string | null): DrawCard {
  const region = [a.sidoName, a.sigunguName].filter(Boolean).join(' ') || (a.address?.split(' ').slice(0, 2).join(' ') ?? '');
  return {
    title: a.title,
    meta: region,
    image: secureImageUrl(a.imageUrl ?? a.thumbnailUrl ?? null),
    badge: categoryLabel,
    // 원천 개요는 평문이 아니다 — 상세 화면과 같은 정리를 거친다
    summary: sourceText(a.overview).replace(/\s+/g, ' ').trim() || null,
  };
}

export function gameCard(g: GameSummary, lang: DrawLang): DrawCard {
  const genre = genreLabel(g.genre, lang);
  const plays = `${g.playCount.toLocaleString()}${lang === 'en' ? ' plays' : '회 플레이'}`;
  return {
    title: displayTitle(g, lang),
    meta: [lang === 'en' ? g.title : g.titleEn, plays].filter(Boolean).join(' · '),
    image: g.thumbnailUrl || null,
    badge: genre,
  };
}
