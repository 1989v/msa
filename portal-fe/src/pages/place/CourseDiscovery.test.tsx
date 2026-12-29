import { render, screen, fireEvent } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import CourseDiscovery from './CourseDiscovery';
import { rememberCourseState, loadCourseDiscovery } from './courseDiscoveryData';
vi.mock('./courseDiscoveryData', async importOriginal => ({
  ...await importOriginal<typeof import('./courseDiscoveryData')>(),
  loadCourseDiscovery: vi.fn().mockResolvedValue([
    { id: '100', title: '서울 골목 여행', latitude: 37.565, longitude: 127.016, region: '11', stopCount: 4, placeIds: [], schedule: '5시간', tours: [{ siteId: 'demo', stopId: '9856', name: '동대문디자인플라자', narrated: true }] },
    { id: '200', title: '부산 바다 여행', latitude: 35.1, longitude: 129, region: '26', stopCount: 3, placeIds: [], halfDay: { duration: '3시간', distance: '2km', firstStop: '출발 공원', lastStop: '도착 항구', caveat: '입장 조건을 확인해 주세요.' }, tours: [{ siteId: 'map', stopId: '88', name: '바다', narrated: false }] },
  ]),
}));
describe('course discovery panel', () => {
  it('shows actual region/title search with real detail links', async () => {
    render(<CourseDiscovery />);
    expect(await screen.findByText('서울 골목 여행')).toHaveAttribute('href', expect.stringContaining('100'));
    fireEvent.change(screen.getByLabelText('코스 지역'), { target: { value: '26' } });
    expect(screen.queryByText('서울 골목 여행')).not.toBeInTheDocument();
    expect(screen.getByText('부산 바다 여행')).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('코스 이름'), { target: { value: '없는 제목' } });
    expect(screen.getByText('여행 코스 0개')).toBeInTheDocument();
  });
  it('initializes region and filters narration independently of map-only sites', async () => {
    render(<CourseDiscovery initialRegion="26" />);
    await screen.findByText('부산 바다 여행');
    expect(screen.queryByText('서울 골목 여행')).not.toBeInTheDocument();
    expect(screen.getByText('바다 · 3D 지도')).toHaveAttribute('href', expect.stringContaining('88?tour3d=map'));
    fireEvent.click(screen.getByLabelText('3D 해설이 있는 코스'));
    expect(screen.getByText('여행 코스 0개')).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('코스 지역'), { target: { value: '' } });
    expect(screen.getByText('서울 골목 여행')).toBeInTheDocument();
    expect(screen.getByText('동대문디자인플라자 · 3D 해설')).toHaveAttribute('href', expect.stringContaining('9856?tour3d=demo'));
    expect(screen.getByText('안내 일정: 5시간')).toBeInTheDocument();
    expect(screen.queryByText('부산 바다 여행')).not.toBeInTheDocument();
  });
  it('combines half-day with current region, title and narration without resetting them', async () => {
    render(<CourseDiscovery initialRegion="26" />);
    await screen.findByText('부산 바다 여행');
    fireEvent.change(screen.getByLabelText('코스 이름'), { target: { value: '바다' } });
    fireEvent.click(screen.getByRole('button', { name: '반나절' }));
    expect(screen.getByRole('button', { name: '반나절' })).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByText('안내 시간 3시간 · 안내 거리 2km')).toBeInTheDocument();
    expect(screen.getByText('출발 출발 공원 → 도착 도착 항구')).toBeInTheDocument();
    expect(screen.getByText('방문 전 확인: 입장 조건을 확인해 주세요.')).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText('3D 해설이 있는 코스'));
    expect(screen.getByText('여행 코스 0개')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: '반나절' }));
    expect(screen.getByLabelText('코스 지역')).toHaveValue('26');
    expect(screen.getByLabelText('코스 이름')).toHaveValue('바다');
    expect(screen.getByLabelText('3D 해설이 있는 코스')).toBeChecked();
    expect(screen.getByText('여행 코스 0개')).toBeInTheDocument();
  });
  it('restores filters and expanded results after hub unmounts, without storing coordinates', async () => {
    const key = 'place.courseDiscovery.v1:hub:11';
    sessionStorage.removeItem(key);
    rememberCourseState(key, { region: '26', title: '바다', halfDayOnly: true, narratedOnly: true, shown: 12 });
    const rows = Array.from({ length: 14 }, (_, index) => ({ id: String(70000 + index), title: `바다 ${index + 1}`, latitude: 35, longitude: 129, region: '26', stopCount: 2, placeIds: [], halfDay: { duration: '3시간', distance: '2km', firstStop: '공원', lastStop: '항구', caveat: '확인해 주세요.' }, tours: [{ siteId: String(index), stopId: String(index + 1), name: '해설 장소', narrated: true }] }));
    vi.mocked(loadCourseDiscovery).mockResolvedValueOnce(rows).mockResolvedValueOnce(rows);
    const { unmount } = render(<CourseDiscovery initialRegion="11" stateScope="hub" />);
    await screen.findByText('여행 코스 14개');
    expect(document.querySelectorAll('.place-near-list > li')).toHaveLength(12);
    expect(screen.getByRole('button', { name: '여행 코스 2개 더 보기' })).toBeInTheDocument();
    expect(screen.getByLabelText('코스 지역')).toHaveValue('26');
    expect(screen.getByLabelText('코스 이름')).toHaveValue('바다');
    expect(screen.getByRole('button', { name: '반나절' })).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByLabelText('3D 해설이 있는 코스')).toBeChecked();
    unmount();
    render(<CourseDiscovery initialRegion="11" stateScope="hub" />);
    await screen.findByText('여행 코스 14개');
    expect(document.querySelectorAll('.place-near-list > li')).toHaveLength(12);
    expect(screen.getByRole('button', { name: '여행 코스 2개 더 보기' })).toBeInTheDocument();
    expect(JSON.parse(sessionStorage.getItem(key)!)).toEqual({ region: '26', title: '바다', halfDayOnly: true, narratedOnly: true, shown: 12 });
    expect(sessionStorage.getItem(key)).not.toContain('latitude');
  });
  it('retries a failed lazy index without clearing the selected region', async () => {
    vi.mocked(loadCourseDiscovery).mockRejectedValueOnce(new Error('offline'));
    render(<CourseDiscovery initialRegion="26" />);
    await screen.findByText('여행 코스를 불러오지 못했습니다.');
    fireEvent.click(screen.getByRole('button', { name: '다시 불러오기' }));
    await screen.findByText('부산 바다 여행');
    expect(screen.getByLabelText('코스 지역')).toHaveValue('26');
  });
  it('falls back to all Korea for invalid active region', async () => {
    render(<CourseDiscovery initialRegion="invalid" />);
    expect(await screen.findByText('서울 골목 여행')).toBeInTheDocument();
    expect(screen.getByText('부산 바다 여행')).toBeInTheDocument();
  });
  it('labels straight representative distance and actual count', async () => {
    render(<CourseDiscovery center={{ latitude: 37.564, longitude: 127.016 }} placeId="42" />);
    expect(await screen.findByText('방문지 4곳 · 대표 위치까지 직선 0.1km')).toBeInTheDocument();
    expect(screen.queryByText('부산 바다 여행')).not.toBeInTheDocument();
  });
});
