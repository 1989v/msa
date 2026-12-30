import type { SyntheticEvent } from 'react';
import MapPreview, { type PreviewPlace } from './MapPreview';
import '../placeMap.css';

export default function MapWaitHint({ lang, requested = false, onRequest, places, onSelect }: { lang: 'ko' | 'en'; requested?: boolean; onRequest?: (event: SyntheticEvent) => void; places?: PreviewPlace[]; onSelect?: (place: PreviewPlace) => void }) {
  const action = <div className="place-map-activation">{requested
    ? <p role="status">{lang === 'ko' ? '지도를 불러오는 중입니다' : 'Loading the map'}</p>
    : <button type="button" className="place-btn" onClick={onRequest}>{places === undefined ? (lang === 'ko' ? '지도 움직여 보기' : 'Open interactive map') : (lang === 'ko' ? '지도에서 탐색' : 'Explore map')}</button>}</div>;
  return <div className="place-map-wait">{places === undefined ? action : <MapPreview onSelect={onSelect} places={places} lang={lang} action={action} />}</div>;
}
