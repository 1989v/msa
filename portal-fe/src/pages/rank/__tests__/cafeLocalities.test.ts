// @vitest-environment node
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { gzipSync } from 'node:zlib';
import { beforeEach, describe, expect, it, vi } from 'vitest';
const raw = readFileSync(new URL('../../../../public/data/cafe-localities-20261019.json', import.meta.url), 'utf8');
const data = JSON.parse(raw);
beforeEach(() => {
  vi.resetModules();
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => data }));
});
async function search(query: string) { return (await import('../cafeLocalities')).searchCafeLocalities(query); }
describe('official offline locality search', () => {
  it('does not fetch for empty input and shares one lazy request concurrently', async () => {
    expect(await search('  ')).toEqual([]); expect(fetch).not.toHaveBeenCalled();
    await Promise.all([search('항동'), search('부산')]);
    expect(fetch).toHaveBeenCalledTimes(1); expect(fetch).toHaveBeenCalledWith('/data/cafe-localities-20261019.json');
  });
  it('returns the verified current Hangdong office point for qualified and compact aliases', async () => {
    for (const term of ['항동', '구로구 항동', '서울 구로 항동', '서울특별시 구로구 항동', '서울구로항동', '  서울  구로  항동  ']) {
      expect((await search(term))[0]).toEqual({
        code: '1153080000', province: '서울특별시', district: '구로구', name: '항동',
        latitude: 37.47912423084833, longitude: 126.82241115261101, level: 'neighborhood',
      });
    }
  });
  it('disambiguates repeated districts and neighborhoods', async () => {
    const central = (await search('중구')).filter(place => place.level === 'district');
    expect(new Set(central.map(place => place.province)).size).toBeGreaterThan(3);
    expect(new Set((await search('중앙동')).map(place => place.district)).size).toBeGreaterThan(3);
    expect((await search('부산 중구')).some(place => place.province === '부산광역시' && place.level === 'district')).toBe(true);
    const suwon = await search('경기 수원 영통');
    expect(suwon.length).toBeGreaterThan(0);
    expect(suwon.every(place => place.district.includes('수원시'))).toBe(true);
  });
  it('filters complete names to meaningful exact equivalents while retaining ambiguous places', async () => {
    for (const term of ['항동', '구로구 항동', '서울구로항동']) {
      expect((await search(term)).map(place => place.name)).toEqual(['항동']);
    }
    const districts = await search('중구');
    expect(districts.length).toBeGreaterThan(3);
    expect(districts.every(place => place.level === 'district' && place.name === '중구')).toBe(true);
    const neighborhoods = await search('중앙동');
    expect(new Set(neighborhoods.map(place => place.district)).size).toBeGreaterThan(3);
    expect(neighborhoods.every(place => /^중앙(?:제)?[0-9·.,]*동$/.test(place.name))).toBe(true);
  });
  it('retains partial discovery and exact numbered administrative names', async () => {
    expect((await search('항')).length).toBeGreaterThan(1);
    expect((await search('서울 강남 역삼1동')).map(place => place.name)).toEqual(['역삼1동']);
    expect((await search('서울 강남 역삼동')).map(place => place.name)).toEqual(['역삼1동', '역삼2동']);
  });
  it('matches common unnumbered dong searches while returning real administrative entries', async () => {
    const found = await search('서울 강남 역삼동');
    expect(found.length).toBeGreaterThan(1);
    expect(found.every(place => place.district === '강남구' && /역삼.*동/.test(place.name))).toBe(true);
    expect(found.some(place => place.name === '역삼동')).toBe(false);
  });
  it('covers all valid nationwide source rows, 읍/면 and renamed provinces with unique codes', async () => {
    expect(data.provinces).toHaveLength(16);
    expect(data.places).toHaveLength(3821);
    expect(data.places.filter((row: unknown[]) => row[2])).toHaveLength(3565);
    expect(new Set(data.places.map((row: unknown[]) => row[0])).size).toBe(3821);
    for (const query of ['제주 애월읍', '강원 평창 봉평면', '세종 조치원읍', '전북 전주', '경남 창원', '전남 목포', '광주 동구']) expect((await search(query)).length, query).toBeGreaterThan(0);
    for (const [code, parent, , lat, lng] of data.places) {
      expect(code).toMatch(/^\d{10}$/); expect(data.districts[parent]).toBeDefined();
      expect(lat).toBeGreaterThanOrEqual(33); expect(lat).toBeLessThanOrEqual(39);
      expect(lng).toBeGreaterThanOrEqual(124); expect(lng).toBeLessThanOrEqual(132);
    }
  });
  it('caps broad input and returns no unknown names', async () => {
    expect(await search('동')).toHaveLength(20); expect(await search('존재하지않는동네')).toEqual([]);
  });
  it('matches reproducible provenance and the explicit official-office correction', () => {
    const provenance = JSON.parse(readFileSync(new URL('../../../../scripts/cafe-localities.provenance.json', import.meta.url), 'utf8'));
    expect(createHash('sha256').update(raw).digest('hex')).toBe(provenance.resourceSha256);
    const override = provenance.overrides[0];
    const row = data.places.find((place: unknown[]) => place[0] === override.code);
    expect(row.slice(3)).toEqual([override.latitude, override.longitude]);
    expect(override.source).toContain('https://www.guro.go.kr/');
    expect(row.slice(3)).not.toEqual([override.supersededKmaLatitude, override.supersededKmaLongitude]);
  });
  it('keeps one lazy resource below 250KB raw and 85KB gzip', () => {
    expect(Buffer.byteLength(raw)).toBeLessThan(250_000); expect(gzipSync(raw).byteLength).toBeLessThan(85_000);
  });
  it('recovers a failed request on retry', async () => {
    vi.mocked(fetch).mockRejectedValueOnce(new Error('offline'));
    await expect(search('항동')).rejects.toThrow('offline'); expect((await search('항동'))[0].name).toBe('항동');
    expect(fetch).toHaveBeenCalledTimes(2);
  });
});
