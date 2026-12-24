import type { DisplayService } from '../../api/displayApi';
import { resolveServiceHref } from '../../shell/serviceHref';
import { serviceLook } from './serviceLook';
import './Home.css';

const GYEONGJU_PATH = '/dioramas/gyeongju/gyeongju.html';

function isSpaceEntry(service: DisplayService): boolean {
  const path = service.href?.split(/[?#]/, 1)[0].replace(/^https?:\/\/[^/]+/, '');
  return ['spaces', 'diorama', 'gyeongju', 'gyeongju-3d'].includes(service.code) || path === '/spaces' || path === GYEONGJU_PATH;
}

/**
 * 전시 서비스를 아이콘 카드로 그린다. 쓸 수 있는 서비스가 격자에 서고, 오픈 예정은 그 아래 한 줄로 따로 적는다.
 *
 * 목록과 문구는 서버의 전시 서비스(display/services)가 원본이다 — 카드로 그릴지는 화면이 정한다 (ADR-0066).
 * 아이콘과 한국 관광 검색 옆의 가상여행 바로가기는 화면에서 정한다.
 */
export default function ServiceCards({
  services,
  gameCount = null,
}: {
  services: DisplayService[];
  /** 지금 게임 수 — 게임 카드의 소개 뒤에 「85종」 처럼 붙인다. 모르면 붙이지 않는다 */
  gameCount?: number | null;
}) {
  if (services.length === 0) return null;
  const hasPlace = services.some((s) => s.code === 'place' && s.status === 'OPEN' && s.href);
  // 이미 전시 목록에 이전 지도나 가상여행 항목이 있어도 관광 검색 옆에는 한 번만 놓는다.
  const displayed = hasPlace ? services.filter((s) => !isSpaceEntry(s)) : services;
  const open = displayed.filter((s) => s.status === 'OPEN' && s.href);
  if (hasPlace) {
    open.splice(open.findIndex((s) => s.code === 'place') + 1, 0, {
      code: 'spaces',
      label: '가상여행',
      tagline: '경주·제주 입체 지도와 계절 풍경 둘러보기',
      href: '/spaces',
      status: 'OPEN',
      orderNo: 0,
    });
  }
  const upcoming = displayed.filter((s) => !(s.status === 'OPEN' && s.href));

  return (
    <>
      <ul className="svc-cards">
        {open.map((service) => {
          const look = serviceLook(service.code);
          const tagline =
            service.code === 'game' && service.tagline && gameCount !== null
              ? `${service.tagline} ${gameCount.toLocaleString('ko-KR')}종`
              : service.tagline;
          return (
            <li key={service.code} data-tone={look.tone}>
              <a className="svc-card svc-card-open" href={resolveServiceHref(service.code, service.href!)}>
                <span className="svc-card-icon" aria-hidden="true">{look.icon}</span>
                <span className="svc-card-label">{service.label}</span>
                {tagline && <span className="svc-card-tagline">{tagline}</span>}
              </a>
            </li>
          );
        })}
      </ul>
      {upcoming.length > 0 && (
        <p className="svc-upcoming">
          <span className="svc-card-badge">오픈 예정</span>
          {upcoming.map((s) => s.label).join(' · ')}
        </p>
      )}
    </>
  );
}
