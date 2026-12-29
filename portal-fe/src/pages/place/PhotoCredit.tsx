import type { PlaceLang } from '../../api/placeApi';
import type { GalleryImage } from './placeView';
import { photoLicense, PHOTO_LICENSES } from './photoRights';
import './PhotoCredit.css';

/** Attribution follows the currently selected image in both gallery and dialog. */
export default function PhotoCredit({ image, lang, viewer = false }: {
  image: GalleryImage; lang: PlaceLang; viewer?: boolean;
}) {
  const code = photoLicense(image.rights);
  const license = code ? PHOTO_LICENSES[code] : undefined;
  const kto = image.rights?.source === 'kto';
  const conflict = (image.rights?.codes.length ?? 0) > 1;
  return <div className="place-photo-credit" data-viewer={viewer || undefined}>
    {image.name && <span className="place-photo-credit-caption">{image.name}</span>}
    <span>{kto ? <a href={image.url} target="_blank" rel="noopener noreferrer">
      {lang === 'ko' ? '사진 출처: 한국관광공사 TourAPI' : 'Photo: Korea Tourism Organization TourAPI'}
    </a> : (lang === 'ko' ? '사진 출처 미확인' : 'Photo source unconfirmed')}</span>
    <span>{license ? <a href={license.url} target="_blank" rel="noopener noreferrer">{license[lang]}</a>
      : (lang === 'ko' ? (conflict ? '이용 조건 확인이 필요합니다' : '이용 조건 미확인')
        : (conflict ? 'Usage terms require confirmation' : 'Usage terms unconfirmed'))}</span>
  </div>;
}
