import { useEffect, useMemo, useRef, useState } from 'react';
import { MarkerClusterer } from '@googlemaps/markerclusterer';
import { loadGoogleMaps } from '../place/googleMaps';
import type { CafeNearbyBranch } from '../../api/rankingApi';

/** Uses PUBLIC branch positions only. User location is never a map prop or third-party parameter. */
export default function CafeNearbyMap({ stores, limited = false, status, selectedStoreKey, onSelect, onRecenter, showContext = true, visible = true }: { visible?: boolean; showContext?: boolean; stores: CafeNearbyBranch[]; limited?: boolean; status?: string; selectedStoreKey?: string; onSelect?: (store: CafeNearbyBranch) => void; onRecenter?: () => void }) {
  const selectedKey = useRef(selectedStoreKey);
  const choose = useRef(onSelect);
  useEffect(() => { choose.current = onSelect; }, [onSelect]);
  type Maps = Awaited<ReturnType<typeof loadGoogleMaps>>;
  type MapRuntime = { sdk: Maps; map: InstanceType<Maps['Map']>; cluster: MarkerClusterer; records: Map<string, { marker: InstanceType<Maps['Marker']>; store: CafeNearbyBranch }>; physicalSignature: string; clusterSignature: string };
  const runtime = useRef<MapRuntime | null>(null);
  const sdkPromise = useRef<ReturnType<typeof loadGoogleMaps> | null>(null);
  const currentSignature = useRef('');
  const resetMap = useRef<() => void>(() => {});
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
    const authWindow = window as typeof window & { gm_authFailure?: () => void };
    const previous = authWindow.gm_authFailure;
    const failed = () => { setFailed(currentSignature.current); setReady(''); previous?.(); };
    authWindow.gm_authFailure = failed;
    return () => {
      const live = runtime.current;
      if (live) { live.cluster.clearMarkers(); live.records.forEach(({ marker }) => { live.sdk.event.clearInstanceListeners(marker); marker.setMap(null); }); live.sdk.event.clearInstanceListeners(live.map); live.map.unbindAll(); runtime.current = null; }
      activeMap.current = null;
      if (authWindow.gm_authFailure === failed) authWindow.gm_authFailure = previous;
    };
  }, []);
  useEffect(() => {
    let cancelled = false;
    currentSignature.current = signature;
    // Pending searches hide the canvas through ready=false but retain public markers.
    // Reordering or a temporary empty result must not construct another billable map.
    if (!stores.length || !visible && !runtime.current) return;
    sdkPromise.current ??= loadGoogleMaps();
    void sdkPromise.current.then(sdk => {
      if (cancelled || !host.current) return;
      const created = !runtime.current;
      if (!runtime.current) {
        const map = new sdk.Map(host.current, { center: { lat: stores[0].latitude, lng: stores[0].longitude }, zoom: 15, mapTypeControl: false, streetViewControl: false, fullscreenControl: false });
        runtime.current = { sdk, map, cluster: new MarkerClusterer({ map, algorithmOptions: { maxZoom: 16 } }), records: new Map(), physicalSignature: '', clusterSignature: '' };
      }
      const live = runtime.current;
      const physicalSignature = stores.map(store => `${store.storeKey}|${store.latitude}|${store.longitude}`).sort().join(';');
      const changed = live.physicalSignature !== physicalSignature;
      const keys = new Set(stores.map(store => store.storeKey));
      for (const [key, record] of live.records) if (!keys.has(key)) { sdk.event.clearInstanceListeners(record.marker); record.marker.setMap(null); live.records.delete(key); }
      stores.forEach((store, index) => {
        let record = live.records.get(store.storeKey);
        if (!record) {
          record = { store, marker: new sdk.Marker({ position: { lat: store.latitude, lng: store.longitude }, title: `${index + 1}. ${store.displayName}`, optimized: false, label: { text: String(index + 1), fontSize: '12px' } }) };
          live.records.set(store.storeKey, record);
          const current = record;
          record.marker.addListener('click', () => choose.current?.(current.store));
        } else {
          if (record.store.latitude !== store.latitude || record.store.longitude !== store.longitude) record.marker.setPosition({ lat: store.latitude, lng: store.longitude });
          record.store = store;
          record.marker.setTitle(`${index + 1}. ${store.displayName}`);
          record.marker.setLabel({ text: String(index + 1), fontSize: '12px' });
        }
      });
      const fit = () => {
        const bounds = new sdk.LatLngBounds();
        live.records.forEach(({ store }) => bounds.extend({ lat: store.latitude, lng: store.longitude }));
        if (live.records.size > 1) live.map.fitBounds(bounds);
        else { const store = live.records.values().next().value?.store; if (store) { live.map.panTo({ lat: store.latitude, lng: store.longitude }); live.map.setZoom(15); } }
      };
      resetMap.current = fit;
      const select = (key?: string, move = true) => {
        const selected = key ? live.records.get(key) : undefined;
        // Cluster renderers own their members' visibility. Keep the real selected
        // marker outside that ownership so even co-located branches stay clickable.
        const clusterSignature = `${physicalSignature}::${selected?.store.storeKey ?? ''}`;
        if (live.clusterSignature !== clusterSignature) {
          live.cluster.clearMarkers(true);
          live.cluster.addMarkers([...live.records.values()].filter(record => record !== selected).map(record => record.marker), true);
          live.cluster.render();
          live.clusterSignature = clusterSignature;
        }
        live.records.forEach(({ marker, store }, index) => {
          const active = store.storeKey === selected?.store.storeKey;
          marker.setZIndex(active ? (sdk.Marker.MAX_ZINDEX ?? 1000000) + live.records.size + 1 : index);
          marker.setOpacity(!selected || active ? 1 : 0.65);
          if (active) {
            marker.setMap(live.map);
            if (move) {
              live.map.panTo({ lat: store.latitude, lng: store.longitude });
              if ((live.map.getZoom() ?? 15) < 17) live.map.setZoom(17);
            }
          }
        });
      };
      activeMap.current = { select };
      if (changed) {
        live.physicalSignature = physicalSignature;
        // An asynchronous fitBounds must not overwrite a card's selected target.
        if (!live.records.has(selectedKey.current ?? '') && visible) fit();
      }
      select(selectedKey.current, created || changed);
      if (created) sdk.event.addListenerOnce(live.map, 'tilesloaded', () => {
        if (selectedKey.current) activeMap.current?.select(selectedKey.current);
        setReady(currentSignature.current); setFailed('');
      });
      else { setReady(signature); setFailed(''); }
    }).catch(() => { if (!cancelled) setFailed(signature); });
    return () => { cancelled = true; };
  }, [stores, signature, visible]);
  useEffect(() => {
    if (!visible || !runtime.current) return;
    const frame = requestAnimationFrame(() => {
      const live = runtime.current;
      if (!live) return;
      live.sdk.event.trigger?.(live.map, 'resize');
      if (selectedKey.current) activeMap.current?.select(selectedKey.current);
      else resetMap.current();
    });
    return () => cancelAnimationFrame(frame);
  }, [visible]);
  useEffect(() => { selectedKey.current = selectedStoreKey; activeMap.current?.select(selectedStoreKey); }, [selectedStoreKey]);
  const selectedStore = stores.find(store => store.storeKey === selectedStoreKey);
  return <section className="cafe-map-panel" aria-label="매장 위치 지도">
    {status && <p role="status">{status}</p>}

    {selectedStore && <p role="status" className="cafe-map-selection">선택: {stores.indexOf(selectedStore) + 1}. {selectedStore.displayName}</p>}
    <div className="cafe-coordinate-frame"><button className="cafe-map-recenter" type="button" aria-label="매장 전체 다시 보기" disabled={!stores.length} onClick={() => { resetMap.current(); onRecenter?.(); }}>◎</button>
      {(!ready || failed) && <svg viewBox="0 0 360 240" role="group" aria-label="매장 좌표 위치도" className="cafe-coordinate-map"><text x="12" y="18" className="cafe-coordinate-north">N ↑</text>{pins.map(({ store, x, y, index }) => <g key={store.storeKey} role="button" tabIndex={0} aria-pressed={selectedStoreKey === store.storeKey} aria-label={`${index + 1}. ${store.displayName} 카드 보기`} onClick={() => choose.current?.(store)} onKeyDown={event => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); choose.current?.(store); } }} className={selectedStoreKey === store.storeKey ? "cafe-map-pin cafe-map-pin--selected" : "cafe-map-pin"}><title>{store.displayName} · {store.address}{store.supplementSource ? ` · ${store.supplementSource.label} · ${store.supplementSource.sourceAsOf}` : ''}</title><rect className="cafe-map-hit-area" x={x - 30} y={y - 30} width="60" height="60" /><circle cx={x} cy={y} r="11" /><text x={x} y={y + 4} textAnchor="middle">{index + 1}</text></g>)}</svg>}
      <div className={`cafe-nearby-map ${ready && !failed ? 'cafe-nearby-map--ready' : ''}`} ref={host} aria-hidden={!ready || failed} />
    </div>
    {(!ready || failed) && <p className="cafe-map-fallback-label">좌표 위치도 · 실제 도로 지도가 아닙니다.</p>}
    {showContext && <details className="cafe-map-context"><summary>지도 안내 · 자료 출처</summary><p>번호를 선택하면 해당 지점 카드로 이동합니다.</p>
    {[...new Map(stores.filter(store => store.supplementSource).map(store => [store.supplementSource!.sourceId, store.supplementSource!])).values()].map(source => <p key={source.sourceId} className="cafe-note"><a href={source.url} target="_blank" rel="noopener noreferrer">{source.label} ↗</a> · 서울 보충 좌표 · 기준일 {source.sourceAsOf}{source.state !== 'CURRENT' && ' · 이전 확인자료 (갱신 지연)'}</p>)}
    <p className="cafe-note">{limited ? '후보 상한 내' : '반경 안 조건에 맞는'} 고유 지점 {stores.length}곳 · 브랜드 {new Set(stores.map(store => store.brandSlug)).size}개 · 페이지와 관계없이 표시합니다.</p>
    </details>}
  </section>;
}
