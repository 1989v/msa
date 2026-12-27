import type { AttractionAccess as Access, PlaceLang } from '../../api/placeApi';
import { ACCESS_COPY, accessView } from './accessLines';
import './AttractionAccess.css';

const HEADING = {
  ko: '가까운 역·정류장 (직선거리)',
  en: 'Nearby stations and stops (straight-line distance)',
} as const;

/**
 * 상세 「가까운 역·정류장」 — 행동 줄(길찾기) 바로 아래. 미리 계산한 역·정류장과 직선거리를 한 줄에 하나씩 낸다.
 * 거리가 직선거리라는 말은 제목에 한 번 쓴다. 보일 것이 없으면 절을 그리지 않는다.
 */
export default function AttractionAccess({
  access,
  lang,
  sectionId,
}: {
  access: Access | null | undefined;
  lang: PlaceLang;
  /** 절 이동 줄의 대상 id — 주면 포커스를 받을 수 있게(tabIndex -1) 한다 */
  sectionId?: string;
}) {
  const view = accessView(access, lang);
  if (!view) return null;
  const C = ACCESS_COPY[lang];
  // 줄이 없으면(note null) 거리도 기준일도 없다
  const asOf = view.note?.slice(C.note.length).replace(/^ · /, '');
  return (
    <section
      className="place-access"
      aria-label={C.title}
      data-place-section="access"
      {...(sectionId ? { id: sectionId, tabIndex: -1 } : {})}
    >
      <h2 className="place-access-title">{view.note ? HEADING[lang] : C.title}</h2>
      <ul className="place-access-list">
        {view.items.map((item, index) => {
          const separator = ` · ${C.distance} `;
          const at = item.lastIndexOf(separator);
          return (
            <li key={`${index}-${item}`} className="place-access-row">
              {at < 0 ? item : <>
                <span className="place-access-name">{item.slice(0, at)}</span>{' '}
                <span className="place-access-distance">{item.slice(at + separator.length)}</span>
              </>}
            </li>
          );
        })}
      </ul>
      <p className="place-access-note">{[asOf, view.source].filter(Boolean).join(' · ')}</p>
    </section>
  );
}
