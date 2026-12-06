import type { ReactNode } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Code2, Gamepad2, LayoutGrid, User } from 'lucide-react';
import { listGames } from '../../api/gameApi';
import { gameUrl } from '../../seo/copy.mjs';
import './Home.css';

/**
 * 운영 현황 — 살아 있는 숫자. 전부 이미 있는 공개 API 의 응답값이라 새 백엔드가 없다.
 * 숫자마다 그 숫자가 가리키는 곳으로 간다(서비스 목록 · 게임 · 오픈소스 · 경력).
 * 로드된 실제 값은 애니메이션이나 관측 콜백을 기다리지 않고 바로 표시한다.
 */

/** Public statistics must show their loaded value even when rAF/observers stall. */
function Figure({ icon, value, unit, label, href }: { icon: ReactNode; value: number | null; unit: string; label: string; href: string }) {
  return (
    <a className="pulse-fig" href={href}>
      <span className="pulse-icon" aria-hidden="true">{icon}</span>
      <span className="pulse-k">{label}</span>
      <span className="pulse-v">
        {value === null ? '—' : value.toLocaleString('ko-KR')}
        <small>{unit}</small>
      </span>
    </a>
  );
}

export default function PulseStrip({
  openServices,
  openSourceCount,
  yearsInField,
}: {
  openServices: number | null;
  openSourceCount: number | null;
  yearsInField: number | null;
}) {
  const games = useQuery({
    queryKey: ['home', 'games-count'],
    queryFn: () => listGames({ size: 1 }),
    staleTime: 10 * 60_000,
  });
  const gameCount = games.data?.totalElements ?? null;

  return (
    <section className="pulse" aria-label="서비스 현황">
      <div className="home-inner">
        <div className="pulse-figs">
          <Figure icon={<LayoutGrid />} value={openServices} unit="개" label="운영 서비스" href="#services" />
          <Figure icon={<Gamepad2 />} value={gameCount} unit="종" label="웹게임" href={gameUrl('ko')} />
          <Figure icon={<Code2 />} value={openSourceCount} unit="개" label="오픈소스" href="#opensource" />
          <Figure icon={<User />} value={yearsInField} unit="년차" label="백엔드 경력" href="#career" />
        </div>
      </div>
    </section>
  );
}
