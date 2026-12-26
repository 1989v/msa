import { useState } from 'react';
import { Link } from 'react-router-dom';
import Footer from '../../components/Footer';
import { useHeritageSurface } from '../../hooks/useHeritageSurface';
import { GUIDE_INDEX_META, guidePath, guideUrl, placePath } from '../../seo/copy.mjs';
import { useSeo } from '../../seo/useSeo';
import NotFoundPage from '../NotFoundPage';
import { GUIDES } from './guides';
import './PlacePage.css';
import './GuidePage.css';
import './GuideIndexPage.css';

const SAVED_KEY = 'travel-guide-favorites-v1';
function readSaved(): string[] {
  try {
    const value: unknown = JSON.parse(localStorage.getItem(SAVED_KEY) ?? '[]');
    return Array.isArray(value) ? value.filter((slug): slug is string => typeof slug === 'string') : [];
  } catch { return []; }
}

/** 편집 페이지 목록 `/guides` — published 만. 0장이면 없는 주소다(nginx 도 파일이 없어 404) */
export default function GuideIndexPage() {
  const listed = Object.values(GUIDES)
    .filter((g) => g.status === 'published')
    .sort((a, b) => a.slug.localeCompare(b.slug));
  if (listed.length === 0) return <NotFoundPage />;
  return <GuideIndex listed={listed} />;
}

function GuideIndex({ listed }: { listed: ReadonlyArray<(typeof GUIDES)[string]> }) {
  useHeritageSurface();
  useSeo({ title: GUIDE_INDEX_META.title, description: GUIDE_INDEX_META.description, canonical: guideUrl(), lang: 'ko' });
  const [query, setQuery] = useState('');
  const [saved, setSaved] = useState<string[]>(readSaved);
  const [savedOnly, setSavedOnly] = useState(false);
  const [storageNotice, setStorageNotice] = useState('');
  const words = query.trim().toLocaleLowerCase('ko').split(/\s+/).filter(Boolean);
  const visible = listed.filter((g) => (!savedOnly || saved.includes(g.slug)) &&
    words.every((word) => `${g.title} ${g.description}`.toLocaleLowerCase('ko').includes(word)));
  function toggleSaved(slug: string) {
    const next = saved.includes(slug) ? saved.filter((item) => item !== slug) : [...saved, slug];
    setSaved(next);
    try {
      localStorage.setItem(SAVED_KEY, JSON.stringify(next));
      setStorageNotice('');
    } catch {
      setStorageNotice('찜은 이 페이지를 떠나기 전까지만 유지됩니다.');
    }
  }
  function reset() { setQuery(''); setSavedOnly(false); }
  return (
    <div className="place-page guide-index-page">
      <header className="place-header">
        <nav aria-label="탐색 경로" className="place-region-crumbs">
          <Link className="place-btn" to={placePath('ko')}>
            한국 관광지 탐색
          </Link>
        </nav>
      </header>
      <main className="guide-main">
        <div className="guide-index-intro">
          <p className="guide-index-eyebrow">여행 준비</p>
          <h1 className="place-detail-title">{GUIDE_INDEX_META.heading}</h1>
          <p>여행지와 방문 팁을 찾아보고, 다시 읽고 싶은 가이드는 찜해 두세요.</p>
        </div>
        <section className="guide-index-tools" aria-label="가이드 찾기">
          <label htmlFor="guide-search">가이드 검색</label>
          <input id="guide-search" type="search" value={query} onChange={(event) => setQuery(event.target.value)}
            placeholder="여행지나 궁금한 내용을 입력하세요" aria-describedby="guide-search-help" />
          <p id="guide-search-help">제목과 소개에서 찾습니다.</p>
          <div className="guide-index-filters">
            <button type="button" aria-pressed={savedOnly} onClick={() => setSavedOnly(!savedOnly)}>찜한 가이드만</button>
            {(query || savedOnly) && <button type="button" onClick={reset}>검색·필터 초기화</button>}
          </div>
          {!storageNotice && <p className="guide-index-storage">찜한 가이드는 이 브라우저에서 다시 볼 수 있습니다.</p>}
          {storageNotice && <p role="status">{storageNotice}</p>}
        </section>
        <p role="status" aria-live="polite" aria-atomic="true">가이드 {visible.length}개</p>
        {visible.length === 0 ? (
          <div className="guide-index-empty">
            <h2>{savedOnly && !query.trim() ? '찜한 가이드가 없습니다' : '조건에 맞는 가이드가 없습니다'}</h2>
            <p>검색어를 바꾸거나 필터를 초기화해 보세요.</p>
            <button type="button" onClick={reset}>전체 가이드 보기</button>
          </div>
        ) : (
          <ul className="guide-index-cards">
            {visible.map((g) => (
              <li className="guide-index-card" key={g.slug}>
                <article>
                  <div className="guide-index-meta">
                    <span>관광지 {g.attractionIds.length}곳</span>
                    {g.reviewedAt && <span>검토 <time dateTime={g.reviewedAt}>{g.reviewedAt}</time></span>}
                  </div>
                  <h2><Link to={guidePath(g.slug)}>{g.title}</Link></h2>
                  <p>{g.description}</p>
                  <button type="button" aria-label={`${g.title} 찜`} aria-pressed={saved.includes(g.slug)}
                    onClick={() => toggleSaved(g.slug)}>{saved.includes(g.slug) ? '찜 해제' : '찜하기'}</button>
                </article>
              </li>
            ))}
          </ul>
        )}
      </main>
      <Footer lang="ko" />
    </div>
  );
}
