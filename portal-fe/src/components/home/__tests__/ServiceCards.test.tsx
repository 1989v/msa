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

it('관광 검색 다음에 가상여행과 게임 순서로 놓는다', () => {
  render(<ServiceCards services={[services[0], { ...services[1], code: 'game', label: '웹게임', href: '/games' }]} />);
  const links = screen.getAllByRole('link');
  expect(links.map((link) => link.querySelector('.svc-card-label')?.textContent)).toEqual(['한국 관광 검색', '가상여행', '웹게임']);
  expect(links[1]).toHaveAttribute('href', '/spaces');
  expect(links[1].querySelector('.svc-card-icon svg')).toBeTruthy();
  expect(links[1]).toHaveTextContent('경주·제주 입체 지도와 계절 풍경 둘러보기');
});

it('관광 검색이 보이지 않으면 경주 바로가기를 추가하지 않는다', () => {
  const view = render(<ServiceCards services={[services[1]]} />);
  expect(screen.queryByRole('link', { name: /가상여행/ })).toBeNull();
  view.rerender(<ServiceCards services={[{ ...services[0], status: 'PREOPEN' }, services[1]]} />);
  expect(screen.queryByRole('link', { name: /가상여행/ })).toBeNull();
  view.rerender(<ServiceCards services={[{ ...services[0], href: null }, services[1]]} />);
  expect(screen.queryByRole('link', { name: /가상여행/ })).toBeNull();
});

it('같은 코드나 지도 경로가 있어도 경주 카드는 한 번만 나온다', () => {
  render(<ServiceCards services={[
    { ...services[1], code: 'gyeongju', label: '경주 기존 카드', href: '/old' },
    services[0],
    { ...services[1], code: 'tour-map', label: '중복 지도', href: 'https://place.1989v.com/dioramas/gyeongju/gyeongju.html?from=home' },
  ]} />);
  expect(screen.getAllByRole('link')).toHaveLength(2);
  expect(screen.getByRole('link', { name: /가상여행/ })).toHaveAttribute('href', '/spaces');
  expect(screen.queryByText('중복 지도')).toBeNull();
});

it('관광 검색이 없으면 서버 제공 경주 항목을 그대로 둔다', () => {
  render(<ServiceCards services={[{ ...services[1], code: 'gyeongju', label: '경주 기존 카드', href: '/custom-map' }]} />);
  expect(screen.getByRole('link', { name: '경주 기존 카드' })).toHaveAttribute('href', '/custom-map');
});


it('전시 주소가 올바른 URL이 아니어도 다른 카드를 그린다', () => {
  render(<ServiceCards services={[services[0], { ...services[1], href: 'http://[' }]} />);
  expect(screen.getByRole('link', { name: '새 서비스' })).toHaveAttribute('href', 'http://[');
  expect(screen.getByRole('link', { name: /가상여행/ })).toBeTruthy();
});

it('기존 지도와 새 가상여행 전시 항목을 관광 옆의 바로가기 하나로 합친다', () => {
  render(<ServiceCards services={[
    { ...services[1], code: 'diorama', label: '이전 지도', href: '/legacy' },
    { ...services[1], code: 'spaces', label: '서버 가상여행', href: '/spaces' },
    services[0],
    { ...services[1], code: 'space-alias', label: '중복 가상여행', href: 'https://1989v.com/spaces?from=server' },
    { ...services[1], code: 'old-map', label: '경주 지도', href: 'https://place.1989v.com/dioramas/gyeongju/gyeongju.html' },
  ]} />);
  expect(screen.getAllByRole('link')).toHaveLength(2);
  expect(screen.getAllByRole('link', { name: /가상여행/ })).toHaveLength(1);
  expect(screen.getByRole('link', { name: /가상여행/ })).toHaveAttribute('href', '/spaces');
});
