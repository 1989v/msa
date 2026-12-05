import { useEffect, useMemo, useRef, useState } from 'react';
import { MarkerClusterer } from '@googlemaps/markerclusterer';
import { loadGoogleMaps } from '../place/googleMaps';
import type { CafeNearbyBranch } from '../../api/rankingApi';

/** Uses PUBLIC branch positions only. User location is never a map prop or third-party parameter. */
export default function CafeNearbyMap({ stores, limited = false, status, selectedStoreKey, onSelect }: { stores: CafeNearbyBranch[]; limited?: boolean; status?: string; selectedStoreKey?: string; onSelect?: (store: CafeNearbyBranch) => void }) {
  const selectedKey = useRef(selectedStoreKey);
  const choose = useRef(onSelect);
  useEffect(() => { choose.current = onSelect; }, [onSelect]);
  const [recenter, setRecenter] = useState(0);
  const activeMap = useRef<{ select: (key?: string) => void } | null>(null);
  const host = useRef<HTMLDivElement>(null);
  const [readyKey, setReady] = useState('');
  const [failedKey, setFailed] = useState('');
  const signature = stores.map(store => `${store.storeKey}|${store.latitude}|${store.longitude}`).join(';');
  const ready = readyKey === signature && !!stores.length;
  const failed = failedKey === signature && !!stores.length;
  const pins = useMemo(() => {
    if (!stores.length) return [];
    const cos = Math.cos(stores.reduce((sum, store) => sum + store.latitude, 0) / stores.length * Math.PI / 180);
    const xs = stores.map(store => store.longitude * cos); const ys = stores.map(store => store.latitude);
    const xMin = Math.min(...xs); const xMax = Math.max(...xs); const yMin = Math.min(...ys); const yMax = Math.max(...ys);
    const scale = Math.max((xMax - xMin) / 312, (yMax - yMin) / 192, 0.00001);
    const overlaps = new Map<string, number>();
    return stores.map((store, index) => {
      const x = 180 + (xs[index] - (xMin + xMax) / 2) / scale;
      const y = 120 - (ys[index] - (yMin + yMax) / 2) / scale;
      const key = `${Math.round(x)},${Math.round(y)}`; const overlap = overlaps.get(key) ?? 0; overlaps.set(key, overlap + 1);
      const angle = overlap * 2.4; const offset = overlap ? Math.min(18, 9 + Math.sqrt(overlap) * 4) : 0;
      return { store, x: Math.max(30, Math.min(330, x + Math.cos(angle) * offset)), y: Math.max(30, Math.min(210, y + Math.sin(angle) * offset)), index };
    });
  }, [stores]);
  useEffect(() => {
    let cancelled = false; let cleanup = () => {};
    const authWindow = window as typeof window & { gm_authFailure?: () => void };
    const previousAuthFailure = authWindow.gm_authFailure;
    const authFailure = () => { if (!cancelled) { setFailed(signature); setReady(''); } previousAuthFailure?.(); };
    authWindow.gm_authFailure = authFailure;
    if (stores.length) void loadGoogleMaps().then(sdk => {
      if (cancelled || !host.current) return;
      const map = new sdk.Map(host.current, { center: { lat: stores[0].latitude, lng: stores[0].longitude }, zoom: 15, mapTypeControl: false, streetViewControl: false, fullscreenControl: false });
      const bounds = new sdk.LatLngBounds();
      const markers = stores.map((store, index) => { const position = { lat: store.latitude, lng: store.longitude }; bounds.extend(position); return new sdk.Marker({ position, title: `${index + 1}. ${store.displayName}`, optimized: false, label: { text: String(index + 1), fontSize: '12px' } }); });
      markers.forEach((marker, index) => marker.addListener('click', () => choose.current?.(stores[index])));
      activeMap.current = { select: key => { markers.forEach((marker, index) => { const selected = stores[index].storeKey === key; marker.setZIndex(selected ? 10000 : index); marker.setOpacity(!key || selected ? 1 : 0.65); if (selected) { map.panTo({ lat: stores[index].latitude, lng: stores[index].longitude }); if ((map.getZoom() ?? 15) < 17) map.setZoom(17); } }); } };
      const cluster = new MarkerClusterer({ map, markers, algorithmOptions: { maxZoom: 16 } });
      sdk.event.addListenerOnce(map, 'tilesloaded', () => { if (!cancelled) { setReady(signature); setFailed(''); } });
      if (stores.length > 1) map.fitBounds(bounds);
      if (!recenter) activeMap.current.select(selectedKey.current);
      cleanup = () => { activeMap.current = null; markers.forEach(marker => sdk.event.clearInstanceListeners(marker)); cluster.clearMarkers(); markers.forEach(marker => marker.setMap(null)); sdk.event.clearInstanceListeners(map); map.unbindAll(); };
    }).catch(() => { if (!cancelled) setFailed(signature); });
    return () => { cancelled = true; cleanup(); if (authWindow.gm_authFailure === authFailure) authWindow.gm_authFailure = previousAuthFailure; };
  }, [stores, signature, recenter]);
  useEffect(() => { selectedKey.current = selectedStoreKey; activeMap.current?.select(selectedStoreKey); }, [selectedStoreKey, readyKey]);
  const selectedStore = stores.find(store => store.storeKey === selectedStoreKey);
  return <section className="cafe-map-panel" aria-label="매장 위치 지도">
    {status && <p role="status">{status}</p>}
    <div className="cafe-map-toolbar"><span>번호를 선택하면 해당 지점 카드로 이동합니다.</span><button type="button" disabled={!stores.length} onClick={() => setRecenter(value => value + 1)}>매장 전체 다시 보기</button></div>
    {selectedStore && <p role="status" className="cafe-map-selection">선택: {stores.indexOf(selectedStore) + 1}. {selectedStore.displayName}</p>}
    <div className="cafe-coordinate-frame">
      {(!ready || failed) && <svg viewBox="0 0 360 240" role="group" aria-label="매장 좌표 위치도" className="cafe-coordinate-map"><text x="12" y="18" className="cafe-coordinate-north">N ↑</text>{pins.map(({ store, x, y, index }) => <g key={store.storeKey} role="button" tabIndex={0} aria-pressed={selectedStoreKey === store.storeKey} aria-label={`${index + 1}. ${store.displayName} 카드 보기`} onClick={() => choose.current?.(store)} onKeyDown={event => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); choose.current?.(store); } }} className={selectedStoreKey === store.storeKey ? "cafe-map-pin cafe-map-pin--selected" : "cafe-map-pin"}><title>{store.displayName} · {store.address}{store.supplementSource ? ` · ${store.supplementSource.label} · ${store.supplementSource.sourceAsOf}` : ''}</title><rect className="cafe-map-hit-area" x={x - 30} y={y - 30} width="60" height="60" /><circle cx={x} cy={y} r="11" /><text x={x} y={y + 4} textAnchor="middle">{index + 1}</text></g>)}</svg>}
      <div className={`cafe-nearby-map ${ready && !failed ? 'cafe-nearby-map--ready' : ''}`} ref={host} aria-hidden={!ready || failed} />
    </div>
    {(!ready || failed) && <p className="cafe-note">좌표 위치도 · 실제 도로 지도가 아닙니다.{failed ? ' 도로지도 연결 없이 공개 매장 좌표를 표시합니다.' : ''}</p>}
    {[...new Map(stores.filter(store => store.supplementSource).map(store => [store.supplementSource!.sourceId, store.supplementSource!])).values()].map(source => <p key={source.sourceId} className="cafe-note"><a href={source.url} target="_blank" rel="noopener noreferrer">{source.label} ↗</a> · 서울 보충 좌표 · 기준일 {source.sourceAsOf}{source.state !== 'CURRENT' && ' · 이전 확인자료 (갱신 지연)'}</p>)}
    <p className="cafe-note">{limited ? '후보 상한 내' : '반경 안 조건에 맞는'} 고유 지점 {stores.length}곳 · 브랜드 {new Set(stores.map(store => store.brandSlug)).size}개 · 페이지와 관계없이 표시합니다.</p>
  </section>;
}
