import type { SyntheticEvent } from 'react';
import '../placeMap.css';

export default function MapWaitHint({ lang, requested = false, onRequest }: { lang: 'ko' | 'en'; requested?: boolean; onRequest?: (event: SyntheticEvent) => void }) {
  return <div className="place-map-wait">{requested
    ? <p role="status">{lang === 'ko' ? '지도를 불러오는 중입니다' : 'Loading the map'}</p>
    : <button type="button" className="place-btn" onClick={onRequest}>{lang === 'ko' ? '지도 보기' : 'Show map'}</button>}</div>;
}
