import { useEffect, type ComponentProps } from 'react';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter, Route, Routes, useLocation, useNavigate } from 'react-router-dom';
import { fetchAttraction, type AttractionDetail } from '../../../api/placeApi';
import { fetchMarket, fetchMarketDishes, searchMarketStores, type MarketResponse, type MarketStore } from '../../../api/marketApi';
import MarketMapPage from '../MarketMapPage';
import type MarketMap from '../MarketMap';
import { groupMarketPins } from '../marketView';
import { marketListStores } from '../MarketList';
vi.mock('../../../api/placeApi', async original => ({ ...await original<typeof import('../../../api/placeApi')>(), fetchAttraction: vi.fn() }));
vi.mock('../../../api/marketApi', async original => ({ ...await original<typeof import('../../../api/marketApi')>(), fetchMarket: vi.fn(), fetchMarketDishes: vi.fn(), searchMarketStores: vi.fn() }));
const bounds = { north: 37.51, south: 37.49, west: 126.99, east: 127.01 };
let mapProps: ComponentProps<typeof MarketMap>;
vi.mock('../MarketMap', () => ({ default: function MockMarketMap(props: ComponentProps<typeof MarketMap>) {
  mapProps = props;
  const { onViewportChange } = props;
  useEffect(() => { onViewportChange?.({ bounds, zoom: 17 }); }, [onViewportChange]);
  return <div data-testid="map"><button onClick={() => props.onSelect('필지2')}>핀 선택</button><button onClick={() => props.onViewportChange?.({ bounds: { ...bounds, north: 0, south: -1 }, zoom: 19 })}>지도 이동</button><button onClick={() => props.onOpenStore?.(2)}>상세 열기</button><button onClick={() => props.onSelect('필지1')}>맞춘 핀</button><button onClick={() => props.onDeselect?.()}>정보 창 닫기</button></div>;
} }));
const shop = (id: number, name: string, extra: Partial<MarketStore> = {}): MarketStore => ({
  id, name, items: null, zoneId: 1, membership: 'IN', latitude: 37.5, longitude: 127,
  roadAddress: null, jibunAddress: `필지${id}`, buildingName: null, dong: null, floor: null, ho: null,
  categoryMajor: '음식', categoryMid: '한식', categorySub: null, sources: ['ONNURI'], pinKind: 'EXACT', manual: false, actorKind: null, relativePosition: null, positionNote: null, ...extra,
});
const data: MarketResponse = {
  market: { name: '시장', marketType: 'STREET', sourceMarketType: null, storeCountRaw: '4', openingCycle: null, facilities: null, attribution: null },
  zones: [1, 2].map(id => ({ id, parentId: null, kind: 'BUILDING', name: `구역${id}`, dong: null, floor: null, children: [] })),
  stores: [shop(1, '가게'), shop(2, '하늘가게', { latitude: 37.5001 }), shop(3, '먼가게', { zoneId: 2, categoryMajor: '소매', categoryMid: '섬유·의복·신발 소매', latitude: 38 }), shop(4, '가나다 위치없음', { latitude: null })],
};
function Address() { const location = useLocation(); const navigate = useNavigate(); return <><output data-testid="address">{location.pathname}{location.search}</output><button onClick={() => navigate(-1)}>이전 주소</button></>; }
function mount(entry = '/attractions/7/market', entries = [entry]) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false, gcTime: 0 } } });
  return render(<QueryClientProvider client={client}><MemoryRouter initialEntries={entries} initialIndex={entries.length - 1}><Address /><Routes>
    <Route path="/attractions/:id/market" element={<MarketMapPage />} /><Route path="/en/attractions/:id/market" element={<MarketMapPage />} />
    <Route path="/attractions/:id" element={<p>관광지 상세</p>} /><Route path="/en/attractions/:id" element={<p>Attraction detail</p>} /><Route path="/before" element={<p>Before</p>} />
  </Routes></MemoryRouter></QueryClientProvider>);
}
beforeEach(() => {
  vi.mocked(searchMarketStores).mockResolvedValue(null);
  vi.mocked(fetchAttraction).mockResolvedValue({ id: '7', contentId: '100', title: '관광지', lang: 'ko', alternateId: '8' } as AttractionDetail);
  vi.mocked(fetchMarket).mockResolvedValue(data); vi.mocked(fetchMarketDishes).mockResolvedValue([]);
});
afterEach(() => { cleanup(); vi.resetAllMocks(); });
describe('dedicated market map page', () => {
  it('shows each shop\'s goods and puts a popular good into the search when picked', async () => {
    vi.mocked(fetchMarket).mockResolvedValue({ ...data, stores: [shop(1, '가게', { items: '과일,채소' }), shop(2, '하늘가게', { items: '과일', latitude: 37.5001 }), shop(3, '옷가게', { items: '정장' })] });
    mount(); const list = await screen.findByRole('complementary');
    const popular = await within(list).findByRole('navigation', { name: '많이 파는 품목' });
    expect(within(popular).getAllByRole('button').map(button => button.textContent)).toEqual(['과일 2']);
    expect(within(list).getAllByText('판매 품목')).toHaveLength(3);
    expect(within(list).getByText('채소')).toHaveClass('market-store-item');
    // 검색창에 쳤다 지운 뒤에도 고른 품목이 들어간다 — 손댄 입력은 defaultValue 를 따르지 않는다
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: '옷' } }); fireEvent.change(screen.getByRole('searchbox'), { target: { value: '' } });
    fireEvent.click(within(await within(list).findByRole('navigation', { name: '많이 파는 품목' })).getByRole('button', { name: /과일/ }));
    expect(screen.getByRole('searchbox')).toHaveValue('과일');
    await waitFor(() => expect(screen.getByTestId('address')).toHaveTextContent('marketQuery=%EA%B3%BC%EC%9D%BC'));
    await within(list).findByRole('heading', { name: '찾은 가게 2곳' });
    expect(within(list).queryByRole('navigation', { name: '많이 파는 품목' })).toBeNull();
  });
  it.each(['/attractions/7/market', '/en/attractions/7/market'])('loads attraction and market on %s with a detail back link', async entry => {
    mount(entry); await screen.findByRole('heading', { name: entry.startsWith('/en') ? '관광지' : '시장' });
    expect(fetchAttraction).toHaveBeenCalledWith('7');
    const en = entry.startsWith('/en'); expect(fetchMarket).toHaveBeenCalledWith('100', false, en ? 'en' : 'ko');
    expect(screen.getByRole('link', { name: en ? 'Back to attraction' : '관광지 상세로' })).toHaveAttribute('href', `${en ? '/en' : ''}/attractions/7`);
    expect(document.querySelectorAll('.market-map-list')).toHaveLength(1);
    expect(document.querySelector('.place-market-cluster-sheet')).toBeNull();
  });
  it('replaces an absent market route with detail', async () => {
    vi.mocked(fetchMarket).mockResolvedValue(null);
    mount('/attractions/7/market', ['/before', '/attractions/7/market']);
    await screen.findByText('관광지 상세');
    fireEvent.click(screen.getByRole('button', { name: '이전 주소' })); await screen.findByText('Before');
  });
  it('keeps good-price menus, attribution, and TourAPI menu details in the dedicated list', async () => {
    vi.mocked(fetchMarket).mockResolvedValue({ ...data,
      market: { ...data.market, goodPrice: { storeCount: 1, minPrice: 5000, maxPrice: 6000, attribution: { name: '착한가격 원천', url: 'https://example.com/price', license: '공개' } }, attribution: { name: '시장 원천', url: 'https://example.com/market', license: '공공누리' } },
      stores: [shop(2, '하늘가게', { goodPrice: { category: '한식', matchedBy: 'NAME', menus: [{ name: '칼국수', price: 5000 }, { name: '수제비', price: null }, { name: '비빔밥', price: 6000 }] }, tourMenu: { firstMenu: '빈대떡', treatMenu: '육회', attraction: { id: 9, lang: 'ko' } } })],
    });
    mount(); const list = await screen.findByRole('complementary');
    await within(list).findByText('착한가격');
    expect(list).toHaveTextContent('착한가격업소 1곳 · 5,000~6,000원');
    expect(within(list).getByRole('link', { name: '착한가격 원천' })).toHaveAttribute('href', 'https://example.com/price');
    expect(within(list).getByRole('link', { name: '시장 원천' })).toHaveAttribute('href', 'https://example.com/market');
    expect(list).toHaveTextContent('출처: 한국관광공사 TourAPI'); expect(list).toHaveTextContent('대표 메뉴: 빈대떡'); expect(list).toHaveTextContent('취급 메뉴: 육회');
    expect(list).toHaveTextContent('칼국수 5,000원 · 수제비'); expect(within(list).queryByText(/비빔밥/)).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: '핀 선택' }));
    expect(list).toHaveTextContent('칼국수 5,000원 · 수제비 · 비빔밥 6,000원');
  });
  it('roundtrips marketQuery with replace, removes empty values, and preserves other query state', async () => {
    mount('/attractions/7/market?marketQuery=가게&keep=1', ['/before', '/attractions/7/market?marketQuery=가게&keep=1']);
    const input = await screen.findByRole('searchbox'); expect(input).toHaveValue('가게');
    fireEvent.change(input, { target: { value: '먼가게' } });
    expect(screen.getByTestId('address')).toHaveTextContent('marketQuery=%EB%A8%BC%EA%B0%80%EA%B2%8C&keep=1');
    fireEvent.change(input, { target: { value: '' } }); expect(screen.getByTestId('address')).toHaveTextContent('/attractions/7/market?keep=1');
    fireEvent.click(screen.getByRole('button', { name: '이전 주소' })); await screen.findByText('Before');
  });
  it('never writes the search box value back while typing, so Korean IME composition is not broken by a stale URL value', async () => {
    mount(); const input = await screen.findByRole('searchbox');
    // React restores a controlled input to its current prop right after the input event; the router updates the URL in a transition, so that prop is still the old value.
    const own = Object.getOwnPropertyDescriptor(input, 'value') ?? Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value')!;
    const writes: string[] = [];
    Object.defineProperty(input, 'value', { configurable: true, get() { return own.get!.call(this); }, set(value) { writes.push(String(value)); own.set!.call(this, value); } });
    fireEvent.input(input, { target: { value: 'ㄴ' } });
    expect(screen.getByTestId('address')).toHaveTextContent('marketQuery=%E3%84%B4');
    expect(writes).toEqual([]);
    expect(input).toHaveValue('ㄴ');
  });
  it('intersects viewport and shop types but searches outside the viewport, with matching heading and rows', async () => {
    mount();
    await screen.findByRole('heading', { name: '현 지도에서 2곳 · 지도 위치 없음 1곳' });
    const list = screen.getByRole('complementary');
    expect(within(list).queryByText('먼가게')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: '의류·신발 (1)' }));
    expect(screen.getByRole('heading', { name: '현 지도에서 0곳' })).toBeInTheDocument();
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: '먼가게' } });
    expect(screen.getByRole('heading', { name: '찾은 가게 1곳' })).toBeInTheDocument(); expect(within(list).getByText('먼가게')).toBeInTheDocument();
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: '' } }); fireEvent.click(screen.getByRole('button', { name: '전체' }));
    fireEvent.click(screen.getByRole('button', { name: '지도 이동' })); expect(screen.getByRole('heading', { name: '현 지도에서 0곳 · 지도 위치 없음 1곳' })).toBeInTheDocument();
    expect(within(list).getByText('지도 위치 없음')).toBeInTheDocument();
  });
  it('lists only the picked pin\'s shops until the info window closes, and keeps the whole list when a row moved the map', async () => {
    mount(); await screen.findByRole('heading', { name: '현 지도에서 2곳 · 지도 위치 없음 1곳' });
    // 핀 선택은 시트를 올리지 않는다(정보 창이 가려진다). peek 에서는 목록 본문이 숨겨져 있어 손잡이로 연다.
    fireEvent.click(screen.getByRole('button', { name: '핀 선택' })); fireEvent.click(screen.getByRole('button', { name: '가게 목록 크기 조절' }));
    const list = screen.getByRole('complementary');
    expect(screen.getByRole('heading', { name: '고른 곳의 가게 1곳' })).toBeInTheDocument();
    expect(within(list).getAllByRole('listitem').map(row => row.querySelector('strong')!.textContent)).toEqual(['하늘가게']);
    expect(within(list).getByRole('listitem')).toHaveTextContent('고른 위치');
    fireEvent.click(screen.getByRole('button', { name: '정보 창 닫기' }));
    expect(screen.getByRole('heading', { name: '현 지도에서 2곳 · 지도 위치 없음 1곳' })).toBeInTheDocument(); expect(mapProps.selectedKey).toBeNull();
    const rows = within(list).getAllByRole('listitem'); expect(rows).toHaveLength(3); expect(rows.at(-1)).toHaveTextContent('지도 위치 없음');
    fireEvent.click(screen.getByRole('button', { name: '핀 선택' })); fireEvent.click(screen.getByRole('button', { name: '시장 전체 보기' }));
    expect(within(list).getAllByRole('listitem')).toHaveLength(4);
    // 목록에서 가게를 눌러 지도가 그 핀을 고른 경우는 목록을 줄이지 않는다. 그 뒤 지도에서 다른 핀을 고르면 그 핀의 가게만.
    fireEvent.click(screen.getByRole('button', { name: '지도에서 보기: 가게' })); expect(mapProps.focusStoreId).toBe(1);
    fireEvent.click(screen.getByRole('button', { name: '맞춘 핀' })); expect(mapProps.selectedKey).toBe('필지1'); expect(within(list).getAllByRole('listitem')).toHaveLength(4);
    fireEvent.click(screen.getByRole('button', { name: '핀 선택' })); expect(mapProps.focusStoreId).toBeNull(); expect(within(list).getAllByRole('listitem')).toHaveLength(1);
  });
  it('paginates by 50 in the same list and resets after a query', async () => {
    vi.mocked(fetchMarket).mockResolvedValue({ ...data, stores: Array.from({ length: 72 }, (_, index) => shop(index + 1, `상점${String(index).padStart(3, '0')}`)) });
    mount(); await screen.findByRole('heading', { name: '현 지도에서 72곳' });
    fireEvent.click(screen.getByRole('button', { name: '가게 목록 크기 조절' }));
    expect(within(screen.getByRole('complementary')).getAllByRole('listitem')).toHaveLength(50);
    fireEvent.click(screen.getByRole('button', { name: '더 보기' })); expect(within(screen.getByRole('complementary')).getAllByRole('listitem')).toHaveLength(72);
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: '상점' } }); expect(within(screen.getByRole('complementary')).getAllByRole('listitem')).toHaveLength(50);
  });
  it('numbers the selected parcel and search results in the list and on the map, and opens the detail panel from a row or the map', async () => {
    mount(); await screen.findByRole('heading', { name: '현 지도에서 2곳 · 지도 위치 없음 1곳' });
    expect(mapProps.numbers?.size ?? 0).toBe(0); expect(document.querySelectorAll('.market-list-no')).toHaveLength(0);
    fireEvent.click(screen.getByRole('button', { name: '핀 선택' })); fireEvent.click(screen.getByRole('button', { name: '가게 목록 크기 조절' }));
    expect([...mapProps.numbers!.entries()]).toEqual([[2, 1]]);
    const rows = within(screen.getByRole('complementary')).getAllByRole('listitem');
    expect(rows).toHaveLength(1); expect(rows[0].querySelector('.market-list-no')).toHaveTextContent('1');
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: '가게' } });
    expect([...mapProps.numbers!.values()]).toEqual([1, 2, 3]); expect(mapProps.numbers!.size).toBe(3);
    fireEvent.click(screen.getByRole('button', { name: '상세보기: 하늘가게' }));
    const dialog = screen.getByRole('dialog'); expect(dialog).toHaveFocus();
    expect(dialog).toHaveTextContent('하늘가게'); expect(dialog).toHaveTextContent('음식점'); expect(dialog).toHaveTextContent('음식 › 한식'); expect(dialog).toHaveTextContent('필지2'); expect(dialog).toHaveTextContent('가맹점');
    fireEvent.keyDown(dialog, { key: 'Escape' }); expect(screen.queryByRole('dialog')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: '상세 열기' })); expect(screen.getByRole('dialog')).toHaveTextContent('하늘가게');
    fireEvent.click(screen.getByRole('button', { name: '지도에서 보기' })); expect(mapProps.focusStoreId).toBe(2);
    fireEvent.click(screen.getByRole('button', { name: '닫기' })); expect(screen.queryByRole('dialog')).toBeNull();
  });
  it('toggles the detail panel from the same row button and the same map action', async () => {
    mount(); await screen.findByRole('heading', { name: '현 지도에서 2곳 · 지도 위치 없음 1곳' });
    fireEvent.click(screen.getByRole('button', { name: '가게 목록 크기 조절' }));
    fireEvent.click(screen.getByRole('button', { name: '상세보기: 하늘가게' })); expect(screen.getByRole('dialog')).toHaveTextContent('하늘가게');
    expect(mapProps.openStoreId).toBe(2);
    const close = screen.getByRole('button', { name: '상세 닫기: 하늘가게' }); expect(close).toHaveAttribute('aria-expanded', 'true');
    fireEvent.click(close); expect(screen.queryByRole('dialog')).toBeNull(); expect(screen.getByRole('button', { name: '상세보기: 하늘가게' })).toHaveAttribute('aria-expanded', 'false');
    fireEvent.click(screen.getByRole('button', { name: '상세 열기' })); expect(screen.getByRole('dialog')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: '상세 열기' })); expect(screen.queryByRole('dialog')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: '상세보기: 가게' })); fireEvent.click(screen.getByRole('button', { name: '상세보기: 하늘가게' }));
    expect(screen.getByRole('dialog')).toHaveTextContent('하늘가게');
  });
  it('shows the market\'s own stall number in the list row and detail, and keeps one numbers map while the numbering is unchanged', async () => {
    vi.mocked(fetchMarket).mockResolvedValue({ ...data, stores: data.stores.map(store => store.id === 2 ? { ...store, storeNo: '5-21호' } : store) });
    mount(); await screen.findByTestId('map');
    fireEvent.click(screen.getByRole('button', { name: '핀 선택' }));
    const numbers = mapProps.numbers;
    fireEvent.click(screen.getByRole('button', { name: '가게 목록 크기 조절' }));
    expect(mapProps.numbers).toBe(numbers);
    const row = within(screen.getByRole('complementary')).getAllByRole('listitem').find(item => item.textContent?.includes('하늘가게'))!;
    expect(row.querySelector('.market-store-no')).toHaveTextContent('5-21호');
    fireEvent.click(screen.getByRole('button', { name: '상세보기: 하늘가게' }));
    expect(screen.getByRole('dialog').querySelector('.market-store-no')).toHaveTextContent('5-21호');
  });
  it.each([['2', '하늘가게'], ['abc', null], ['999', null]])('opens the detail panel and focuses the shop from ?store=%s', async (store, name) => {
    mount(`/attractions/7/market?store=${store}`); await screen.findByTestId('map');
    if (name) { expect(screen.getByRole('dialog')).toHaveTextContent(name); expect(mapProps.focusStoreId).toBe(2); }
    else expect(screen.queryByRole('dialog')).toBeNull();
  });
  it('cycles peek/half/full, moves only one snap for a 60px drag, keeps the sheet on pin selection, and opens half on search focus', async () => {
    mount(); await screen.findByRole('heading', { name: '시장' });
    const page = document.querySelector('main')!; const handle = screen.getByRole('button', { name: '가게 목록 크기 조절' });
    expect(page).toHaveAttribute('data-snap', 'peek');
    fireEvent.click(handle); expect(page).toHaveAttribute('data-snap', 'half'); fireEvent.click(handle); expect(page).toHaveAttribute('data-snap', 'full'); fireEvent.click(handle); expect(page).toHaveAttribute('data-snap', 'peek');
    // JSDOM lacks PointerEvent on some versions; provide the browser's pointer coordinates.
    const pointer = (type: string, y: number) => { const event = new Event(type, { bubbles: true }); Object.defineProperty(event, 'clientY', { value: y }); fireEvent(handle, event); };
    pointer('pointerdown', 200); pointer('pointerup', 145); expect(page).toHaveAttribute('data-snap', 'peek');
    pointer('pointerdown', 200); pointer('pointerup', 140); fireEvent.click(handle); expect(page).toHaveAttribute('data-snap', 'half');
    pointer('pointerdown', 200); pointer('pointerup', 0); fireEvent.click(handle); expect(page).toHaveAttribute('data-snap', 'full');
    fireEvent.click(screen.getByRole('button', { name: '핀 선택' })); expect(page).toHaveAttribute('data-snap', 'full');
    fireEvent.click(handle); expect(page).toHaveAttribute('data-snap', 'peek');
    fireEvent.focus(screen.getByRole('searchbox')); expect(page).toHaveAttribute('data-snap', 'half');
  });
  it('shows only nonempty shop types and requests outside shops only on toggle', async () => {
    mount(); await screen.findByRole('heading', { name: '시장' });
    const nav = screen.getByRole('navigation', { name: '가게 유형' });
    expect(within(nav).getAllByRole('button').map(button => button.textContent)).toEqual(['전체', '음식점 (3)', '의류·신발 (1)']);
    expect(screen.queryByRole('button', { name: /다른 길/ })).toBeNull();
    fireEvent.click(screen.getByRole('checkbox', { name: '시장 밖도 보기' })); await waitFor(() => expect(fetchMarket).toHaveBeenLastCalledWith('100', true, 'ko'));
  });
});
it('uses match rank before Korean names while keeping a selected multi-shop parcel together and coordinate-less rows last', () => {
  const stores = [shop(1, '가 나', { items: '국밥' }), shop(2, '국밥집', { jibunAddress: '같은필지' }), shop(3, '다른국밥집', { jibunAddress: '같은필지' }), shop(4, '국밥가', { latitude: null })];
  const market = { ...data, stores };
  const key = groupMarketPins(stores).find(pin => pin.stores.some(store => store.id === 2))!.key;
  const { rows, selected } = marketListStores(market, '국밥', null, { bounds, zoom: 17 }, key, false);
  expect(rows.map(store => store.id)).toEqual([2, 3, 1, 4]); expect(selected.size).toBe(3);
  const pinned = marketListStores(market, '', null, { bounds, zoom: 17 }, key, false, [], undefined, true);
  expect(pinned.rows.map(store => store.id)).toEqual([1, 2, 3]); expect(pinned.pinned).toBe(true);
  // 검색 중에는 고른 핀이 있어도 검색 결과를 보인다
  expect(marketListStores(market, '국밥', null, { bounds, zoom: 17 }, key, false, [], undefined, true).pinned).toBe(false);
});

it('uses only engine IDs in score order, matching map highlights and evidence labels', async () => {
  vi.mocked(searchMarketStores).mockResolvedValue({ items: [{ storeId: 4, contentId: '100', matchedBy: 'ROMAN', score: 8 }, { storeId: 2, contentId: '100', matchedBy: 'DISH', score: 4 }], total: 2, markets: [] });
  mount('/attractions/7/market?marketQuery=국밥');
  await screen.findByText('음식');
  expect(Array.from(document.querySelectorAll('.market-list-rows li strong')).map(node => node.textContent)).toEqual(['가나다 위치없음', '하늘가게']);
  expect(screen.getByText('로마자')).toBeInTheDocument(); expect(mapProps.searchStoreIds).toEqual([4, 2]);
});
it.each(['null', 'empty', 'error'])('keeps browser dish fallback for %s engine responses', async kind => {
  if (kind === 'error') vi.mocked(searchMarketStores).mockRejectedValue(new Error('offline'));
  else vi.mocked(searchMarketStores).mockResolvedValue(kind === 'null' ? null : { items: [], total: 0, markets: [] });
  vi.mocked(fetchMarketDishes).mockResolvedValue([{ dish: '떡볶이', categorySub: '분식', dishEn: 'tteokbokki' }]);
  vi.mocked(fetchMarket).mockResolvedValue({ ...data, stores: [shop(1, '분식집', { categorySub: '분식' })] });
  mount('/attractions/7/market?marketQuery=떡볶이');
  await screen.findByText('관련 업종 · 분식');
  await waitFor(() => expect(searchMarketStores).toHaveBeenCalledTimes(1));
  expect(screen.getByText('분식집')).toBeInTheDocument(); expect(mapProps.searchStoreIds).toBeUndefined();
});

it('enters via type URL, preserves other params and clears focus and selection on type changes', async () => {
  mount('/attractions/7/market?type=food&keep=1');
  await screen.findByRole('heading', { name: '현 지도에서 2곳 · 지도 위치 없음 1곳' });
  expect(screen.getByRole('button', { name: '음식점 (3)' })).toHaveAttribute('aria-pressed', 'true');
  expect(mapProps.points.flatMap(point => point.stores.map(store => store.id))).toEqual([1, 2]);
  fireEvent.click(screen.getByRole('button', { name: '가게 목록 크기 조절' }));
  fireEvent.click(screen.getByRole('button', { name: '지도에서 보기: 가게' })); fireEvent.click(screen.getByRole('button', { name: '맞춘 핀' })); expect(mapProps.focusStoreId).toBe(1); expect(mapProps.selectedKey).toBe('필지1');
  fireEvent.click(screen.getByRole('button', { name: '의류·신발 (1)' }));
  expect(mapProps.selectedKey).toBeNull(); expect(mapProps.focusStoreId).toBeNull(); expect(screen.getByTestId('address')).toHaveTextContent('type=fashion&keep=1'); expect(screen.getByText('표시할 가게가 없습니다')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: '전체' })); expect(screen.getByTestId('address')).toHaveTextContent('/attractions/7/market?keep=1');
});
it('treats an invalid URL type as All', async () => {
  mount('/attractions/7/market?type=invalid'); await screen.findByRole('heading', { name: '현 지도에서 2곳 · 지도 위치 없음 1곳' }); expect(screen.getByRole('button', { name: '전체' })).toHaveAttribute('aria-pressed', 'true');
});


it.each(['/attractions/7/market', '/en/attractions/7/market'])('recovers a failed market request in place on %s', async entry => {
  const en = entry.startsWith('/en');
  vi.mocked(fetchMarket).mockRejectedValueOnce(new Error('offline')).mockResolvedValue(data);
  mount(entry);
  await screen.findByRole('heading', { name: en ? 'Could not load the market' : '시장 정보를 불러오지 못했습니다' });
  expect(screen.getByRole('link', { name: en ? 'Back to attraction' : '관광지 상세로' })).toHaveAttribute('href', en ? '/en/attractions/7' : '/attractions/7');
  fireEvent.click(screen.getByRole('button', { name: en ? 'Try again' : '다시 불러오기' }));
  await screen.findByTestId('map');
  expect(fetchMarket).toHaveBeenCalledTimes(2);
  expect(screen.getByTestId('address')).toHaveTextContent(entry);
});
it('recovers a failed attraction request before loading shops', async () => {
  vi.mocked(fetchAttraction).mockRejectedValueOnce(new Error('offline')).mockResolvedValue({ id: '7', contentId: '100', title: '관광지' } as AttractionDetail);
  mount(); await screen.findByRole('button', { name: '다시 불러오기' });
  expect(fetchMarket).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole('button', { name: '다시 불러오기' }));
  await screen.findByTestId('map'); expect(fetchAttraction).toHaveBeenCalledTimes(2);
});
it('switches between viewport shops and the whole market without changing the map', async () => {
  mount(); await screen.findByRole('heading', { name: '현 지도에서 2곳 · 지도 위치 없음 1곳' });
  fireEvent.click(screen.getByRole('button', { name: '시장 전체' }));
  expect(screen.getByRole('heading', { name: '시장 전체 가게 4곳' })).toBeInTheDocument();
  expect(within(screen.getByRole('complementary')).getByText('먼가게')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: '현재 지도' }));
  expect(screen.getByRole('heading', { name: '현 지도에서 2곳 · 지도 위치 없음 1곳' })).toBeInTheDocument();
  expect(within(screen.getByRole('complementary')).queryByText('먼가게')).toBeNull();
});
it('clears a failed search and shop type together while preserving unrelated URL state', async () => {
  mount('/attractions/7/market?marketQuery=없는가게&type=fashion&store=3&keep=1');
  await screen.findByRole('heading', { name: '찾은 가게 0곳' });
  expect(screen.getByRole('searchbox')).toHaveValue('없는가게');
  fireEvent.click(screen.getByRole('button', { name: '가게 목록 크기 조절' }));
  fireEvent.click(screen.getByRole('button', { name: '조건 지우고 전체 보기' }));
  expect(screen.getByRole('searchbox')).toHaveValue('');
  expect(screen.getByTestId('address')).toHaveTextContent('/attractions/7/market?keep=1');
  expect(screen.getByRole('heading', { name: '시장 전체 가게 4곳' })).toBeInTheDocument();
  expect(mapProps.focusStoreId).toBeNull(); expect(screen.queryByRole('dialog')).toBeNull();
});
it('clears only the search term when the clear search button is pressed', async () => {
  mount('/attractions/7/market?marketQuery=없는가게&type=food&keep=1');
  await screen.findByRole('heading', { name: '찾은 가게 0곳' });
  fireEvent.click(screen.getByRole('button', { name: '검색어 지우기' }));
  expect(screen.getByRole('searchbox')).toHaveValue(''); expect(screen.getByRole('searchbox')).toHaveFocus();
  expect(screen.getByTestId('address')).toHaveTextContent('type=food&keep=1');
  expect(screen.getByRole('button', { name: '음식점 (3)' })).toHaveAttribute('aria-pressed', 'true');
});
