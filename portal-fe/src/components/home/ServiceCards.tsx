import type { ReactNode } from 'react';
import {
  BadgePercent,
  Briefcase,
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
import type { DisplayService } from '../../api/displayApi';
import { resolveServiceHref } from '../../shell/serviceHref';
import './Home.css';

/** 서비스 코드별 아이콘과 색 번호(놀이 색). 모르는 코드는 기본 아이콘으로 선다 */
const LOOK: Record<string, { icon: ReactNode; tone: number }> = {
  place: { icon: <MapPin />, tone: 0 },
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

/**
 * 전시 서비스 전부를 아이콘 카드로 그린다.
 *
 * 목록과 문구는 서버의 전시 서비스(display/services)가 원본이다 — 카드로 그릴지는 화면이 정한다 (ADR-0066).
 * 아이콘만 화면이 코드로 고른다.
 */
export default function ServiceCards({ services }: { services: DisplayService[] }) {
  if (services.length === 0) return null;

  return (
    <ul className="svc-cards">
      {services.map((service) => {
        const look = LOOK[service.code] ?? FALLBACK;
        const body = (
          <>
            <span className="svc-card-icon" aria-hidden="true">{look.icon}</span>
            <span className="svc-card-label">{service.label}</span>
            {service.tagline && <span className="svc-card-tagline">{service.tagline}</span>}
          </>
        );
        return (
          <li key={service.code} data-tone={look.tone}>
            {service.status === 'OPEN' && service.href ? (
              <a className="svc-card svc-card-open" href={resolveServiceHref(service.code, service.href)}>
                {body}
              </a>
            ) : (
              <div className="svc-card svc-card-preopen" aria-disabled="true">
                {body}
                <span className="svc-card-badge">오픈 예정</span>
              </div>
            )}
          </li>
        );
      })}
    </ul>
  );
}
