import { usePersonActed } from './personActed';
import '../placeMap.css';

/** 지도 자리의 안내. 지도는 사람이 화면을 만진 뒤에 부르므로, 그 전까지 빈 상자 대신 보인다. */
export default function MapWaitHint({ lang }: { lang: 'ko' | 'en' }) {
  if (usePersonActed()) return null;
  return <p className="place-map-wait">{lang === 'en' ? 'Click or tap to show the map' : '화면을 누르면 지도가 나타납니다'}</p>;
}
