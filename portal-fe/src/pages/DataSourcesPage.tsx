import { useRef, useState } from 'react';
import GNB from '../components/GNB';
import Footer from '../components/Footer';
import { PORTAL_PAGES, portalUrl } from '../seo/copy.mjs';
import { DATA_SOURCES, DATA_SOURCE_NOTICES } from '../seo/dataSources.mjs';
import { useSeo } from '../seo/useSeo';
import { useHeritageSurface } from '../hooks/useHeritageSurface';
import { useReveal } from '../hooks/useReveal';
import './PrivacyPage.css';
import './DataSourcesFinder.css';

/**
 * 데이터 출처 — 사이트가 쓰는 외부 데이터의 원천과 라이선스.
 *
 * 목록은 `seo/dataSources.mjs` 상수 하나에서 온다(원본은 원천 대장 §1). 프리렌더도 같은 상수를
 * 쓴다. 모든 호스트에서 같은 주소(apex `/data-sources`)를 가리킨다 — 방침과 같은 이유.
 */
export default function DataSourcesPage() {
  useHeritageSurface();
  const reveal = useReveal();
  const [query, setQuery] = useState('');
  const searchInput = useRef<HTMLInputElement>(null);
  const terms = query.trim().toLowerCase().split(/\s+/).filter(Boolean);
  const searching = terms.length > 0;
  const matchingRows = new Set(DATA_SOURCES.filter((row) => {
    const text = [row.data, row.source, row.license, row.note].join(' ').toLowerCase();
    return searching && terms.every((term) => text.includes(term));
  }));
  const orderedRows = searching
    ? [...DATA_SOURCES.filter((row) => matchingRows.has(row)), ...DATA_SOURCES.filter((row) => !matchingRows.has(row))]
    : DATA_SOURCES;
  const meta = PORTAL_PAGES['/data-sources'];
  useSeo({ title: meta.title, description: meta.description, canonical: portalUrl('/data-sources') });

  return (
    <>
      <GNB items={[{ label: '홈', href: '/' }]} />
      <div className="privacy-page data-sources-page">
        <div className="privacy-inner">
          <header className="privacy-header kh-stagger" ref={reveal}>
            <h1 className="privacy-title kh-seep">데이터 출처</h1>
          </header>

          <article className="privacy-body">
            <section className="privacy-section">
              <p>
                관광정보·날씨·대기질·지역 이름 등은 아래 원천에서 받아 값을 고치지 않고 보여 줍니다.
                원천의 값이 바뀌면 다음 수집 때 함께 바뀝니다.
              </p>
              <div className="data-sources-finder" role="search" aria-label="데이터 출처 찾기">
                <label className="data-sources-finder__label" htmlFor="data-sources-query">출처·라이선스 검색</label>
                <div className="data-sources-finder__controls">
                  <input
                    ref={searchInput}
                    id="data-sources-query"
                    className="kh-field"
                    type="search"
                    value={query}
                    onChange={(event) => setQuery(event.target.value)}
                    placeholder="예: GeoNames CC BY"
                    aria-describedby="data-sources-search-help data-sources-search-status"
                  />
                  <button
                    className="kh-button kh-button-ghost data-sources-finder__clear"
                    type="button"
                    disabled={!query}
                    onClick={() => {
                      setQuery('');
                      searchInput.current?.focus();
                    }}
                  >
                    검색어 지우기
                  </button>
                </div>
                <p id="data-sources-search-help" className="data-sources-finder__help">
                  데이터, 원천, 라이선스, 비고에서 찾습니다. 여러 단어를 띄어 쓰면 모두 포함한 출처를 먼저 보여 줍니다.
                </p>
                <p id="data-sources-search-status" className="data-sources-finder__status" role="status" aria-atomic="true">
                  {!searching
                    ? `전체 ${DATA_SOURCES.length}개 출처를 표시합니다.`
                    : matchingRows.size > 0
                      ? `일치하는 출처 ${matchingRows.size}개를 먼저 표시합니다. 전체 ${DATA_SOURCES.length}개 출처를 모두 볼 수 있습니다.`
                      : `일치하는 출처가 없습니다. 검색어를 바꿔 보세요. 전체 ${DATA_SOURCES.length}개 출처는 아래에 표시합니다.`}
                </p>
              </div>
              <table className="kh-table privacy-table" aria-label="데이터 출처 목록">
                <thead>
                  <tr>
                    <th scope="col">데이터</th>
                    <th scope="col">원천</th>
                    <th scope="col">라이선스</th>
                    <th scope="col">비고</th>
                  </tr>
                </thead>
                <tbody>
                  {orderedRows.map((row) => (
                    <tr key={row.data} className={matchingRows.has(row) ? 'data-sources-finder__match' : undefined}>
                      <td>
                        {row.data}
                        {matchingRows.has(row) && <span className="data-sources-finder__badge">검색 일치</span>}
                      </td>
                      <td>{row.source}</td>
                      <td>{row.license}</td>
                      <td>{row.note}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </section>

            <section className="privacy-section">
              <h2>라이선스 고지</h2>
              <ul>
                {DATA_SOURCE_NOTICES.map((notice) => (
                  <li key={notice.text}>
                    {notice.text}
                    {notice.href && (
                      <>
                        {' '}
                        <a href={notice.href} target="_blank" rel="noopener noreferrer">
                          {notice.label}
                        </a>
                      </>
                    )}
                  </li>
                ))}
              </ul>
              <p className="privacy-note">
                운영 주체는 <a href="/about">사이트 소개</a>, 정정 요청은 <a href="/contact">연락처</a>에 있습니다.
              </p>
            </section>
          </article>
        </div>
        <Footer />
      </div>
    </>
  );
}
