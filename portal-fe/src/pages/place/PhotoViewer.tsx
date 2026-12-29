import PhotoCredit from './PhotoCredit';
import { useEffect, useRef, useState } from 'react';
import type { PlaceLang } from '../../api/placeApi';
import type { GalleryImage } from './placeView';

const UI = {
  ko: { label: '사진 크게 보기', prev: '이전 사진', next: '다음 사진', close: '닫기', photo: '사진', empty: '등록된 사진이 없습니다', failed: '사진을 불러오지 못했습니다' },
  en: { label: 'Photo viewer', prev: 'Previous photo', next: 'Next photo', close: 'Close', photo: 'photo', empty: 'No photos available', failed: 'Unable to load this photo' },
} as const;

/**
 * 관광지 사진 크게 보기 — 상세의 큰 사진을 누르면 연다.
 * 좌우 버튼과 방향키(←/→)로 넘기고(끝에서 처음으로 돈다), Esc·닫기·바깥 클릭으로 닫는다.
 * 넘긴 장은 상세의 큰 사진에도 그대로 남는다 — 번호를 상세와 같이 쓴다.
 */
export default function PhotoViewer({
  images,
  index,
  onIndex,
  onClose,
  title,
  lang,
}: {
  images: GalleryImage[];
  index: number;
  onIndex: (index: number) => void;
  onClose: () => void;
  title: string;
  lang: PlaceLang;
}) {
  const L = UI[lang];
  const closeRef = useRef<HTMLButtonElement | null>(null);
  const dialogRef = useRef<HTMLDivElement | null>(null);
  const [failedUrls, setFailedUrls] = useState<Set<string>>(() => new Set());
  const safeIndex = Number.isInteger(index) && index >= 0 && index < images.length ? index : 0;
  const many = images.length > 1;
  const go = (step: number) => onIndex((safeIndex + step + images.length) % images.length);

  useEffect(() => {
    // 연 버튼으로 초점을 돌려줘야 키보드 사용자가 제자리로 돌아온다
    const opener = document.activeElement as HTMLElement | null;
    closeRef.current?.focus();
    const overflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    return () => {
      document.body.style.overflow = overflow;
      if (opener?.isConnected) opener.focus();
    };
  }, []);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Tab') {
        const buttons = dialogRef.current?.querySelectorAll<HTMLElement>('button:not(:disabled), a[href]');
        if (!buttons?.length) return;
        const first = buttons[0];
        const last = buttons[buttons.length - 1];
        if (e.shiftKey && (document.activeElement === first || !dialogRef.current?.contains(document.activeElement))) {
          last.focus();
        } else if (!e.shiftKey && (document.activeElement === last || !dialogRef.current?.contains(document.activeElement))) {
          first.focus();
        } else return;
      } else if (e.key === 'Escape') onClose();
      else if (many && e.key === 'ArrowLeft') onIndex((safeIndex - 1 + images.length) % images.length);
      else if (many && e.key === 'ArrowRight') onIndex((safeIndex + 1) % images.length);
      else return;
      e.preventDefault();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [safeIndex, images.length, many, onClose, onIndex]);

  const image = images[safeIndex];
  return (
    <div
      ref={dialogRef}
      className="place-photo-viewer"
      role="dialog"
      aria-modal="true"
      aria-label={L.label}
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <button ref={closeRef} type="button" className="place-photo-viewer-close" aria-label={L.close} onClick={onClose}>
        ×
      </button>
      {image?.url && !failedUrls.has(image.url) ? (
        <img key={image.url} className="place-photo-viewer-img" src={image.url}
          alt={image.name || `${title} ${L.photo}`}
          onError={() => setFailedUrls((urls) => new Set(urls).add(image.url))} />
      ) : (
        <p role="status" style={{ color: 'var(--kh-hanji)', textAlign: 'center' }}>{image ? L.failed : L.empty}</p>
      )}
      {many && (
        <>
          <button type="button" className="place-photo-viewer-nav" data-dir="prev" aria-label={L.prev} onClick={() => go(-1)}>
            ‹
          </button>
          <button type="button" className="place-photo-viewer-nav" data-dir="next" aria-label={L.next} onClick={() => go(1)}>
            ›
          </button>
        </>
      )}
      {many && <span className="place-photo-viewer-count" role="status" aria-live="polite" aria-atomic="true"
        aria-label={lang === 'ko' ? `전체 ${images.length}장 중 ${safeIndex + 1}번째 사진` : `Photo ${safeIndex + 1} of ${images.length}`}>
        {safeIndex + 1} / {images.length}
      </span>}
      {image && <PhotoCredit image={image} lang={lang} viewer />}
    </div>
  );
}
