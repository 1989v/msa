import { useState } from 'react';
import type { AttractionAccess as Access, PlaceLang } from '../../api/placeApi';
import { ACCESS_COPY, accessView } from './accessLines';
import './AttractionAccess.css';
import './AttractionAccessStops.css';

/**
 * 상세 「가까운 역·정류장」 — 행동 줄(지도·길찾기) 바로 아래. 첫 행동은 구글 지도 대중교통 길찾기,
 * 그 아래 미리 계산한 역·정류장과 직선거리. 보일 것이 없으면 절을 그리지 않는다.
 */
export default function AttractionAccess({
  access,
  lang,
  directionsHref,
  onDirectionsClick,
  sectionId,
}: {
  access: Access | null | undefined;
  lang: PlaceLang;
  directionsHref: string;
  onDirectionsClick?: () => void;
  /** 절 이동 줄의 대상 id — 주면 포커스를 받을 수 있게(tabIndex -1) 한다 */
  sectionId?: string;
}) {
  const [copyResult, setCopyResult] = useState<{ text: string; ok: boolean } | null>(null);
  const view = accessView(access, lang);
  if (!view) return null;
  const C = ACCESS_COPY[lang];
  const copyText = [C.title, ...view.items, view.note, view.source].filter(Boolean).join('\n');
  const hasStops = view.note !== null;
  const feedback = copyResult?.text === copyText
    ? copyResult.ok
      ? (lang === 'ko' ? '역·정류장 목록을 복사했습니다' : 'Station and stop list copied')
      : (lang === 'ko' ? '복사하지 못했습니다. 목록을 선택해 복사해 주세요' : 'Could not copy. Select the list and copy it manually')
    : '';
  async function copyStops() {
    setCopyResult(null);
    try {
      await navigator.clipboard.writeText(copyText);
      setCopyResult({ text: copyText, ok: true });
    } catch {
      setCopyResult({ text: copyText, ok: false });
    }
  }
  return (
    <section
      className="place-access"
      aria-label={C.title}
      data-place-section="access"
      {...(sectionId ? { id: sectionId, tabIndex: -1 } : {})}
    >
      <h2 className="place-access-title">{C.title}</h2>
      <div className="place-access-stops-actions">
        <a className="place-btn" href={directionsHref} target="_blank" rel="noreferrer" onClick={onDirectionsClick}>
          {C.directions}
        </a>
        {hasStops && (
          <button type="button" className="place-btn" onClick={copyStops}>
            {lang === 'ko' ? '역·정류장 목록 복사' : 'Copy station and stop list'}
          </button>
        )}
      </div>
      {hasStops && <p className="place-access-note" role="status" aria-live="polite" aria-atomic="true">{feedback}</p>}
      <ul className="place-access-list">
        {view.items.map((item, index) => {
          const separator = item.lastIndexOf(` · ${C.distance} `);
          return (
            <li key={`${index}-${item}`} className="place-access-stops-row">
              {separator < 0 ? item : <>
                <span className="place-access-stops-name">{item.slice(0, separator)}</span>
                <span className="place-access-stops-distance">{item.slice(separator)}</span>
              </>}
            </li>
          );
        })}
      </ul>
      {view.note && <p className="place-access-note">{view.note}</p>}
      <p className="place-access-note">{view.source}</p>
    </section>
  );
}
