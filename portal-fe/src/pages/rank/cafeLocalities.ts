/** Published regional representative/office points; never device or legal-dong locations. */
export interface CafeLocality {
  code: string; province: string; district: string; name: string;
  latitude: number; longitude: number; level: 'district' | 'neighborhood';
}
type LocalityData = { provinces: string[]; districts: [number, string][]; places: [string, number, string, number, number][] };
const provinceAliases: Record<string, string[]> = {
  서울특별시: ['서울'], 부산광역시: ['부산'], 대구광역시: ['대구'], 인천광역시: ['인천'],
  대전광역시: ['대전'], 울산광역시: ['울산'], 세종특별자치시: ['세종', '세종시'],
  경기도: ['경기'], 강원특별자치도: ['강원', '강원도'], 전북특별자치도: ['전북', '전라북도'],
  충청북도: ['충북'], 충청남도: ['충남'], 경상북도: ['경북'], 경상남도: ['경남'],
  제주특별자치도: ['제주', '제주도'], 전남광주통합특별시: ['전남', '전라남도', '광주', '광주광역시', '전남광주'],
};
const compact = (value: string) => value.normalize('NFKC').toLocaleLowerCase('ko').replace(/\s+/g, '');
type IndexedLocality = { locality: CafeLocality; paths: string[]; exactPaths: string[] };
let pending: Promise<IndexedLocality[]> | undefined;
function loadLocalities(): Promise<IndexedLocality[]> {
  if (!pending) {
    pending = fetch('/data/cafe-localities-20261019.json').then(async response => {
      if (!response.ok) throw new Error('지역 목록을 불러오지 못했습니다.');
      const data = await response.json() as LocalityData;
      return data.places.map(([code, parent, name, latitude, longitude]) => {
        const [provinceIndex, district] = data.districts[parent];
        const province = data.provinces[provinceIndex];
        const shortDistrict = district.replace(/([시군구])(?=\s|$)/g, '');
        const locality: CafeLocality = { code, province, district, name: name || district, latitude, longitude, level: name ? 'neighborhood' : 'district' };
        // Common unnumbered searches (역삼동) list the real administrative entries
        // (역삼1동/역삼2동); this is a search alias, never a legal-dong mapping.
        const names = [name, name.replace(/(?:제)?\d+(?:[·.,]\d+)*동$/, '동')];
        const paths = [province, ...(provinceAliases[province] ?? [])].flatMap(alias =>
          [district, shortDistrict].flatMap(area => names.map(label => compact(`${alias} ${area} ${label}`))));
        const exactPaths = [province, ...(provinceAliases[province] ?? []), ''].flatMap(alias =>
          (name ? [district, shortDistrict, ''] : [district, ...(compact(shortDistrict).length > 1 ? [shortDistrict] : [])]).flatMap(area =>
            names.map(label => compact(`${alias} ${area} ${label}`))));
        return { locality, paths, exactPaths };
      });
    }).catch(error => { pending = undefined; throw error; });
  }
  return pending;
}
/** Lazy, one shared GET per session. Qualified terms preserve ambiguous place names. */
export async function searchCafeLocalities(query: string): Promise<CafeLocality[]> {
  const terms = query.normalize('NFKC').trim().toLocaleLowerCase('ko').split(/\s+/).filter(Boolean);
  if (!terms.length) return [];
  const needle = compact(query);
  const score = (place: CafeLocality) => compact(place.name) === needle ? 0 : compact(place.district) === needle ? 1 : compact(place.name).startsWith(needle) ? 2 : 3;
  const matches = (await loadLocalities()).filter(({ paths }) => terms.every(term => paths.some(path => path.includes(term))));
  // A complete name should show its real equivalents, rather than suffix coincidences
  // such as 공항동/남항동 for 항동. Keep partial discovery when no complete name matches.
  const exact = matches.filter(({ exactPaths }) => exactPaths.includes(needle));
  return (exact.length ? exact : matches).map(({ locality }) => locality)
    .sort((a, b) => score(a) - score(b) || `${a.province} ${a.district} ${a.name}`.localeCompare(`${b.province} ${b.district} ${b.name}`, 'ko') || a.code.localeCompare(b.code))
    .slice(0, 20);
}
