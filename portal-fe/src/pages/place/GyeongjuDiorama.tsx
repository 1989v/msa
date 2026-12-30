import { TourAttractionEntry, TourEntryIcon } from './tour3d/TourEntry';
import { matchingSite } from './tour3d/catalogue';
import type { Attraction, PlaceLang } from '../../api/placeApi';
import { GYEONGJU_DIORAMA, gyeongjuExhibit } from './gyeongjuCatalogue';
import { galleryImages } from './placeView';
import './GyeongjuDiorama.css';

// Ordinary document links intentionally keep the large offline viewers out of
// the SPA bundle/network until the visitor chooses to open one.
export function GyeongjuRegionDiorama({ lang }: { lang: PlaceLang }) {
  return (
    <aside
      className="place-diorama"
      aria-label={lang === 'en' ? 'Gyeongju in 3D' : '경주 3D 지도'}
    >
      <a className="place-diorama-link" href={GYEONGJU_DIORAMA}>
        {lang === 'en' ? 'Open Gyeongju 3D map (Korean)' : '경주 3D 지도 열기'}
      </a>
      <p>
        {lang === 'en'
          ? 'Explore heritage sites and their 3D exhibits. Interpretive models may differ from the actual sites.'
          : '경주 유적의 위치와 3D 전시를 둘러보세요. 모형은 실제 모습과 다를 수 있습니다.'}
      </p>
    </aside>
  );
}

export function AttractionDiorama({
  attraction,
  lang,
  compact = false,
  showHint = false,
}: {
  attraction: Attraction;
  lang: PlaceLang;
  compact?: boolean;
  showHint?: boolean;
}) {
  const exhibit = gyeongjuExhibit(attraction);
  if (!exhibit || (compact && matchingSite(attraction)))
    return matchingSite(attraction) ? (
      <div
        className={`place-tour-actions${compact ? ' place-tour-actions-compact' : ''}`}
      >
        <TourAttractionEntry attraction={attraction} lang={lang} />
        {compact && showHint && (matchingSite(attraction)?.points.length ?? 0)>1 && <small className="place-tour-count">{lang==='en'?`${matchingSite(attraction)!.points.length} places · suggested guide order`:`해설 ${matchingSite(attraction)!.points.length}곳 · 추천 순서로 보기`}</small>}
      </div>
    ) : null;
  return (
    <div
      className={`place-tour-actions${compact ? ' place-tour-actions-compact' : ''}`}
    >
      {!compact &&
        galleryImages(attraction.imagesRaw, attraction.imageUrl).length ===
          0 && (
          <p>
            {lang === 'en'
              ? 'No photo is available.'
              : '등록된 사진이 없습니다.'}
          </p>
        )}
      <a
        className="place-diorama-link place-tour-action"
        href={exhibit.href}
        aria-label={
          lang === 'en'
            ? `${attraction.title}: View 3D exhibit (Korean)`
            : `${attraction.title} 3D 전시 보기`
        }
      >
        <span className="place-tour-action-label">
          <TourEntryIcon />
          <span>{lang === 'en' ? '3D exhibit' : '3D 전시'}</span>
        </span>
      </a>
      {!compact && <TourAttractionEntry attraction={attraction} lang={lang} />}
      {!compact && (
        <p>
          {lang === 'en'
            ? 'Interpretive model; it may differ from the actual site.'
            : '실제 모습과 다를 수 있는 해석 모형입니다.'}
        </p>
      )}
    </div>
  );
}
