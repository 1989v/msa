import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import type { Attraction } from '../../../api/placeApi';
import { AttractionDiorama, GyeongjuRegionDiorama } from '../GyeongjuDiorama';
import { GYEONGJU_SITES, gyeongjuExhibit, isGyeongjuContext } from '../gyeongjuCatalogue';

const tower = GYEONGJU_SITES.find(s => s.name === '경주 첨성대')!;
const attraction = (extra: Partial<Attraction> = {}): Attraction => ({
  id: 'tourapi-1', contentId: '1', lang: 'ko', title: '첨성대', category: 'history', areaCode: null,
  sigunguName: '경주시', address: '경상북도 경주시 인왕동', latitude: tower.latitude!, longitude: tower.longitude!,
  imageUrl: null, tel: null, overview: null, distanceKm: null, position: 0, contentTypeId: '12', ...extra,
});
afterEach(cleanup);

describe('curated Gyeongju catalogue matching', () => {
  it('preserves all 240 fixed-site IDs and matches located canonical names at their own location', () => {
    expect(GYEONGJU_SITES).toHaveLength(240);
    expect(new Set(GYEONGJU_SITES.map(s => s.id)).size).toBe(240);
    for (const site of GYEONGJU_SITES) {
      const result = gyeongjuExhibit(attraction({ title: site.name, latitude: site.latitude!, longitude: site.longitude! }));
      expect(result?.id ?? null, site.name).toBe(site.latitude == null ? null : site.id);
    }
  });
  it.each(['첨성대', '경주 첨성대', 'Cheomseongdae Observatory', 'Gyeongju Cheomseongdae Observatory'])('matches reviewed name %s', title => {
    expect(gyeongjuExhibit(attraction({ title }))?.href).toBe('/dioramas/gyeongju/exhibits.html#/1113700310000');
  });
  it.each(['경주 첨성대 [유네스코 세계유산]', 'Cheomseongdae Observatory [UNESCO World Heritage]', 'Cheomseongdae Observatory (UNESCO World Heritage Site)'])('recognizes only a known editorial suffix: %s', title => {
    expect(gyeongjuExhibit(attraction({ title }))?.id).toBe(tower.id);
  });
  it('uses local Korean title for English records', () => {
    expect(gyeongjuExhibit(attraction({ title: 'Cheomseongdae Observatory (UNESCO)', titleLocal: '첨성대' }))?.id).toBe(tower.id);
  });
  it('rejects unrelated nearby places, businesses, festivals and distant namesakes', () => {
    for (const extra of [
      { title: '첨성대 카페' }, { title: '첨성대 축제', contentTypeId: '15' },
      { title: '첨성대', contentTypeId: '39' }, { title: '다른 관광지' },
      { latitude: 37.5, longitude: 127 }, { latitude: 0, longitude: 0 },
      { latitude: NaN }, { latitude: tower.latitude! + .02 },
      { title: '첨성대', address: null, sigunguName: null },
    ]) expect(gyeongjuExhibit(attraction(extra))).toBeNull();
  });
  it('does not substitute a child pagoda for the temple', () => {
    const temple = GYEONGJU_SITES.find(s => s.name === '경주 불국사')!;
    expect(gyeongjuExhibit(attraction({ title: 'Bulguksa Temple', latitude: temple.latitude!, longitude: temple.longitude! }))?.id).toBe(temple.id);
  });
  it.each(['경주', '경주시', 'Gyeongju', 'Gyeongju-si', 'Gyeongju City', '경주 관광지', 'Gyeongju attractions'])('recognizes city search %s without results', keyword => {
    expect(isGyeongjuContext({ keyword })).toBe(true);
  });
  it('recognizes region filters and rejects unrelated regions', () => {
    expect(isGyeongjuContext({ sidoCode: '47', sigunguCode: '130' })).toBe(true);
    expect(isGyeongjuContext({ sigunguCode: '47130' })).toBe(true);
    expect(isGyeongjuContext({ sidoCode: '11', sigunguCode: '130' })).toBe(false);
    expect(isGyeongjuContext({ keyword: '경주식당' })).toBe(false);
  });
});

describe('offline launch controls', () => {
  it('uses same-origin document links without embedding or preloading the viewer', () => {
    const { container } = render(<><GyeongjuRegionDiorama lang="en" /><AttractionDiorama attraction={attraction()} lang="en" /></>);
    expect(screen.getByRole('link', { name: 'Open Gyeongju 3D map (Korean)' })).toHaveAttribute('href', '/dioramas/gyeongju/gyeongju.html');
    expect(screen.getByRole('link', { name: /View 3D exhibit/ })).toHaveAttribute('href', '/dioramas/gyeongju/exhibits.html#/1113700310000');
    expect(screen.getByText('No photo is available.')).toBeInTheDocument();
    expect(container.querySelector('iframe, model-viewer, script, link[rel="preload"]')).toBeNull();
  });
  it('keeps the launch with missing photos and suppresses it for no match', () => {
    const view = render(<AttractionDiorama attraction={attraction()} lang="ko" />);
    expect(screen.getByText('등록된 사진이 없습니다.')).toBeInTheDocument();
    view.rerender(<AttractionDiorama attraction={attraction({ imageUrl: 'https://example.com/photo.jpg' })} lang="ko" />);
    expect(screen.queryByText('등록된 사진이 없습니다.')).toBeNull();
    view.rerender(<AttractionDiorama attraction={attraction({ title: '첨성대 카페' })} lang="ko" />);
    expect(screen.queryByRole('link')).toBeNull();
  });
});
