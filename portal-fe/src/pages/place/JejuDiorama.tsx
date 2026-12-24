import type { PlaceLang } from '../../api/placeApi';
import './GyeongjuDiorama.css';
export const JEJU_DIORAMA = '/dioramas/jeju/index.html';
export function isJejuContext({ keyword = '', sidoCode, sigunguCode, areaCode, geo, autoRegion = false }: {
  keyword?: string; sidoCode?: string | null; sigunguCode?: string | null; areaCode?: string | null;
  geo?: {lat:number;lng:number} | null; autoRegion?: boolean;
}): boolean {
  if(autoRegion&&!keyword&&!areaCode&&!geo)return false;
  if(sidoCode)return sidoCode==='50';
  if(sigunguCode)return ['50110','50130'].includes(sigunguCode);
  if(areaCode)return areaCode==='39';
  const named=/(?:^|\s)(?:제주(?:도|시)?|서귀포(?:시)?|jeju(?:-si)?|seogwipo(?:-si)?)(?=\s|$)/i.test(keyword.trim());
  // A stale place name must not offer Jeju after the visitor moves elsewhere.
  if(geo)return named&&geo.lat>=33.05&&geo.lat<=34.2&&geo.lng>=126.1&&geo.lng<=127;
  return named;
}
export function JejuRegionDiorama({ lang }: { lang: PlaceLang }) {
  return <aside className="place-diorama" aria-label={lang === 'en' ? 'Jeju in 3D' : '제주 3D 지도'}>
    <a className="place-diorama-link" href={JEJU_DIORAMA}>{lang === 'en' ? 'Open Jeju 3D map (Korean)' : '제주 3D 지도 열기'}</a>
    <p>{lang === 'en' ? 'Explore Jeju and Seogwipo, with nearby islands. Interpreted buildings and terrain may differ from actual places.' : '제주시와 서귀포시, 주변 섬을 둘러보세요. 건물과 지형은 실제 모습과 다를 수 있습니다.'}</p>
  </aside>;
}
