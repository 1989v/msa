import type { ReactNode } from 'react';
import {
  BadgePercent,
  Briefcase,
  Box,
  Gamepad2,
  Layers,
  MapPin,
  Megaphone,
  Network,
  Package,
  PenLine,
  ShoppingBag,
  Trophy,
} from 'lucide-react';

/** 서비스 코드별 아이콘과 색 번호(Home.css 의 data-tone). 서비스 카드와 연결도가 같이 쓴다 */
const LOOK: Record<string, { icon: ReactNode; tone: number }> = {
  place: { icon: <MapPin />, tone: 0 },
  spaces: { icon: <Box />, tone: 0 },
  gyeongju: { icon: <Box />, tone: 0 },
  game: { icon: <Gamepad2 />, tone: 4 },
  blog: { icon: <PenLine />, tone: 5 },
  tech: { icon: <Network />, tone: 3 },
  commerce: { icon: <ShoppingBag />, tone: 1 },
  deal: { icon: <BadgePercent />, tone: 2 },
  ads: { icon: <Megaphone />, tone: 4 },
  portfolio: { icon: <Briefcase />, tone: 0 },
  rank: { icon: <Trophy />, tone: 2 },
  fulfillment: { icon: <Package />, tone: 5 },
};

const FALLBACK = { icon: <Layers />, tone: 5 };

/** 모르는 코드는 기본 아이콘으로 선다 */
export function serviceLook(code: string): { icon: ReactNode; tone: number } {
  return LOOK[code] ?? FALLBACK;
}
