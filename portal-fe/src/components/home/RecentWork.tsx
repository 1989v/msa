import { useState } from 'react';
import { ChevronRight, Code2, Layers } from 'lucide-react';
import type { OpenSourceItem, PortfolioTimeline } from '../../api/displayApi';
import { useReveal } from '../../hooks/useReveal';
import './Home.css';

/** 오픈소스는 처음에 이만큼만 보이고 나머지는 「더 보기」 로 편다 */
const OSS_FIRST = 3;

/**
 * 최근 프로젝트와 오픈소스 — 이름, 한 줄 설명, 기술 이름표 순서의 낮은 카드.
 * 프로젝트의 자세한 내용은 포트폴리오 화면에 있고, 오픈소스 카드는 저장소(GitHub)로 나간다.
 */
export default function RecentWork({
  timeline,
  openSource,
}: {
  timeline: PortfolioTimeline | null;
  openSource: OpenSourceItem[] | null;
}) {
  const reveal = useReveal();
  const [allOss, setAllOss] = useState(false);
  const projects = timeline?.projects ?? [];
  const oss = openSource ?? [];
  if (projects.length === 0 && oss.length === 0) return null;

  const categoryLabel = new Map((timeline?.categories ?? []).map((c) => [c.code, c.label]));
  const shownOss = allOss ? oss : oss.slice(0, OSS_FIRST);

  return (
    <section id="portfolio" className="home-section" ref={reveal}>
      <div className="home-inner">
        <div className="home-head">
          <h2 className="home-section-title">최근 프로젝트 &amp; 오픈소스</h2>
          <a className="home-head-more" href="/portfolio">
            전체보기
            <ChevronRight size={16} aria-hidden="true" />
          </a>
        </div>

        {projects.length > 0 && (
          <ul className="work-list">
            {projects.map((p) => (
              <li key={p.title}>
                <a className="work-card" href="/portfolio">
                  <span className="work-icon" aria-hidden="true"><Layers /></span>
                  <span className="work-body">
                    <span className="work-title">
                      {p.title}
                      {p.categoryCode && (
                        <span className="work-badge">{categoryLabel.get(p.categoryCode) ?? p.categoryCode}</span>
                      )}
                    </span>
                    {p.summary && <span className="work-summary">{p.summary}</span>}
                    {p.tags.length > 0 && (
                      <span className="work-tags">
                        {p.tags.slice(0, 4).map((t) => <span key={t} className="work-tag">{t}</span>)}
                      </span>
                    )}
                  </span>
                </a>
              </li>
            ))}
          </ul>
        )}

        {oss.length > 0 && (
          <ul id="opensource" className="work-list" aria-label="오픈소스">
            {shownOss.map((item) => (
              <li key={item.slug}>
                <a className="work-card" href={item.repoUrl} target="_blank" rel="noopener noreferrer">
                  <span className="work-icon" aria-hidden="true"><Code2 /></span>
                  <span className="work-body">
                    <span className="work-title">
                      {item.name}
                      <span className="work-badge">오픈소스</span>
                    </span>
                    <span className="work-summary">{item.tagline}</span>
                    <span className="work-tags">
                      {item.language.split('·').map((l) => <span key={l} className="work-tag">{l.trim()}</span>)}
                    </span>
                  </span>
                </a>
              </li>
            ))}
          </ul>
        )}
        {!allOss && oss.length > OSS_FIRST && (
          <button type="button" className="work-more" onClick={() => setAllOss(true)}>
            오픈소스 {oss.length - OSS_FIRST}개 더 보기
          </button>
        )}
      </div>
    </section>
  );
}
