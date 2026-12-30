import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import type { ReactElement } from 'react';
import { act, cleanup, fireEvent, render as baseRender, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import TourViewer from '../TourViewer';
import type { Site } from '../types';
const canvas = vi.hoisted(() => ({ onSelect: undefined as undefined | ((id: string) => void) }));
vi.mock('../DioramaCanvas', () => ({ default: ({ onSelect }: { onSelect: (id: string) => void }) => {
  canvas.onSelect = onSelect;
  return <div>3D canvas<button onClick={() => onSelect('two')}>Select map building</button></div>;
} }));
vi.mock('../NearbyGuide', () => ({ default: ({ onSelect }: { onSelect: (id: string) => void }) =>
  <button onClick={() => onSelect('garden')}>Select nearby guide</button> }));
function render(ui: ReactElement) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return baseRender(ui, { wrapper: ({ children }) => <QueryClientProvider client={client}>{children}</QueryClientProvider> });
}
vi.mock('../../../../api/placeApi', () => ({ fetchAttraction: vi.fn().mockResolvedValue({ overview: 'A cached introduction.' }) }));
afterEach(() => { cleanup(); window.history.replaceState(null, '', '/'); });
const site: Site = { id: 'sample', title: '경복궁', region: '서울', sidoCode: '11', lat: 37.5796, lon: 126.977, radius: 650, aliases: [], contentIds: [], level: 'map', points: [
  { id: 'one', title: '광화문', lat: 37.576, lon: 126.977, titleEn: 'Gwanghwamun', descriptionEn: 'The southern gate of the palace.', description: '경복궁 남쪽의 정문입니다.', sourceUrl: 'https://www.odii.kr/story/1', audioUrl: 'https://www.odii.kr/story/1' },
  { id: 'two', title: '근정전', lat: 37.578, lon: 126.977, description: '경복궁의 정전입니다.', sourceUrl: 'https://www.royalpalace.go.kr/', audioUrl: 'https://www.odii.kr/story/2' },
] };
describe('viewer descriptions and attribution', () => {
  it('links to an official HTML audio guide once instead of embedding it as audio', async () => {
    const close = vi.fn();
    const { container } = render(<TourViewer site={site} lang="ko" onClose={close} />);
    await screen.findByText('3D canvas');
    expect(screen.queryByRole('link', { name: '오디에서 해설 듣기' })).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: '광화문' }));
    const guide = screen.getByRole('link', { name: '오디에서 해설 듣기' });
    expect(guide).toHaveAttribute('href', site.points[0].audioUrl);
    expect(guide).toHaveAttribute('target', '_blank');
    expect(guide).toHaveAttribute('rel', 'noopener noreferrer');
    expect(screen.queryByRole('link', { name: '공식 안내' })).toBeNull();
    expect(container.querySelector('audio')).toBeNull();
    expect(screen.getByText(/지형과 건물 배치는 공개된 지도와 높이 자료를 따랐습니다/)).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'OpenStreetMap contributors' })).toHaveAttribute('href', 'https://www.openstreetmap.org/copyright');
    expect(screen.getByRole('link', { name: 'ODbL 1.0' })).toHaveAttribute('href', 'https://opendatacommons.org/licenses/odbl/1-0/');
    fireEvent.click(screen.getByRole('button', { name: '근정전' }));
    expect(screen.getByText('경복궁의 정전입니다.')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: '공식 안내' })).toHaveAttribute('href', site.points[1].sourceUrl);
    expect(screen.getByRole('link', { name: '오디에서 해설 듣기' })).toHaveAttribute('href', site.points[1].audioUrl);
    fireEvent.click(screen.getByRole('button', { name: 'EN' }));
    fireEvent.click(screen.getByRole('button', { name: 'Gwanghwamun' }));
    expect(screen.getByText('The southern gate of the palace.')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'KO' }));
    expect(screen.getByText('경복궁 남쪽의 정문입니다.')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: '닫기' })); expect(close).toHaveBeenCalledOnce();
  });
  it('retains English labels and does not offer audio for a point without an audio guide', async () => {
    render(<TourViewer site={{ ...site, points: [{ ...site.points[1], audioUrl: undefined }] }} lang="en" onClose={() => {}} />);
    await screen.findByText('3D canvas');
    fireEvent.click(screen.getByRole('button', { name: '근정전' }));
    expect(screen.getByRole('link', { name: 'Official source' })).toBeInTheDocument();
    expect(screen.queryByRole('link', { name: /Listen/ })).toBeNull();
    expect(screen.getByText(/follow open map and elevation data/)).toBeInTheDocument();
  });
});

it('uses the English attraction detail route when available and labels a Korean-only fallback', async () => {
  const { rerender } = render(<TourViewer site={{ ...site, attractionId: '123', alternateId: '456' }} lang="en" onClose={() => {}} />);
  expect(screen.getByRole('link', { name: 'Read the attraction introduction' })).toHaveAttribute('href', '/en/attractions/456');
  rerender(<TourViewer site={{ ...site, attractionId: '123' }} lang="en" onClose={() => {}} />);
  expect(screen.getByRole('link', { name: 'Read the attraction introduction (Korean)' })).toHaveAttribute('href', '/attractions/123');
});

it('jumps to nearby location controls without requesting location permission', async () => {
  const watchPosition = vi.fn();
  vi.stubGlobal('navigator', { geolocation: { watchPosition, clearWatch: vi.fn() } });
  try {
    render(<TourViewer site={site} lang="ko" onClose={() => {}} />);
    fireEvent.click(screen.getByRole('button', { name: '내 주변 해설' }));
    await vi.waitFor(() => expect(screen.getByRole('region', { name: '내 위치' })).toHaveFocus());
    expect(watchPosition).not.toHaveBeenCalled();
  } finally { cleanup(); vi.unstubAllGlobals(); }
});


it('starts with the whole site and keeps place choice until reset', async () => {
  render(<TourViewer site={site} lang="ko" onClose={() => {}} />);
  await screen.findByText('3D canvas');
  expect(screen.queryByRole('article')).toBeNull();
  expect(screen.getByRole('region', { name: '장소 둘러보기' })).toBeVisible();
  expect(screen.getByText('내 위치와 주변 해설').closest('details')).not.toHaveAttribute('open');
  fireEvent.click(screen.getByRole('button', { name: '광화문' }));
  expect(screen.getByRole('article')).toHaveTextContent('경복궁 남쪽의 정문입니다.');
  fireEvent.click(screen.getByRole('button', { name: 'EN' }));
  expect(screen.getByRole('article')).toHaveTextContent('The southern gate of the palace.');
  fireEvent.click(screen.getByRole('button', { name: 'Whole site' }));
  expect(screen.queryByRole('article')).toBeNull();
});

it.each(['ko', 'en'] as const)('shows map-only guidance without empty place or audio prompts in %s', async (lang) => {
  render(<TourViewer site={{ ...site, attractionId: '123', points: [] }} lang={lang} onClose={() => {}} />);
  await screen.findByText('3D canvas');
  expect(screen.queryByText(/전체 장소|All places|이름을 눌러|Tap a name/)).toBeNull();
  expect(await screen.findByText(lang === 'ko' ? /A cached introduction/ : /Explore the buildings and paths/)).toBeInTheDocument();
  if (lang === 'en') expect(screen.getByRole('link', { name: 'Read the attraction introduction (Korean)' })).toHaveAttribute('href', '/attractions/123');
  else expect(screen.queryByRole('link', { name: '관광지 상세 소개 보기' })).toBeNull();
  expect(screen.queryByRole('link', { name: /Listen|오디에서/ })).toBeNull();
});

it('uses place wording for a non-building feature without promising audio', async () => {
  const point = { ...site.points[1], kind: 'feature' as const, audioUrl: undefined, audioUrlEn: undefined };
  render(<TourViewer site={{ ...site, points: [point] }} lang="ko" onClose={() => {}} />);
  await screen.findByText('3D canvas');
  fireEvent.click(screen.getByRole('button', { name: point.title }));
  expect(screen.getByRole('article', { name: '선택한 장소 설명' })).toBeInTheDocument();
  expect(screen.queryByText('선택한 건물')).toBeNull();
  expect(screen.queryByRole('link', { name: '오디에서 해설 듣기' })).toBeNull();
});


it('searches both languages, filters categories and browses only matching guides', async () => {
  const points = [
    { ...site.points[0], kind: 'building' as const },
    { ...site.points[1], titleEn: 'Geunjeongjeon', kind: 'building' as const },
    { ...site.points[1], id: 'garden', title: '정원', titleEn: 'Garden', kind: 'feature' as const },
  ];
  render(<TourViewer site={{ ...site, points }} lang="ko" onClose={() => {}} />);
  await screen.findByText('3D canvas');
  const search = screen.getByRole('searchbox');
  fireEvent.change(search, { target: { value: 'Gwang' } });
  expect(screen.getByRole('button', { name: '광화문' })).toBeVisible();
  expect(screen.queryByRole('button', { name: '근정전' })).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: '광화문' }));
  expect(screen.queryByRole('button', { name: '다음' })).toBeNull();
  fireEvent.change(search, { target: { value: '' } });
  fireEvent.change(screen.getByRole('combobox', { name: '종류' }), { target: { value: 'building' } });
  expect(screen.queryByRole('button', { name: '정원' })).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: '다음' }));
  expect(screen.getByRole('article')).toHaveTextContent('근정전');
  fireEvent.click(screen.getByRole('button', { name: '이전' }));
  expect(screen.getByRole('article')).toHaveTextContent('광화문');
  fireEvent.change(search, { target: { value: '없는 장소' } });
  expect(screen.getByText('검색한 장소가 없습니다.')).toBeVisible();
  expect(screen.getByRole('article')).toHaveTextContent('광화문');
  expect(screen.queryByRole('button', { name: '다음' })).toBeNull();
  fireEvent.click(screen.getByRole('button', { name: 'EN' }));
  fireEvent.change(search, { target: { value: '근정' } });
  expect(screen.getByRole('button', { name: 'Geunjeongjeon' })).toBeVisible();
  expect(screen.getByRole('article')).toHaveTextContent('Gwanghwamun');
  fireEvent.click(screen.getByRole('button', { name: 'Whole site' }));
  expect(screen.queryByRole('article')).toBeNull();
  expect(search).toHaveValue('근정');
});


it.each([
  ['Select map building', 'Garden', 'feature', '', 'all', '근정전', true],
  ['Select map building', 'Garden', 'building', '', 'building', '근정전', false],
  ['Select map building', 'Palace', 'feature', 'Palace', 'all', '근정전', false],
  ['Select map building', 'Palace', 'building', 'Palace', 'building', '근정전', false],
  ['Select nearby guide', 'Palace', 'building', '', 'all', '정원', false],
] as const)('preserves only matching filters via %s (%s, %s)', async (button, query, category, expectedQuery, expectedCategory, title, next) => {
  const points = [
    { ...site.points[0], titleEn: 'Palace Gate', kind: 'building' as const },
    { ...site.points[1], titleEn: 'Palace Hall', kind: 'building' as const },
    { ...site.points[1], id: 'garden', title: '정원', titleEn: 'Garden', kind: 'feature' as const },
  ];
  render(<TourViewer site={{ ...site, points }} lang="ko" onClose={() => {}} />);
  await screen.findByText('3D canvas');
  const callback = canvas.onSelect;
  fireEvent.change(screen.getByRole('searchbox'), { target: { value: query } });
  fireEvent.change(screen.getByRole('combobox', { name: '종류' }), { target: { value: category } });
  expect(canvas.onSelect).toBe(callback);
  if (button === 'Select nearby guide') fireEvent.click(screen.getByRole('button', { name: '내 주변 해설' }));
  fireEvent.click(screen.getByRole('button', { name: button }));
  expect(screen.getByRole('searchbox')).toHaveValue(expectedQuery);
  expect(screen.getByRole('combobox', { name: '종류' })).toHaveValue(expectedCategory);
  expect(screen.getByRole('article')).toHaveTextContent(title);
  expect(screen.getByRole('button', { name: '이전' })).toBeEnabled();
  expect(screen.getByRole('button', { name: '다음' }).hasAttribute('disabled')).toBe(!next);
  expect(canvas.onSelect).toBe(callback);
});

it('puts the selected guide before search and moves focus between finding and reading', async () => {
  render(<TourViewer site={site} lang="ko" onClose={() => {}} />);
  await screen.findByText('3D canvas');
  fireEvent.click(screen.getByRole('button', { name: '장소 찾기' }));
  const search = screen.getByRole('searchbox', { name: '장소 이름으로 검색' });
  expect(search).toHaveFocus();
  fireEvent.click(screen.getByRole('button', { name: '광화문' }));
  const article = screen.getByRole('article', { name: '선택한 장소 설명' });
  await vi.waitFor(() => expect(article).toHaveFocus());
  expect(article.compareDocumentPosition(search) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  fireEvent.click(screen.getByRole('button', { name: '장소 찾기' }));
  expect(search).toHaveFocus();
  expect(article).toHaveTextContent('경복궁 남쪽의 정문입니다.');
});

it('keeps language beside close and handles a long English title without a second visible title', async () => {
  const title = 'A very long English attraction name with several architectural and geographical qualifiers';
  const close = vi.fn();
  render(<TourViewer site={{ ...site, titleEn: title }} lang="en" onClose={close} />);
  await screen.findByText('3D canvas');
  const language = screen.getByRole('group', { name: 'Guide language' });
  expect(language.closest('.tour3d-header-actions')).toContainElement(screen.getByRole('button', { name: 'Close' }));
  expect(screen.getByRole('heading', { name: title })).toBeInTheDocument();
  fireEvent.keyDown(document, { key: 'Escape' });
  expect(close).toHaveBeenCalledOnce();
});

it('describes terrain without claiming the same sample spacing for every map', async () => {
  render(<TourViewer site={{ ...site, id: 'tour-126435' }} lang="en" onClose={() => {}} />);
  await screen.findByText('3D canvas');
  expect(screen.getByText(/follow open map and elevation data/)).toBeInTheDocument();
  expect(screen.queryByText(/50 m|50m/)).toBeNull();
});

it('shows a site-specific English introduction without using its Korean detail cache', async () => {
  render(<TourViewer site={{ ...site, id: 'tour-127642', attractionId: '4490', points: [] }} lang="en" onClose={() => {}} />);
  expect(screen.getByText(/Built in 1405, Changdeokgung/)).toBeInTheDocument();
  expect(screen.queryByText('A cached introduction.')).toBeNull();
});

it('opens a shared point and preserves it when switching languages', async () => {
  window.history.replaceState(null, '', '/?tour3d=sample&point=one');
  render(<TourViewer site={site} lang="ko" onClose={() => {}} />);
  expect(screen.getByText('경복궁 남쪽의 정문입니다.')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'EN' }));
  expect(screen.getByText('The southern gate of the palace.')).toBeInTheDocument();
  expect(new URLSearchParams(window.location.search).get('point')).toBe('one');
});

it('stops location immediately when its panel closes', async () => {
 const clearWatch=vi.fn(); const watchPosition=vi.fn().mockReturnValue(17);
 vi.stubGlobal('navigator',{geolocation:{watchPosition,clearWatch}});
 try {
  render(<TourViewer site={site} lang="en" onClose={()=>{}}/>);
  const details=document.querySelector<HTMLDetailsElement>('.tour3d-location-details')!;
  details.open=true;fireEvent(details,new Event('toggle'));
  fireEvent.click(screen.getByRole('button',{name:'Use my location'}));
  expect(watchPosition).toHaveBeenCalledTimes(1);
  details.open=false;fireEvent(details,new Event('toggle'));
  expect(clearWatch).toHaveBeenCalledWith(17);
 } finally {vi.unstubAllGlobals();}
});
it.each([['ja','現在地を確認'],['zh-CN','确认我的位置']] as const)('localizes the location controls and denial state in %s', async (lang,label) => {
 let failure!:PositionErrorCallback;
 vi.stubGlobal('navigator',{geolocation:{watchPosition:(_success:PositionCallback,error:PositionErrorCallback)=>{failure=error;return 7;},clearWatch:vi.fn()}});
 try {
  render(<TourViewer site={site} lang={lang} onClose={()=>{}}/>);
  const details=document.querySelector<HTMLDetailsElement>('.tour3d-location-details')!;
  details.open=true;fireEvent(details,new Event('toggle'));
  fireEvent.click(screen.getByRole('button',{name:label}));
  await act(async()=>failure({code:1} as GeolocationPositionError));
  expect(screen.getByText(lang==='ja'?'位置情報が許可されていません。':'未获定位权限。')).toBeInTheDocument();
 } finally {vi.unstubAllGlobals();}
});
