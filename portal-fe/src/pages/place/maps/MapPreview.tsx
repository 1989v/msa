import { useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { layers, pathsInViewport, requestsForViewport, readLocalCell, type LocalCell } from './localBasemap';
import { KOREA_COASTLINE } from '../koreaMapGeometry';
import { usePreviewFacilities } from './usePreviewFacilities';
import { previewLayout, worldPoint, type PreviewPlace } from './previewProjection';
export type { PreviewPlace } from './previewProjection';
export default function MapPreview({ places, lang, action, onSelect, showFacilities=true }: { places: PreviewPlace[]; lang: 'ko' | 'en' | 'ja' | 'zh-CN'; action?: ReactNode; onSelect?: (place: PreviewPlace) => void; showFacilities?:boolean }) {
  const t = (ko: string, en: string, ja: string, zh: string) => lang === 'ko' ? ko : lang === 'ja' ? ja : lang === 'zh-CN' ? zh : en;
  const svg = useRef<SVGSVGElement>(null);
  const [size, setSize] = useState({ width: 600, height: 365 });
  useEffect(() => {
    if (!svg.current || typeof ResizeObserver === 'undefined') return;
    const observer = new ResizeObserver(entries => { const rect = entries[0]?.contentRect; if (rect && rect.width > 0 && rect.height > 0) setSize({ width: rect.width, height: rect.height }); });
    observer.observe(svg.current); return () => observer.disconnect();
  }, []);
  const [picked, setPicked] = useState<string>();
  const identity = (p: PreviewPlace) => p.id ?? `${p.title}/${p.latitude}/${p.longitude}`;
  const currentKey = places.find(p => p.current);
  useEffect(() => setPicked(undefined), [currentKey?.id, currentKey?.title, currentKey?.latitude, currentKey?.longitude]);
  const selected = places.find(p => identity(p) === picked) ?? currentKey;
  const layout = previewLayout(places.map(p => ({ ...p, current: selected ? identity(p) === identity(selected) : false })), size.width, size.height);
  const anchorPlace = selected ?? layout.pins[0];
  const facilities = usePreviewFacilities(anchorPlace);
  const choose = (p: PreviewPlace) => { setPicked(identity(p)); onSelect?.(p); };
  const [facilityId, setFacilityId] = useState<string>();
  const placed: {x:number;y:number}[] = [];
  const facilityPins = facilities.rows.map((p, index, rows) => {
    const w = worldPoint(p.longitude!, p.latitude!);
    const x = (w.x-layout.left)*layout.tileSize, y = (w.y-layout.top)*layout.tileSize;
    const code = `${p.kind === 'parking' ? 'P' : 'W'}${rows.slice(0,index+1).filter(row=>row.kind===p.kind).length}`;
    const candidates = [[0,0],[0,-38],[38,0],[-38,0],[0,38],[38,-38],[-38,-38],[38,38],[-38,38],[0,-76],[76,0],[-76,0]];
    const positions = candidates.map(([dx,dy])=>({x:Math.max(24,Math.min(size.width-24,x+dx)),y:Math.max(32,Math.min(size.height-55,y+dy))}));
    const label = positions.find(candidate=>[...layout.pins,...placed].every(other=>Math.hypot(candidate.x-other.x,candidate.y-other.y)>=36)) ?? positions[0];
    placed.push(label);
    return {...p,x,y,lx:label.x,ly:label.y,code,title:p.title || t('이름 없는 화장실','Unnamed toilet','名称未登録のトイレ','未命名公厕')};
  });
  const host = useRef<HTMLDivElement>(null);
  const [cells, setCells] = useState<Record<string, LocalCell>>({});
  const [failed, setFailed] = useState(false);
  const [pageVisible, setPageVisible] = useState(document.visibilityState === 'visible');
  useEffect(() => { const update = () => setPageVisible(document.visibilityState === 'visible'); document.addEventListener('visibilitychange', update); return () => document.removeEventListener('visibilitychange', update); }, []);
  const [visible, setVisible] = useState(false);
  useEffect(() => {
    if (!host.current || typeof IntersectionObserver === 'undefined') return;
    const observer = new IntersectionObserver(entries => setVisible(entries.some(e => e.isIntersecting && e.intersectionRatio > 0)), { threshold: 0.01 });
    observer.observe(host.current); return () => observer.disconnect();
  }, []);
  const cellKey = requestsForViewport(layout).map(c => `${c.x}/${c.y}${c.suffix}`).join(',');
  useEffect(() => {
    if (!visible || !cellKey || !pageVisible) return;
    const controller = new AbortController(); setCells({});
    void Promise.all(cellKey.split(',').map(async key => {
      const [xText, yPart] = key.split('/'); const [yText, ...parts] = yPart.split('-'); const x = Number(xText), y = Number(yText); const suffix = parts.length ? `-${parts.join('-')}` : '';
      try { return { key: `${x}/${y}`, cell: await readLocalCell(x, y, controller.signal, suffix) }; } catch { return null; }
    })).then(results => {
      if (controller.signal.aborted) return;
      const combined: Record<string, LocalCell> = {};
      for (const result of results) {
        if (!result) continue;
        const cell = combined[result.key] ??= {};
        for (const layer of layers) if (result.cell[layer]) cell[layer] = [...(cell[layer] ?? []), ...result.cell[layer]!];
        if (result.cell.labels) cell.labels = [...(cell.labels ?? []), ...result.cell.labels];
      }
      setCells(combined); setFailed(results.some(result => !result));
    });
    return () => controller.abort();
  }, [visible, cellKey, pageVisible]);
  const renderedLayers = useMemo(() => layers.map(layer => ({ layer, cells: layout.cells.map(cell => ({ ...cell, path: pathsInViewport(cells[`${cell.x}/${cell.y}`]?.[layer] ?? [], { left: (layout.left - cell.x) * 4096, top: (layout.top - cell.y) * 4096, right: (layout.left - cell.x + size.width / layout.tileSize) * 4096, bottom: (layout.top - cell.y + size.height / layout.tileSize) * 4096 }) })) })), [cells, layout.left, layout.top, layout.tileSize, size.width, size.height]);
  const labels: { x: number; y: number; name: string }[] = [];
  for (const cell of layout.cells) for (const [cx, cy, name] of cells[`${cell.x}/${cell.y}`]?.labels ?? []) {
    const x = (cell.x - layout.left + cx / 4096) * layout.tileSize, y = (cell.y - layout.top + cy / 4096) * layout.tileSize;
    if (layout.pins.some(pin => pin.title === name) || x < Math.max(35, name.length * 5.5) || x > size.width - Math.max(35, name.length * 5.5) || (y < 75 && Math.abs(x - size.width / 2) < 100) || y < 20 || y > size.height - 45 || labels.length >= 12 || labels.some(label => Math.abs(label.x - x) < 85 && Math.abs(label.y - y) < 22) || layout.pins.some(pin => Math.hypot(pin.x - x, pin.y - y) < 35)) continue;
    labels.push({ x, y, name });
  }
  const anchor = layout.pins.find(p => p.current);
  return <div className="place-map-preview" ref={host}>
    <div className="place-map-preview-heading"><strong>{t('장소 위치 미리보기', 'Place location preview', 'スポットの位置', '景点位置预览')}</strong><span>{layout.national ? (t('대한민국', 'South Korea', '韓国', '韩国')) : (t('N ↑ 북쪽', 'N ↑ North', 'N ↑ 北', 'N ↑ 北'))}</span></div>
    <svg ref={svg} viewBox={`0 0 ${size.width} ${size.height}`} role="group" aria-label={t('장소 위치 미리보기', 'Place location preview', 'スポットの位置', '景点位置预览')}>
      {layout.national ? <path transform={`scale(${size.width / 600},${size.height / 365})`} className="place-map-preview-coast" d={KOREA_COASTLINE} /> : <g className="place-map-preview-basemap" aria-hidden="true">{renderedLayers.map(({ layer, cells: renderedCells }) => <g key={layer} className={`place-map-osm-${layer}`}>{renderedCells.map(cell => <path key={`${cell.x}/${cell.y}`} transform={`translate(${(cell.x - layout.left) * layout.tileSize},${(cell.y - layout.top) * layout.tileSize}) scale(${layout.tileSize / 4096})`} fillRule="evenodd" d={cell.path} />)}</g>)}{labels.map((label, i) => <text className="place-map-osm-label" key={i} x={label.x} y={label.y}>{label.name}</text>)}</g>}

      {!layout.national && facilityPins.map(p => <g key={p.id} role="button" tabIndex={0} aria-label={`${p.code}. ${p.title}`} aria-pressed={facilityId===p.id} onClick={()=>setFacilityId(p.id)} onKeyDown={e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();setFacilityId(p.id);}}} className={`place-map-preview-pin is-facility ${facilityId===p.id?'is-current':''}`}>
        <path className="place-map-facility-leader" d={`M${p.x},${p.y}L${p.lx},${p.ly}`} /><circle className="place-map-facility-coordinate" cx={p.x} cy={p.y} r="3" />
        <circle cx={p.lx} cy={p.ly} r={facilityId===p.id?17:14}/><text x={p.lx} y={p.ly} textAnchor="middle" dy="4">{p.code}</text>
      </g>)}
      {layout.pins.map((p, i) => <g key={identity(p)} role="button" tabIndex={0} aria-label={p.title} aria-pressed={!!p.current} onClick={() => choose(p)} onKeyDown={event => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); choose(p); } }} className={p.current ? 'place-map-preview-pin is-current' : 'place-map-preview-pin'} transform={`translate(${p.x},${p.y})`}><title>{`${i + 1}. ${p.title}`}</title>{p.current && <circle className="place-map-preview-halo" r="19" />}<circle r="11" /><text textAnchor="middle" dy="4">{i + 1}</text>{facilityPins.length === 0 && (p.current || i === 0) && <text className="place-map-preview-selected-label" textAnchor="middle" y="-25">{`${i + 1}. ${p.title.length > 22 ? `${p.title.slice(0, 22)}…` : p.title}`}</text>}</g>)}
      {!layout.national && <g className="place-map-preview-scale" transform={`translate(20,${size.height - 30})`}><path d={`M0,-5V0H${layout.scaleWidth}V-5`} /><text y="20">{layout.scaleKm < 1 ? `${layout.scaleKm * 1000} m` : `${layout.scaleKm} km`}</text></g>}
    </svg>
    {action}
    {!layout.national && failed && !Object.keys(cells).length && <p className="place-map-preview-note">{t('주변 지도를 불러오지 못했습니다. 장소 위치를 표시합니다.', 'Surrounding map unavailable. Place locations are shown.', '周辺地図を読み込めません。スポットの位置を表示します。', '无法加载周边地图。已显示景点位置。')}</p>}
    <div className="place-map-preview-source"><a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">© OpenStreetMap contributors</a> · <a href="/place-osm/README.txt" target="_blank" rel="noreferrer">ODbL · {t('출처', 'Source', '出典', '来源')}</a></div>
    {layout.pins.length > 0 && <ol className={`place-map-preview-legend ${layout.pins.length === 1 ? 'is-single' : ''}`}>{layout.pins.map((p, i) => <li key={identity(p)}><button type="button" aria-pressed={!!p.current} onClick={() => choose(p)}><span>{`${i + 1}. ${p.title}`}{p.current && <em>{t('선택한 장소', 'Selected place', '選択中のスポット', '所选景点')}</em>}{!layout.national && anchor && !p.current && <small>{Math.round(Math.hypot((p.longitude - anchor.longitude) * 111320 * Math.cos(p.latitude * Math.PI / 180), (p.latitude - anchor.latitude) * 111320))} m</small>}</span></button></li>)}</ol>}
    {showFacilities && anchorPlace && !layout.national && <div className="place-map-facilities">
      <div className="place-map-facility-toggles">{(['parking', 'toilet'] as const).map(kind => <button type="button" key={kind} aria-pressed={facilities.enabled[kind]} onClick={() => { setFacilityId(undefined); facilities.toggle(kind); }}>{kind === 'parking' ? t('주변 주차장', 'Nearby parking', '周辺の駐車場', '附近停车场') : t('주변 화장실', 'Nearby toilets', '周辺のトイレ', '附近公厕')}</button>)}</div>
      {facilities.loading && <p role="status">{t('주변 시설을 불러오는 중…', 'Loading facilities…', '施設を読み込み中…', '正在加载设施…')}</p>}
      {facilities.error && <p role="alert">{t('시설 정보를 불러오지 못했습니다. 버튼을 껐다 켜면 다시 조회합니다.', 'Could not load facilities. Toggle off and on to retry.', '施設を読み込めません。ボタンをオフにして再度お試しください。', '无法加载设施。请关闭后重新开启以重试。')}</p>}
      {!facilities.loading && !facilities.error && (facilities.enabled.parking || facilities.enabled.toilet) && !facilities.rows.length && <p>{t('1km 안에 등록된 시설 자료가 없습니다.', 'No facility records within 1 km.', '1km以内の施設資料がありません。', '1公里内暂无设施资料。')}</p>}
      {facilities.rows.length > 0 && <><ul>{facilityPins.map(p => <li key={p.id}><button type="button" aria-pressed={facilityId === p.id} onClick={() => setFacilityId(p.id)}>{p.code} · {p.title} · {Math.round(p.distance)} m</button></li>)}</ul><p>{t('직선거리 기준 · 운영 여부와 입구, 접근성은 미확인입니다.', 'Straight-line distance · operation, entrances and accessibility unverified.', '直線距離 · 運営状況・入口・バリアフリーは未確認です。', '直线距离 · 运营、入口及无障碍情况未经确认。')} <a href="/place-visit/manifest.json">{t('주차 자료', 'Parking source', '駐車資料', '停车资料')}</a></p></>}
    </div>}
    <p className="place-map-preview-note">{!layout.national && anchor ? (t('선택한 장소에서 직선거리 · 일부 장소 표시', 'Straight-line distance from selected place · some places shown', '選択中のスポットからの直線距離 · 一部のスポットを表示', '距所选景点的直线距离 · 显示部分景点')) : (t('위치 참고용 · 일부 장소 표시', 'Location reference · some places shown', '位置の目安 · 一部のスポットを表示', '位置参考 · 显示部分景点'))}</p>
  </div>;
}
