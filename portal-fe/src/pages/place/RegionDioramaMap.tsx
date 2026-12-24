import { useCallback, useId, useState } from 'react';
import { Search, X } from 'lucide-react';
import type { PlaceLang } from '../../api/placeApi';
import KhSheet from '../../components/shell/KhSheet';
import { GYEONGJU_DIORAMA } from './gyeongjuCatalogue';
import { GYEONGJU_MAP_POINT, KOREA_COASTLINE, KOREA_MAP_VIEWBOX, projectKoreaPoint } from './koreaMapGeometry';
import './RegionDioramaMap.css';

const JEJU_POINT = projectKoreaPoint(126.53, 33.4);
const JEJU_HREF = '/dioramas/jeju/index.html';
const COPY = {
  ko: {
    heading: '지역별 3D 관광지도',
    intro: '경주 유적과 제주 풍경을 입체 지도로 둘러보세요.',
    hint: '지도에서 경주나 제주를 누르면 미리보기가 열립니다.',
    map: '대한민국 입체 지도. 경주와 제주에서 3D 관광지도를 볼 수 있습니다.',
    city: '경주', seoul: '서울', busan: '부산', jeju: '제주',
    preview: '경주 3D 관광지도 미리보기',
    scene: '경주 첨성대',
    image: '첨성대와 주변 산책길을 재현한 3D 모형',
    disclaimer: '실제 모습과 다를 수 있는 해석 모형입니다.',
    launch: '경주 3D 관광지도 열기', close: '미리보기 닫기',
  },
  en: {
    heading: 'Regional 3D tourism maps',
    intro: 'Explore Gyeongju’s heritage and Jeju’s landscapes in 3D.',
    hint: 'Select Gyeongju or Jeju on the map for a preview.',
    map: 'Dimensional map of South Korea. Gyeongju and Jeju have 3D tourism maps.',
    city: 'Gyeongju', seoul: 'Seoul', busan: 'Busan', jeju: 'Jeju',
    preview: 'Preview Gyeongju 3D tourism map',
    scene: 'Cheomseongdae, Gyeongju',
    image: '3D model of Cheomseongdae Observatory and the surrounding walking path',
    disclaimer: 'Interpretive model; it may differ from the actual site.',
    launch: 'Open Gyeongju 3D tourism map (Korean)', close: 'Close preview',
  },
};

const JEJU_COPY = {
  ko:{preview:'제주 3D 관광지도 미리보기',scene:'제주항과 해안 도시',image:'제주항과 해안 도시를 위에서 바라본 입체 풍경',launch:'제주 3D 관광지도 열기'},
  en:{preview:'Preview Jeju 3D tourism map',scene:'Jeju Port and coastal city',image:'Aerial 3D view of Jeju Port and the coastal city',launch:'Open Jeju 3D tourism map (Korean)'},
};
export default function RegionDioramaMap({ lang }: { lang: PlaceLang }) {
  const copy = COPY[lang];
  const id = useId();
  const [hovered, setHovered] = useState<string | null>(null);
  const [focused, setFocused] = useState<string | null>(null);
  const [open, setOpen] = useState<string | null>(null);
  const close = useCallback(() => setOpen(null), []);
  const preview = hovered || focused;
  const selected=open||preview;
  const destination=selected==='jeju'?{...copy,...JEJU_COPY[lang]}:copy;
  const image=selected==='jeju'?'/images/place/jeju-port.jpg':'/images/place/gyeongju-cheomseongdae.webp';
  const href=selected==='jeju'?JEJU_HREF:GYEONGJU_DIORAMA;
  const { width, height } = KOREA_MAP_VIEWBOX;

  return (
    <section className="place-diorama-directory" aria-labelledby={`${id}-heading`}>
      <div className="place-diorama-directory-copy">
        <h2 id={`${id}-heading`}>{copy.heading}</h2>
        <p>{copy.intro}</p>
        <p className="place-diorama-map-hint">{copy.hint}</p>
      </div>
      <div className="place-diorama-map-wrap">
        <div className="place-diorama-map-stage">
          <svg className="place-diorama-korea" viewBox={`0 0 ${width} ${height}`} role="img" aria-label={copy.map}>
            <defs>
              <path id={`${id}-land`} d={KOREA_COASTLINE} />
              <clipPath id={`${id}-clip`}><use href={`#${id}-land`} /></clipPath>
            </defs>
            {/* Repeated projected coastlines form the exposed cut edge. Relief
                lines are illustrative, not measured elevation or boundaries. */}
            <use href={`#${id}-land`} className="place-diorama-land-shadow" transform="translate(0 20)" />
            <use href={`#${id}-land`} className="place-diorama-land-base" transform="translate(0 13)" />
            <use href={`#${id}-land`} className="place-diorama-land-edge" transform="translate(0 7)" />
            <use href={`#${id}-land`} className="place-diorama-land-top" />
            <g clipPath={`url(#${id}-clip)`} className="place-diorama-relief">
              <path d="M302 28C359 62 362 96 383 124S419 177 394 215L366 246C381 193 356 172 351 145S333 83 279 65Z" />
              <path d="M322 28C373 69 367 91 391 123S430 175 407 214L390 227C406 188 383 167 377 144S352 75 304 54Z" />
              <path d="M342 34C385 77 378 96 401 128S432 165 419 190C416 158 393 142 386 118S359 67 333 52Z" />
            </g>
            <g className="place-diorama-map-labels">
              {([
                [126.978, 37.566, copy.seoul],
                [129.075, 35.18, copy.busan],
              ] as const).map(([lon, lat, label]) => {
                const point = projectKoreaPoint(lon, lat);
                return <text key={lon} x={point.x} y={point.y + 25}>{label}</text>;
              })}
            </g>
          </svg>
          {[{id:'gyeongju',point:GYEONGJU_MAP_POINT,label:copy.city,preview:copy.preview},{id:'jeju',point:JEJU_POINT,label:copy.jeju,preview:JEJU_COPY[lang].preview}].map(city=>(
          <button key={city.id} type="button" className={`place-diorama-map-hotspot place-diorama-map-hotspot--${city.id}`}
            style={{left:`${city.point.x/width*100}%`,top:`${city.point.y/height*100}%`}}
            aria-label={city.preview} aria-haspopup="dialog"
            onMouseEnter={()=>setHovered(city.id)} onMouseLeave={()=>setHovered(null)}
            onFocus={()=>setFocused(city.id)} onBlur={()=>setFocused(null)} onClick={()=>setOpen(city.id)}>
            <span className="place-diorama-map-pin" aria-hidden="true"/>
            <span className="place-diorama-map-pin-label" aria-hidden="true">{city.label}<Search size={14}/></span>
          </button>))}
          {preview && !open && (
            <div className="place-diorama-map-peek" aria-hidden="true">
              <img src={image} alt="" width={240} height={196} />
              <span>{destination.scene}</span>
            </div>
          )}
        </div>
        <a className="place-diorama-map-source" href="https://www.naturalearthdata.com/about/terms-of-use/" target="_blank" rel="noreferrer">Natural Earth</a>
      </div>
      {open && (
        <KhSheet label={destination.preview} onClose={close} className="kh-sheet--dialog place-diorama-preview-modal">
          <button type="button" className="place-diorama-preview-close" aria-label={copy.close} onClick={close}><X size={20} /></button>
          <img className="place-diorama-preview-image" src={image} alt={destination.image} width={selected==='jeju'?1440:720} height={selected==='jeju'?900:589} />
          <h3>{destination.scene}</h3>
          <p>{copy.disclaimer}</p>
          <a className="place-btn primary place-diorama-preview-launch" href={href}>{destination.launch}<span aria-hidden="true"> →</span></a>
        </KhSheet>
      )}
    </section>
  );
}
