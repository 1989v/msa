import { render, screen } from '@testing-library/react';
import { expect, it } from 'vitest';
import type { DisplayService } from '../../../api/displayApi';
import ServiceMap from '../ServiceMap';

const service = (code: string, label: string, status: DisplayService['status'], href: string | null): DisplayService =>
  ({ code, label, status, href, tagline: null }) as DisplayService;

it('서비스를 허브 양쪽에 나눠 놓고, 쓸 수 있는 것만 링크로 건다', () => {
  const services = [
    service('place', '한국 관광 검색', 'OPEN', 'https://place.1989v.com'),
    service('game', '웹게임', 'OPEN', 'https://game.1989v.com'),
    service('blog', '블로그', 'OPEN', 'https://blog.1989v.com'),
    // 주소가 있어도 오픈 전이면 걸지 않는다
    service('fulfillment', '풀필먼트', 'PREOPEN', '/fulfillment'),
  ];
  const { container } = render(<ServiceMap services={services} />);

  // 가운데 허브 하나, 양쪽으로 둘씩
  expect(screen.getByText('서비스 허브')).toBeTruthy();
  const columns = [...container.querySelectorAll('.svc-map-col')].map((col) => col.querySelectorAll('li').length);
  expect(columns).toEqual([2, 2]);
  // 선은 서비스 수만큼 — 그림이 목록과 어긋나지 않는다
  expect(container.querySelectorAll('.svc-map-lines path')).toHaveLength(services.length);

  expect(screen.getByRole('link', { name: '웹게임' })).toHaveAttribute('href', 'https://game.1989v.com');
  // 오픈 예정은 이름만 선다 — 링크 안에 있지 않다
  expect(screen.getByText('풀필먼트').closest('a')).toBeNull();
});

it('서비스가 없으면 그리지 않는다', () => {
  const { container } = render(<ServiceMap services={[]} />);
  expect(container.firstChild).toBeNull();
});
