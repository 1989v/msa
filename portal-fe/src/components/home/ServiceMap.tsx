import type { CSSProperties } from 'react';
import type { DisplayService } from '../../api/displayApi';
import { resolveServiceHref } from '../../shell/serviceHref';
import { serviceLook } from './serviceLook';
import './Home.css';

/** 줄 안에서 i 번째 칸의 가운데 높이(%) — 칸은 높이를 똑같이 나눠 갖는다 */
const rowCenter = (i: number, n: number) => ((i + 0.5) / n) * 100;

/**
 * 서비스 연결도 — 가운데 허브에서 양쪽의 서비스로 선이 뻗는다.
 * 전시 서비스(display/services)를 순서대로 좌우에 나눠 놓는다. 쓸 수 있는 서비스는 눌러서 들어가고, 오픈 예정은 이름만 선다.
 */
export default function ServiceMap({ services }: { services: DisplayService[] }) {
  if (services.length === 0) return null;
  const half = Math.ceil(services.length / 2);
  const left = services.slice(0, half);
  const right = services.slice(half);

  const node = (service: DisplayService) => {
    const look = serviceLook(service.code);
    const open = service.status === 'OPEN' && service.href;
    const body = (
      <>
        <span className="svc-map-icon" aria-hidden="true">{look.icon}</span>
        <span className="svc-map-label">{service.label}</span>
      </>
    );
    return (
      <li key={service.code} data-tone={look.tone}>
        {open ? (
          <a className="svc-map-node" href={resolveServiceHref(service.code, service.href!)}>{body}</a>
        ) : (
          <span className="svc-map-node svc-map-node--upcoming">{body}</span>
        )}
      </li>
    );
  };

  return (
    <div className="svc-map" style={{ '--svc-map-rows': Math.max(left.length, right.length) } as CSSProperties}>
      {/* 허브에서 각 서비스로 뻗는 선 — 장식 */}
      <svg className="svc-map-lines" viewBox="0 0 100 100" preserveAspectRatio="none" focusable="false" aria-hidden="true">
        {left.map((s, i) => {
          const y = rowCenter(i, left.length);
          return <path key={s.code} d={`M50 50C40 50 44 ${y} 34 ${y}`} />;
        })}
        {right.map((s, i) => {
          const y = rowCenter(i, right.length);
          return <path key={s.code} d={`M50 50C60 50 56 ${y} 66 ${y}`} />;
        })}
      </svg>
      <ul className="svc-map-col">{left.map(node)}</ul>
      <p className="svc-map-hub">
        <strong>1989v</strong>
        <span>서비스 허브</span>
      </p>
      <ul className="svc-map-col">{right.map(node)}</ul>
    </div>
  );
}
