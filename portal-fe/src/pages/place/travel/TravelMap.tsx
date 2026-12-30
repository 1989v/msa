import { useEffect, useRef, useState } from 'react';
import MapPreview from '../maps/MapPreview';
import { canRequestMap, useMapIntent, useMapNeeded } from '../maps/useMapNeeded';
import type { MapPin } from '../placeMap';
import type { NationalLang } from './national';
import '../placeMap.css';
export default function TravelMap({ lang, title, lat, lon }: { lang: NationalLang; title: string; lat: number; lon: number }) {
  const host = useRef<HTMLDivElement>(null);
  const intent = useMapIntent();
  const [failed, setFailed] = useState(false);
  const [retry, setRetry] = useState(0);
  const needed = useMapNeeded(host, true, intent.requested);
  const ja = lang === 'ja';
  useEffect(() => {
    if (!needed || !host.current) return;
    let cancelled = false; let dispose: (() => void) | undefined; let pin: MapPin | undefined;
    void import('../placeMap').then(({ mountPlaceMap }) => {
      if (cancelled || !host.current) return;
      dispose = mountPlaceMap(host.current, { lang: 'en', center: { lat, lng: lon }, zoom: 14, embedded: true, freeOnly: retry > 0, onReady: map => { setFailed(false); pin = map.addPin({ position: { lat, lng: lon }, title, className: 'place-pin is-active', text: '1', box: 36, anchor: 'bottom', zIndex: 999 }); }, onError: () => setFailed(true) });
    });
    return () => { cancelled = true; pin?.remove(); dispose?.(); };
  }, [needed, lat, lon, retry, title]);
  return <section aria-label={ja ? 'スポットの地図' : '景点地图'} className="travel-local-map place-map-frame">
    <div ref={host} className="place-map" role="application" aria-label={ja ? '操作できる地図（英語）' : '可交互地图（英文）'} />
    <div className="place-map-wait"><MapPreview lang={lang} places={[{ title, latitude: lat, longitude: lon, current: true }]} action={<div className="place-map-activation">{!intent.requested || failed ? <button type="button" className="place-btn" onClick={event => { if (!canRequestMap(event)) return; intent.request(event); if (failed) { setFailed(false); setRetry(value => value + 1); } }}>{failed ? (ja ? '地図を再読み込み' : '重新加载地图') : (ja ? '地図で探索' : '在地图上探索')}</button> : <p role="status">{ja ? '地図を読み込み中…' : '正在加载地图…'}</p>}</div>} /></div>
  </section>;
}
