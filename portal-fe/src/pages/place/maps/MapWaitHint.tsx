import { usePersonActed } from './personActed';
import '../placeMap.css';

/** 지도 자리의 안내. 지도 상자 바로 뒤에 두면 지도가 그려질 때까지 빈 상자 대신 보인다(가리는 것은 CSS 가 한다). */
export default function MapWaitHint({ lang }: { lang: 'ko' | 'en' }) {
  const text = usePersonActed()
    ? { ko: '지도를 불러오는 중입니다', en: 'Loading the map' }
    : { ko: '화면을 누르면 지도가 나타납니다', en: 'Click or tap to show the map' };
  return <p className="place-map-wait">{text[lang]}</p>;
}
