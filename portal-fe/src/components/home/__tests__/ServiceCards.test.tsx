import { render, screen } from '@testing-library/react';
import { expect, it } from 'vitest';
import ServiceCards from '../ServiceCards';
import type { DisplayService } from '../../../api/displayApi';

const services: DisplayService[] = [
  { code: 'place', label: '한국 관광 검색', tagline: '관광지 · 지도 · 근처 검색', href: '/place', status: 'OPEN', orderNo: 10 },
  { code: 'unknown-code', label: '새 서비스', tagline: null, href: '/new', status: 'OPEN', orderNo: 20 },
  { code: 'fulfillment', label: '풀필먼트', tagline: '재고 · 창고 · 출고', href: null, status: 'PREOPEN', orderNo: 60 },
];

it('열린 서비스는 링크로, 오픈 예정은 누를 수 없는 카드로 그린다', () => {
  render(<ServiceCards services={services} />);
  expect(screen.getByRole('link', { name: /한국 관광 검색/ })).toHaveAttribute('href', '/place');
  // 아이콘을 모르는 코드도 카드는 선다
  expect(screen.getByRole('link', { name: /새 서비스/ })).toHaveAttribute('href', '/new');
  expect(screen.queryByRole('link', { name: /풀필먼트/ })).toBeNull();
  expect(screen.getByText('오픈 예정')).toBeTruthy();
});

it('게임 카드의 소개에는 지금 게임 수가 붙는다 — 수를 모르면 붙이지 않는다', () => {
  const game: DisplayService[] = [
    { code: 'game', label: '웹게임', tagline: '설치 없이 즐기는 웹게임', href: '/games', status: 'OPEN', orderNo: 20 },
    { code: 'blog', label: '블로그', tagline: '개발과 일상의 기록', href: '/blog', status: 'OPEN', orderNo: 30 },
  ];
  const view = render(<ServiceCards services={game} gameCount={85} />);
  expect(screen.getByRole('link', { name: /웹게임/ }).textContent).toContain('설치 없이 즐기는 웹게임 85종');
  // 다른 카드에는 붙지 않는다
  expect(screen.getByRole('link', { name: /블로그/ }).textContent).not.toContain('종');
  view.rerender(<ServiceCards services={game} gameCount={null} />);
  expect(screen.getByRole('link', { name: /웹게임/ }).textContent).not.toContain('종');
});

it('서비스가 없으면 아무것도 그리지 않는다', () => {
  const { container } = render(<ServiceCards services={[]} />);
  expect(container.firstChild).toBeNull();
});
