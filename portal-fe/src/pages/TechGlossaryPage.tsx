import { useId, useRef, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import {
  PORTAL_ORIGIN,
  TECH_CATEGORY_KO,
  breadcrumbJsonLd,
  definedTermSetJsonLd,
  techCategoryFromSlug,
  techGlossaryMeta,
  techGlossaryPath,
} from '../seo/copy.mjs';
import { useSeo } from '../seo/useSeo';
import { fetchConcepts, type Concept } from '../api/searchApi';
import NotFoundPage from './NotFoundPage';
import './TechGlossaryPage.css';
import './TechGlossaryInstantFind.css';

function CategoryTerms({ items }: { items: Concept[] }) {
  const [query, setQuery] = useState('');
  const input = useRef<HTMLInputElement>(null);
  const id = useId();
  const needle = query.trim().toLocaleLowerCase();
  const matches = items.filter((c) =>
    [c.name, ...(c.synonyms ?? []), c.description].some((value) =>
      value.toLocaleLowerCase().includes(needle),
    ),
  );
  const clear = () => {
    setQuery('');
    input.current?.focus();
  };

  return (
    <>
      <div className="glossary-instant-find">
        <label htmlFor={id}>이 분야에서 찾기</label>
        <div className="glossary-instant-find-controls">
          <input
            ref={input}
            id={id}
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            aria-describedby={`${id}-hint`}
            aria-controls={`${id}-terms`}
          />
          {query && <button type="button" onClick={clear}>검색어 지우기</button>}
        </div>
        <p id={`${id}-hint`}>용어명, 동의어, 풀이로 찾을 수 있습니다.</p>
        <p role="status" aria-live="polite" aria-atomic="true">
          {needle ? `검색 결과 ${matches.length}개 / 전체 ${items.length}개` : `전체 ${items.length}개`}
        </p>
        {matches.length === 0 && (
          <p>검색 결과가 없습니다. 다른 검색어를 입력하거나 검색어를 지워 주세요.</p>
        )}
      </div>
      <dl id={`${id}-terms`} className="glossary-terms">
        {matches.map((c) => (
          <div key={c.conceptId} id={c.conceptId} className="glossary-row">
            <dt>
              {c.name}
              {c.synonyms?.length ? <span className="glossary-alt">{c.synonyms.join(', ')}</span> : null}
            </dt>
            <dd>{c.description}</dd>
          </div>
        ))}
      </dl>
    </>
  );
}

/**
 * 분류별 용어집 — `/tech/data-structure` 같은 주소.
 *
 * 개념 하나에 URL 하나를 주지 않는다. 162개 중 풀이 중앙값이 29자라(2026-09-10 실측)
 * 개념당 한 장이면 제목 + 한 문장짜리 페이지가 162장 생기고, 이 사이트는 이미 같은 이유로
 * 광고 심사에서 사이트 전체가 반려된 적이 있다 (ADR-0062 §8). 분류로 묶으면 한 장이
 * 8~20개 용어를 들고 있어 그 자체로 읽힌다.
 */
export default function TechGlossaryPage() {
  const { category: slug = '' } = useParams();
  // 슬러그 판정은 copy.mjs 가 한다 — 모르는 슬러그면 null 이고 그때는 404 다
  const category: string | null = techCategoryFromSlug(slug);
  const labels: Record<string, string> = TECH_CATEGORY_KO;

  const { data: concepts, isError } = useQuery({
    queryKey: ['concepts', 'all'],
    queryFn: fetchConcepts,
    staleTime: 30 * 60_000,
    enabled: category != null,
  });

  const items = (concepts ?? [])
    .filter((c) => c.category === category)
    .sort((a, b) => a.name.localeCompare(b.name, 'ko'));

  // 데이터가 오기 전에는 메타를 건드리지 않는다 — 프리렌더가 심어 둔 정확한 값이 이긴다
  const meta = category && items.length > 0 ? techGlossaryMeta(category, items) : null;
  useSeo(
    meta
      ? {
          ...meta,
          // 프리렌더와 **같은 구성**이어야 한다 — 하이드레이션이 그쪽을 갈아끼우므로
          // 여기서 빠뜨리면 정적 HTML 에 있던 breadcrumb 이 렌더 후 사라진다.
          jsonLd: [
            definedTermSetJsonLd(category!, items),
            breadcrumbJsonLd('ko', [
              { name: 'IT 개념 사전', url: `${PORTAL_ORIGIN}/tech` },
              { name: meta.heading, url: meta.canonical },
            ]),
          ],
        }
      : { title: '' },
  );

  // 없는 분류 주소는 없는 페이지다 — 빈 용어집을 200 으로 그리지 않는다
  if (!category) return <NotFoundPage />;

  const others = Object.keys(labels).filter((c) => c !== category);

  return (
    <div className="glossary">
      <nav className="glossary-crumb">
        <Link to="/tech">IT 개념 사전</Link>
      </nav>
      <h1 className="glossary-title">{labels[category]} 용어집</h1>
      <p className="glossary-lede">
        {items.length > 0
          ? `${labels[category]} 분야의 개념 ${items.length}개.`
          : isError
            ? '개념을 불러오지 못했습니다.'
            : concepts
              ? '이 분류에는 아직 개념이 없습니다.'
              : '개념을 불러오는 중…'}
      </p>

      {items.length > 0 ? <CategoryTerms key={category} items={items} /> : <dl className="glossary-terms" />}

      <h2 className="glossary-more">다른 분류</h2>
      <ul className="glossary-nav">
        {others.map((c) => (
          <li key={c}>
            <Link to={techGlossaryPath(c)}>{labels[c]}</Link>
          </li>
        ))}
      </ul>
    </div>
  );
}

export type { Concept };
