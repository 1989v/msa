import { useEffect, useMemo, useRef, useState } from 'react';
import { createPinClusterer, mountPlaceMap, type MapPin, type PlaceMap } from '../place/placeMap';
import { mapsEnabled as placeMapEnabled } from '../place/maps/mapGate';
import { canRequestMap, useMapIntent, useMapNeeded } from '../place/maps/useMapNeeded';
import type { CafeNearbyBranch } from '../../api/rankingApi';

/** Uses PUBLIC branch positions only. User location is never a map prop or third-party parameter. */
export default function CafeNearbyMap({ stores, limited = false, status, selectedStoreKey, onSelect, onRecenter, showContext = true, visible = true }: { visible?: boolean; showContext?: boolean; stores: CafeNearbyBranch[]; limited?: boolean; status?: string; selectedStoreKey?: string; onSelect?: (store: CafeNearbyBranch) => void; onRecenter?: () => void }) {
  const selectedKey = useRef(selectedStoreKey);
  const choose = useRef(onSelect);
  useEffect(() => { choose.current = onSelect; }, [onSelect]);
  const live = useRef<{ map: PlaceMap; cluster: ReturnType<typeof createPinClusterer>; records: Map<string, { pin: MapPin; store: CafeNearbyBranch }>; positions: string } | null>(null);
  const storesRef = useRef(stores);
  useEffect(() => { storesRef.current = stores; }, [stores]);
  const host = useRef<HTMLDivElement>(null);
  const [mapReady, setMapReady] = useState(false);
  const [failed, setFailed] = useState(() => !placeMapEnabled());
  // 매장이 있고 화면에 처음 보일 때 한 번 부른다. 다시 숨기거나 결과가 잠시 비어도 만든 지도를 계속 쓴다.
  const retryFree = useRef(false);
  const mapIntent = useMapIntent();
  const mapNeeded = useMapNeeded(host, !failed && visible && stores.length > 0, mapIntent.requested);
  const ready = mapReady && !!stores.length;
  const pins = useMemo(() => {
    if (!stores.length) return [];
    const cos = Math.cos(stores.reduce((sum, store) => sum + store.latitude, 0) / stores.length * Math.PI / 180);
    const xs = stores.map(store => store.longitude * cos); const ys = stores.map(store => store.latitude);
    const xMin = Math.min(...xs); const xMax = Math.max(...xs); const yMin = Math.min(...ys); const yMax = Math.max(...ys);
    const scale = Math.max((xMax - xMin) / 312, (yMax - yMin) / 192, 0.00001);
    const points = stores.map((store, index) => ({ store, index, x: 180 + (xs[index] - (xMin + xMax) / 2) / scale, y: 120 - (ys[index] - (yMin + yMax) / 2) / scale }));
    // 가까운 매장끼리 번호를 가리지 않도록 원이 닿는 쌍을 서로 반대쪽으로 조금씩 민다. 위치도는 방향과 대략의 거리만 보여 준다.
    const apart = 23;
    for (let round = 0; round < 60; round++) {
      let moved = false;
      for (let i = 0; i < points.length; i++) for (let j = i + 1; j < points.length; j++) {
        const a = points[i], b = points[j];
        const gap = Math.hypot(b.x - a.x, b.y - a.y);
        if (gap >= apart) continue;
        // 같은 자리에 있으면 밀 방향이 없어 순번으로 정한다.
        const [ux, uy] = gap < 0.01 ? [Math.cos((i + j) * 2.4), Math.sin((i + j) * 2.4)] : [(b.x - a.x) / gap, (b.y - a.y) / gap];
        const push = (apart - gap) / 2;
        a.x -= ux * push; a.y -= uy * push; b.x += ux * push; b.y += uy * push;
        moved = true;
      }
      for (const point of points) { point.x = Math.max(30, Math.min(330, point.x)); point.y = Math.max(30, Math.min(210, point.y)); }
      if (!moved) break;
    }
    return points;
  }, [stores]);
  useEffect(() => {
    const first = storesRef.current[0];
    if (!mapNeeded || failed || !host.current || !first) return;
    const dispose = mountPlaceMap(host.current, {
      legacyProvider: true, lang: 'ko', center: { lat: first.latitude, lng: first.longitude }, zoom: 15, embedded: true,
      freeOnly: retryFree.current,
      onReady: map => {
        const cluster = createPinClusterer(map, {
          maxZoom: 16,
          title: count => `매장 ${count}곳`,
          onClick: members => map.fit(members.map(member => member.position), 48, 17),
        });
        live.current = { map, cluster, records: new Map(), positions: '' };
        setMapReady(true);
      },
      onError: () => { setMapReady(false); setFailed(true); },
    });
    return () => { live.current?.cluster.destroy(); live.current = null; dispose(); setMapReady(false); };
  }, [mapNeeded, failed]);
  const fitAll = () => live.current?.map.fit(storesRef.current.map(store => ({ lat: store.latitude, lng: store.longitude })), 40, 15);
  /** 고른 매장은 묶음에서 빼서 늘 보이게 하고, 나머지는 흐리게 한다. */
  const highlight = (key: string | undefined, move: boolean) => {
    const current = live.current;
    if (!current) return;
    const selected = key ? current.records.get(key) : undefined;
    current.records.forEach(({ pin }, storeKey) => {
      const active = storeKey === selected?.store.storeKey;
      pin.setClassName(`place-pin--dot${active ? ' is-active' : selected ? ' is-faded' : ''}`);
      pin.setZIndex(active ? 999 : 1);
    });
    current.cluster.set([...current.records].map(([id, { pin, store }]) => ({ id, pin, position: { lat: store.latitude, lng: store.longitude } })), selected?.store.storeKey ?? null);
    if (selected && move) {
      const position = { lat: selected.store.latitude, lng: selected.store.longitude };
      if (current.map.zoom() < 17) current.map.setView(position, 17);
      else current.map.moveTo(position, true);
    }
  };
  useEffect(() => {
    const current = live.current;
    if (!current || !stores.length) return;
    const keys = new Set(stores.map(store => store.storeKey));
    for (const [key, record] of current.records) if (!keys.has(key)) { record.pin.remove(); current.records.delete(key); }
    stores.forEach((store, index) => {
      const position = { lat: store.latitude, lng: store.longitude };
      const record = current.records.get(store.storeKey);
      if (record) { record.store = store; record.pin.setText(String(index + 1)); record.pin.setPosition(position); return; }
      const added: { pin: MapPin; store: CafeNearbyBranch } = {
        store,
        pin: current.map.addPin({ position, title: store.displayName, text: String(index + 1), className: 'place-pin--dot', onClick: () => choose.current?.(added.store) }),
      };
      current.records.set(store.storeKey, added);
    });
    const positions = stores.map(store => `${store.storeKey}|${store.latitude}|${store.longitude}`).sort().join(';');
    const changed = current.positions !== positions;
    current.positions = positions;
    const chosen = selectedKey.current && current.records.has(selectedKey.current);
    highlight(selectedKey.current, changed);
    if (changed && !chosen) fitAll();
  }, [stores, mapReady]);
  useEffect(() => {
    if (!visible || !live.current) return;
    // 숨겼다 다시 보이면 지도가 새 크기를 받은 다음 프레임에 맞춘다
    let frame = requestAnimationFrame(() => {
      frame = requestAnimationFrame(() => { if (selectedKey.current) highlight(selectedKey.current, true); else fitAll(); });
    });
    return () => cancelAnimationFrame(frame);
  }, [visible]);
  useEffect(() => { selectedKey.current = selectedStoreKey; highlight(selectedStoreKey, true); }, [selectedStoreKey]);
  const selectedStore = stores.find(store => store.storeKey === selectedStoreKey);
  return <section className="cafe-map-panel" aria-label="매장 위치 지도">
    {!mapIntent.requested && !failed && <button type="button" onClick={mapIntent.request}>지도 보기</button>}
    {failed && <button type="button" onClick={event => { if (!canRequestMap(event)) return; retryFree.current = true; setFailed(false); }}>지도 다시 불러오기</button>}
    {status && <p role="status">{status}</p>}

    {selectedStore && <p role="status" className="cafe-map-selection">선택: {stores.indexOf(selectedStore) + 1}. {selectedStore.displayName}</p>}
    <div className="cafe-coordinate-frame"><button className="cafe-map-recenter" type="button" aria-label="매장 전체 다시 보기" disabled={!stores.length} onClick={() => { fitAll(); onRecenter?.(); }}>◎</button>
      {(!ready || failed) && <svg viewBox="0 0 360 240" role="group" aria-label="매장 좌표 위치도" className="cafe-coordinate-map"><text x="12" y="18" className="cafe-coordinate-north">N ↑</text>{/* 넓은 터치 영역을 번호보다 먼저 그린다. 뒤에 그리면 옆 매장의 영역이 번호를 덮어 다른 매장이 선택된다. */}{pins.map(({ store, x, y }) => <rect key={store.storeKey} aria-hidden="true" className="cafe-map-hit-area" x={x - 30} y={y - 30} width="60" height="60" onClick={() => choose.current?.(store)} />)}{pins.map(({ store, x, y, index }) => <g key={store.storeKey} role="button" tabIndex={0} aria-pressed={selectedStoreKey === store.storeKey} aria-label={`${index + 1}. ${store.displayName} 카드 보기`} onClick={() => choose.current?.(store)} onKeyDown={event => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); choose.current?.(store); } }} className={selectedStoreKey === store.storeKey ? "cafe-map-pin cafe-map-pin--selected" : "cafe-map-pin"}><title>{store.displayName} · {store.address}{store.supplementSource ? ` · ${store.supplementSource.label} · ${store.supplementSource.sourceAsOf}` : ''}</title><circle cx={x} cy={y} r="11" /><text x={x} y={y + 4} textAnchor="middle">{index + 1}</text></g>)}</svg>}
      <div className={`cafe-nearby-map ${ready && !failed ? 'cafe-nearby-map--ready' : ''}`} ref={host} aria-hidden={!ready || failed} />
    </div>
    {(!ready || failed) && <p className="cafe-map-fallback-label">좌표 위치도 · 실제 도로 지도가 아닙니다.</p>}
    {showContext && <details className="cafe-map-context"><summary>지도 안내 · 자료 출처</summary><p>번호를 선택하면 해당 지점 카드로 이동합니다.</p>
    {[...new Map(stores.filter(store => store.supplementSource).map(store => [store.supplementSource!.sourceId, store.supplementSource!])).values()].map(source => <p key={source.sourceId} className="cafe-note"><a href={source.url} target="_blank" rel="noopener noreferrer">{source.label} ↗</a> · 서울 보충 좌표 · 기준일 {source.sourceAsOf}{source.state !== 'CURRENT' && ' · 이전 확인자료 (갱신 지연)'}</p>)}
    <p className="cafe-note">{limited ? '일부만 표시한' : '반경 안 조건에 맞는'} 고유 지점 {stores.length}곳 · 브랜드 {new Set(stores.map(store => store.brandSlug)).size}개 · 페이지와 관계없이 표시합니다.</p>
    </details>}
  </section>;
}
