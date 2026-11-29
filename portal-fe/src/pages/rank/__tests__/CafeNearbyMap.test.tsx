import { render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import CafeNearbyMap from '../CafeNearbyMap';
import { loadGoogleMaps } from '../../place/googleMaps';
import type { CafeNearbyBranch } from '../../../api/rankingApi';
vi.mock('../../place/googleMaps', () => ({ loadGoogleMaps: vi.fn() }));
const branches: CafeNearbyBranch[] = [
  { storeKey: 'a', brandSlug: 'starbucks', brandName: '스타벅스', displayName: '스타벅스 항동점', address: '서울', latitude: 37.48, longitude: 126.824, distanceM: 100 },
  { storeKey: 'b', brandSlug: 'parisbaguette', brandName: '파리바게뜨', displayName: '파리바게뜨 구로항동점', address: '서울', latitude: 37.481, longitude: 126.825, distanceM: 200 },
];
beforeEach(() => { vi.mocked(loadGoogleMaps).mockReset(); });
describe('visible nearby coordinate map', () => {
  it('shows public branch pins immediately while the street-map SDK is unavailable', async () => {
    vi.mocked(loadGoogleMaps).mockRejectedValue(new Error('VITE_GOOGLE_MAPS_KEY not set'));
    const view = render(<CafeNearbyMap stores={branches} />);
    expect(screen.getByRole('img', { name: '매장 좌표 위치도' })).toBeInTheDocument();
    expect(view.container.querySelectorAll('circle')).toHaveLength(2);
    expect(screen.getByText(/고유 지점 2곳 · 브랜드 2개/)).toBeInTheDocument();
    await screen.findByText(/도로지도 연결 없이 공개 매장 좌표/);
    expect(view.container.querySelectorAll('circle')).toHaveLength(2);
    expect(screen.getByText(/실제 도로 지도가 아닙니다/)).toBeInTheDocument();
    expect(loadGoogleMaps).toHaveBeenCalledWith();
  });
  it('attributes supplemental positions to the official Seoul license snapshot', async () => {
    vi.mocked(loadGoogleMaps).mockRejectedValue(new Error('offline'));
    const source = { sourceId: 'seoul-food-license', label: '서울특별시 휴게음식점 인허가', url: 'https://data.seoul.go.kr/dataList/OA-23059/S/1/datasetView.do', sourceAsOf: '2026-11-29', fetchedAt: '2026-11-29T11:12:00Z', eligibleRecords: 3973, sourceRecords: 149015, districts: 25, state: 'CURRENT' as const };
    render(<CafeNearbyMap stores={[{ ...branches[0], supplementSource: source, sourceRecordKey: 'license-1' }]} />);
    expect(screen.getByRole('link', { name: /서울특별시 휴게음식점 인허가/ })).toHaveAttribute('href', source.url);
    expect(screen.getByText(/서울 보충 좌표 · 기준일 2026-11-29/)).toBeInTheDocument();
    await screen.findByText(/도로지도 연결 없이/);
  });
  it('keeps all off-page locations and replaces coordinates when results change', async () => {
    vi.mocked(loadGoogleMaps).mockRejectedValue(new Error('offline'));
    const view = render(<CafeNearbyMap stores={branches} limited />);
    await waitFor(() => expect(screen.getByText(/후보 상한 내 고유 지점 2곳/)).toBeInTheDocument());
    view.rerender(<CafeNearbyMap stores={[branches[1]]} />);
    expect(view.container.querySelectorAll('circle')).toHaveLength(1);
    expect(screen.getByText(/고유 지점 1곳 · 브랜드 1개/)).toBeInTheDocument();
    expect(screen.queryByRole('img', { name: /스타벅스 항동점/ })).not.toBeInTheDocument();
  });
});
