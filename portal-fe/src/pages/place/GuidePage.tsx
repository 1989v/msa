import { memo, useEffect, useRef, useState, type MouseEvent } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link, useParams } from 'react-router-dom';
import { fetchAttraction } from '../../api/placeApi';
import Footer from '../../components/Footer';
import { useHeritageSurface } from '../../hooks/useHeritageSurface';
import {
  GUIDE_DRAFT_BAND,
  GUIDE_INDEX_META,
  attractionPath,
  guideCard,
  guideCardAsOf,
  guideMeta,
  guidePath,
  guideUrl,
  kstDate,
  placePath,
} from '../../seo/copy.mjs';
import { useSeo } from '../../seo/useSeo';
import NotFoundPage from '../NotFoundPage';
import { GUIDES, type Guide } from './guides';
import './PlacePage.css';
import './GuidePage.css';

/**
 * 편집 페이지 `/guides/{slug}` — 레포 원본(src/content/guides)을 빌드 때 구운 JSON 의 `parts` 를 그린다.
 * 나누기는 render-content 가 했다. html 조각만 innerHTML 로 넣고, 카드는 상세 API 응답을 React 텍스트로 그린다 —
 * API 문자열을 HTML 문자열에 잇지 않는다. draft 는 주소로 열리되 noindex·「검수 전 초안」 띠.
 */
export default function GuidePage() {
  const { slug = '' } = useParams();
  const guide = GUIDES[slug];
  if (!guide) return <NotFoundPage />;
  return <GuideView key={slug} guide={guide} />;
}

// Keep React from replacing editorial DOM when the TOC state or card queries update.
const GuideContent = memo(function GuideContent({ html }: { html: string }) {
  return <div className="guide-content" dangerouslySetInnerHTML={{ __html: html }} />;
});

function GuideView({ guide }: { guide: Guide }) {
  useHeritageSurface();
  const articleRef = useRef<HTMLElement>(null);
  const [sections, setSections] = useState<{ id: string; title: string; level: number }[]>([]);
  useEffect(() => {
    const article = articleRef.current;
    if (!article) return;
    // Only static editorial fragments participate; API card headings are excluded.
    const headings = Array.from(article.querySelectorAll<HTMLElement>('.guide-content h2, .guide-content h3'));
    const usedIds = new Set(Array.from(document.querySelectorAll('[id]'), (node) => node.id));
    const seenIds = new Set<string>();
    const entries = headings.map((heading, index) => {
      let id = heading.id;
      if (!id || seenIds.has(id)) {
        const base = `guide-section-${index + 1}`;
        id = base;
        let suffix = 2;
        while (usedIds.has(id)) id = `${base}-${suffix++}`;
        heading.id = id;
        usedIds.add(id);
      }
      seenIds.add(id);
      heading.tabIndex = -1;
      return { id, title: heading.textContent?.trim() ?? '', level: Number(heading.tagName.slice(1)) };
    }).filter((section) => section.title);
    setSections(entries);
    article.querySelectorAll<HTMLTableElement>('.guide-content table').forEach((table, index) => {
      if (table.parentElement?.classList.contains('guide-table-scroll')) return;
      const wrapper = document.createElement('div');
      wrapper.className = 'guide-table-scroll';
      wrapper.tabIndex = 0;
      wrapper.setAttribute('role', 'region');
      wrapper.setAttribute('aria-label', table.caption?.textContent?.trim() || `가이드 표 ${index + 1}`);
      table.before(wrapper);
      wrapper.append(table);
    });
    const target = entries.find((entry) => `#${encodeURIComponent(entry.id)}` === window.location.hash || `#${entry.id}` === window.location.hash);
    if (target) {
      const heading = document.getElementById(target.id);
      heading?.focus({ preventScroll: true });
      heading?.scrollIntoView?.();
    }
  }, [guide]);

  const focusAnchor = (event: MouseEvent<HTMLAnchorElement>, id: string) => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return;
    document.getElementById(id)?.focus({ preventScroll: true });
  };
  const published = guide.status === 'published';
  const meta = guideMeta(guide);
  useSeo({ title: meta.title, description: meta.description, canonical: guideUrl(guide.slug), lang: 'ko', noindex: !published });

  return (
    <div className="place-page">
      <header className="place-header">
        <nav aria-label="탐색 경로" className="place-region-crumbs">
          <Link className="place-btn" to={placePath('ko')}>
            한국 관광지 탐색
          </Link>
          {published && (
            <Link className="place-btn" to={guidePath()}>
              {GUIDE_INDEX_META.heading}
            </Link>
          )}
        </nav>
      </header>
      <main className="guide-main">
        {!published && (
          <p className="guide-draft" role="note">
            <strong>{GUIDE_DRAFT_BAND}</strong>
          </p>
        )}
        <h1 className="place-detail-title">{meta.heading}</h1>
        <p className="guide-asof">{guideCardAsOf(kstDate())}</p>
        {sections.length > 0 && (
          <nav className="guide-toc" aria-labelledby="guide-toc-title">
            <h2 id="guide-toc-title" tabIndex={-1}>이 가이드의 목차</h2>
            <ol>
              {sections.map((section) => (
                <li key={section.id} className={section.level === 3 ? 'guide-toc-subsection' : undefined}>
                  <a href={`#${encodeURIComponent(section.id)}`} onClick={(event) => focusAnchor(event, section.id)}>{section.title}</a>
                </li>
              ))}
            </ol>
          </nav>
        )}
        <article className="guide-doc" ref={articleRef}>
          {guide.parts.map((part, i) =>
            'html' in part ? (
              // 레포에 커밋된 md 에서만 나오고 render-content 의 출력 계약 검사를 통과한 빌드 산출물이다
              <GuideContent key={i} html={part.html} />
            ) : (
              <GuideCard key={i} id={part.cardId} />
            ),
          )}
        </article>
        {sections.length > 0 && (
          <a className="guide-back-to-toc" href="#guide-toc-title" onClick={(event) => focusAnchor(event, 'guide-toc-title')}>
            목차로 돌아가기
          </a>
        )}
      </main>
      <Footer lang="ko" />
    </div>
  );
}

/** 관광지 카드 — 조회 실패·404 면 그리지 않는다(빌드는 published 404 를 이미 세운다) */
function GuideCard({ id }: { id: string }) {
  const { data } = useQuery({ queryKey: ['attraction', id], queryFn: () => fetchAttraction(id) });
  if (!data) return null;
  const card = guideCard(data);
  return (
    <section className="guide-card" data-guide-card-id={card.id}>
      <h3>
        <Link to={attractionPath('ko', card.id)}>{card.name}</Link>
      </h3>
      {card.address && <p className="guide-card-address">{card.address}</p>}
      <dl>
        {card.rows.map((r) => (
          <div key={r.label}>
            <dt>{r.label}</dt>
            <dd>{r.value}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}
