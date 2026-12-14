import { render, screen } from '@testing-library/react';
import { expect, it, vi } from 'vitest';

vi.mock('../../../shell/serviceHref', async (importOriginal) => ({
  ...await importOriginal<typeof import('../../../shell/serviceHref')>(),
  isProd1989vHost: true,
  resolveServiceHref: (code: string, href: string) => code === 'place' ? 'https://place.1989v.com/' : href,
}));

import ServiceCards from '../ServiceCards';

it('프로덕션 경주 카드는 지도 파일로 바로 보낸다', () => {
  render(<ServiceCards services={[
    { code: 'place', label: '한국 관광 검색', tagline: null, href: '/place', status: 'OPEN', orderNo: 10 },
  ]} />);
  expect(screen.getByRole('link', { name: '한국 관광 검색' })).toHaveAttribute('href', 'https://place.1989v.com/');
  expect(screen.getByRole('link', { name: /경주 3D 관광지도/ })).toHaveAttribute('href', 'https://place.1989v.com/dioramas/gyeongju/gyeongju.html');
});
