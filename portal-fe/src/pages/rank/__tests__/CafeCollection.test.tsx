import { MemoryRouter } from 'react-router-dom';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { afterEach, expect, it, vi } from 'vitest';
import CafeMilkFilter from '../CafeMilkFilter';
import CafeCollection, { CafeCollectionOptions, CafeCollectionEvidence } from '../CafeCollection';

vi.mock('../../../api/rankingApi', () => ({
  fetchCafeBrands: vi.fn(async () => [{ brandSlug: 'starbucks', brandName: '스타벅스' }, { brandSlug: 'coffeebean', brandName: '커피빈' }]),
  fetchCafeCollection: vi.fn(async () => [
    { brandSlug: 'starbucks', finishedAt: '2026-12-07T00:00:00Z', menuStatus: 'partial', milkStatus: 'unknown', changedRows: 0, publishedMilk: 0, options: [
      { scope: 'brand', availability: 'historical-campaign-statement', options: ['soy', 'oat'], checkedAt: '2026-12-07', sourcePublishedAt: '2021-09-23', sourceUrl: 'https://www.shinsegaegroupnewsroom.com/official/' },
      { scope: 'product', availability: 'named-product-statement', options: ['soy'], menuName: '제주 말차 라떼', checkedAt: '2026-12-07', sourcePublishedAt: '2026-01-12', sourceUrl: 'https://www.shinsegaegroupnewsroom.com/tea/' },
    ] },
    { brandSlug: 'coffeebean', finishedAt: '2026-12-07T00:00:00Z', menuStatus: 'ok', milkStatus: 'partial', changedRows: 2, publishedMilk: 0, options: [
      { scope: 'store', availability: 'listed-at-store', options: ['soy'], checkedAt: '2026-12-07', storeId: '140', storeName: '테헤란로비젼타워점', sourceUrl: 'https://www.coffeebeankorea.com/store/?StoreNo=140' },
    ] },
  ]),
}));
afterEach(cleanup);
const wrap = (element: React.ReactNode) => render(<QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}><MemoryRouter>{element}</MemoryRouter></QueryClientProvider>);
it('shows scoped soy facts next to filter even without any recipe results', async () => {
  wrap(<CafeMilkFilter filters={{ milkOption: 'soy' }} update={vi.fn()} />);
  expect((await screen.findAllByText('스타벅스')).length).toBeGreaterThan(0);
  expect(screen.getByText(/2021-09-23 당시 공식 안내 · 현재 제공 여부 미확인/)).toBeVisible();
  expect(screen.getByText(/2026-01-12 공식 안내 · 온도·크기별 변경 여부 미확인/)).toBeVisible();
  const destination = screen.getByRole('link', { name: '제주 말차 라떼 기본 영양정보 비교 ›' }).getAttribute('href')!;
  const params = new URL(destination, 'https://example.com').searchParams;
  expect(params.get('q')).toBe('제주 말차 라떼');
  expect(params.has('milkOption')).toBe(false);
  expect(screen.getByText(/테헤란로비젼타워점 안내 · 다른 매장 미확인/)).toBeVisible();
});
it('uses the same facts in the updates sheet and includes latest collection status', async () => {
  wrap(<CafeCollection updates />);
  expect(await screen.findByText(/메뉴 확인 완료 · 우유 옵션 일부 확인 · 메뉴 2건 반영/)).toBeVisible();
  expect(screen.getAllByRole('link', { name: '공식 안내 ↗' })).toHaveLength(3);
});
it('honors selected brand and option without inferring broader recipe availability', async () => {
  wrap(<CafeMilkFilter filters={{ brand: ['coffeebean'], milkOption: 'oat' }} update={vi.fn()} />);
  expect(await screen.findByText('현재 조건에 맞는 브랜드·매장 우유 옵션 안내가 없습니다.')).toBeVisible();
  expect(screen.queryByText('스타벅스')).toBeNull();
});

it('places matching named menus before general guidance and excludes unrelated queries', async () => {
  wrap(<CafeMilkFilter filters={{ milkOption: 'soy', q: '제주말차' }} update={vi.fn()} />);
  const named = await screen.findByRole('region', { name: '메뉴 이름으로 확인된 우유 변경' });
  expect(within(named).getByText('스타벅스')).toBeVisible();
  expect(within(named).getByText('제주 말차 라떼')).toBeVisible();
  const guidance = screen.getByRole('region', { name: '브랜드·매장 우유 옵션 안내' });
  expect(named.compareDocumentPosition(guidance) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  cleanup();
  wrap(<CafeMilkFilter filters={{ milkOption: 'soy', drinkName: '바닐라 라떼' }} update={vi.fn()} />);
  await screen.findByText(/테헤란로비젼타워점 안내/);
  expect(screen.queryByRole('region', { name: '메뉴 이름으로 확인된 우유 변경' })).toBeNull();
});
it('labels named examples in nearby mode without claiming local availability', async () => {
  wrap(<CafeMilkFilter filters={{ milkOption: 'soy' }} nearby update={vi.fn()} />);
  expect(await screen.findByRole('region', { name: '메뉴 이름으로 확인된 우유 변경' })).toBeVisible();
  expect(screen.getByText('브랜드 공식 안내입니다. 현재 위치 주변 매장의 제공 여부와 재고는 확인되지 않았습니다.')).toBeVisible();
});

it.each(['녹차', '녹차라떼', '말차라떼', '그린티라떼'])('finds the same official named drink for the registered tea alias %s', async q => {
  wrap(<CafeMilkFilter filters={{ milkOption: 'soy', q }} update={vi.fn()} />);
  const result = await screen.findByRole('region', { name: '메뉴 이름으로 확인된 우유 변경' });
  expect(within(result).getByText('제주 말차 라떼')).toBeVisible();
});

it('keeps all store links available behind one expandable list', async () => {
  const options = Array.from({ length: 70 }, (_, index) => ({ scope: 'store' as const, availability: 'listed-at-store', options: ['soy'], checkedAt: '2026-12-07', storeId: String(index), storeName: `확인 매장 ${index}`, sourceUrl: 'https://www.coffeebeankorea.com/store/store_data2.asp?StoreLocal=서울', storeUrl: `https://www.coffeebeankorea.com/store/store.asp?sNo=${index}` }));
  wrap(<CafeCollectionOptions brandSlug="coffeebean" options={options} />);
  expect(screen.getByText('우유 옵션이 안내된 매장 70곳 보기')).toBeVisible();
  expect(screen.queryByText('확인 매장 69')).toBeNull();
  const detail = screen.getByText('우유 옵션이 안내된 매장 70곳 보기').closest('details')!;
  detail.open = true;
  fireEvent(detail, new Event('toggle'));
  expect(await screen.findByText('확인 매장 69')).toBeVisible();
  expect(screen.getAllByRole('link', { name: '매장 정보 ↗' })).toHaveLength(70);
  expect(screen.getByText(/전체 매장 수가 아니며/)).toBeVisible();
});

it('attributes Ediya historical named options to the brand-selected report', () => {
  wrap(<CafeCollectionEvidence brandSlug="ediya" option={{ scope: 'product', options: ['oat'], availability: 'historical-named-product', checkedAt: '2026-12-07', sourcePublishedAt: '2023-03-14', sourceUrl: 'https://www.ediya.com/C/contents/media.html?tb_name=media&bbs_section=view&idx=569', coverage: 'brand-newsroom-linked-report', menuName: '카페라떼 / 바닐라라떼 / 토피넛라떼' }} />);
  expect(screen.getByText('이디야 뉴스룸에 소개된 보도')).toBeVisible();
  expect(screen.getByText(/2023-03-14 당시 안내 · 현재 제공 여부 미확인/)).toBeVisible();
  expect(screen.getByRole('link', { name: '공식 안내 ↗' })).toHaveAttribute('href', 'https://www.ediya.com/C/contents/media.html?tb_name=media&bbs_section=view&idx=569');
  expect(screen.queryByRole('link', { name: /영양정보 비교/ })).toBeNull();
});
