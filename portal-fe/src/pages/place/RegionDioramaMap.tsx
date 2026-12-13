import { useCallback, useId, useState } from 'react';
import { Search, X } from 'lucide-react';
import type { PlaceLang } from '../../api/placeApi';
import KhSheet from '../../components/shell/KhSheet';
import { GYEONGJU_DIORAMA } from './gyeongjuCatalogue';
import { GYEONGJU_MAP_POINT, KOREA_COASTLINE, KOREA_MAP_VIEWBOX, projectKoreaPoint } from './koreaMapGeometry';
import './RegionDioramaMap.css';

const PREVIEW_IMAGE = '/images/place/gyeongju-cheomseongdae.webp';
const COPY = {
  ko: {
    heading: '지역별 3D 관광지도',
    intro: '경주 유적을 입체 모형으로 둘러보세요.',
    hint: '지도에서 경주를 누르면 미리보기가 열립니다.',
    map: '대한민국 입체 지도. 동남쪽 경주에서 3D 관광지도를 볼 수 있습니다.',
    city: '경주', seoul: '서울', busan: '부산', jeju: '제주',
    preview: '경주 3D 관광지도 미리보기',
    scene: '경주 첨성대',
    image: '첨성대와 주변 산책길을 재현한 3D 모형',
    disclaimer: '실제 모습과 다를 수 있는 해석 모형입니다.',
    launch: '경주 3D 관광지도 열기', close: '미리보기 닫기',
  },
  en: {
    heading: 'Regional 3D tourism maps',
    intro: 'Explore Gyeongju’s heritage sites in miniature.',
    hint: 'Select Gyeongju on the map for a preview.',
    map: 'Dimensional map of South Korea. Gyeongju in the southeast has a 3D tourism map.',
    city: 'Gyeongju', seoul: 'Seoul', busan: 'Busan', jeju: 'Jeju',
    preview: 'Preview Gyeongju 3D tourism map',
    scene: 'Cheomseongdae, Gyeongju',
    image: '3D model of Cheomseongdae Observatory and the surrounding walking path',
    disclaimer: 'Interpretive model; it may differ from the actual site.',
    launch: 'Open Gyeongju 3D tourism map (Korean)', close: 'Close preview',
  },
};

export default function RegionDioramaMap({ lang }: { lang: PlaceLang }) {
  const copy = COPY[lang];
  const id = useId();
  const [hovered, setHovered] = useState(false);
  const [focused, setFocused] = useState(false);
  const [open, setOpen] = useState(false);
  const close = useCallback(() => setOpen(false), []);
  const preview = hovered || focused;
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
                [126.53, 33.4, copy.jeju],
              ] as const).map(([lon, lat, label]) => {
                const point = projectKoreaPoint(lon, lat);
                return <text key={lon} x={point.x} y={point.y + 25}>{label}</text>;
              })}
            </g>
          </svg>
          <button
            type="button"
            className="place-diorama-map-hotspot"
            style={{ left: `${GYEONGJU_MAP_POINT.x / width * 100}%`, top: `${GYEONGJU_MAP_POINT.y / height * 100}%` }}
            aria-label={copy.preview}
            aria-haspopup="dialog"
            onMouseEnter={() => setHovered(true)}
            onMouseLeave={() => setHovered(false)}
            onFocus={() => setFocused(true)}
            onBlur={() => setFocused(false)}
            onClick={() => setOpen(true)}
          >
            <span className="place-diorama-map-pin" aria-hidden="true" />
            <span className="place-diorama-map-pin-label" aria-hidden="true">{copy.city}<Search size={14} /></span>
          </button>
          {preview && !open && (
            <div className="place-diorama-map-peek" aria-hidden="true">
              <img src={PREVIEW_IMAGE} alt="" width={240} height={196} />
              <span>{copy.scene}</span>
            </div>
          )}
        </div>
        <a className="place-diorama-map-source" href="https://www.naturalearthdata.com/about/terms-of-use/" target="_blank" rel="noreferrer">Natural Earth</a>
      </div>
      {open && (
        <KhSheet label={copy.preview} onClose={close} className="kh-sheet--dialog place-diorama-preview-modal">
          <button type="button" className="place-diorama-preview-close" aria-label={copy.close} onClick={close}><X size={20} /></button>
          <img className="place-diorama-preview-image" src={PREVIEW_IMAGE} alt={copy.image} width={720} height={589} />
          <h3>{copy.scene}</h3>
          <p>{copy.disclaimer}</p>
          <a className="place-btn primary place-diorama-preview-launch" href={GYEONGJU_DIORAMA}>{copy.launch}<span aria-hidden="true"> →</span></a>
        </KhSheet>
      )}
    </section>
  );
}
