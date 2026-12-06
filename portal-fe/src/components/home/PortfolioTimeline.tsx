import type { CSSProperties } from 'react';
import type { PortfolioTimeline as Timeline, TimelineCompany } from '../../api/displayApi';
import { careerAxis } from './careerAxis';
import { useReveal } from '../../hooks/useReveal';
import './Home.css';

/** `2026-06` → `2026.06` */
function ym(value: string | null): string {
  return value ? value.replace('-', '.') : '';
}

function periodText(start: string | null, end: string | null, ongoing: boolean): string {
  if (!start) return '';
  return `${ym(start)} – ${ongoing || !end ? '현재' : ym(end)}`;
}

interface PortfolioTimelineProps {
  timeline: Timeline;
}


export default function PortfolioTimeline({ timeline }: PortfolioTimelineProps) {
  const reveal = useReveal();
  const { career, companies } = timeline;
  if (companies.length === 0) return null;

  return (
    <section id="career" className="home-section" ref={reveal}>
      <div className="home-inner">
        <div className="home-head">
          <h2 className="home-section-title">경력</h2>
        </div>
        <p className="kh-seep home-section-desc">
          회사에서 일한 기간입니다. 한 일은 이력서에 있습니다.
        </p>

        {companies.length > 0 && <CareerAxis companies={companies} />}

        {companies.length > 0 && (
          <div className="kh-seep timeline-career">
            <span className="timeline-career-total">
              총 {career.years}년 {career.months}개월 · {career.yearsInField}년차
            </span>
            <ul className="timeline-companies">
              {companies.map((c) => (
                <li key={`${c.name}-${c.startMonth}`} className="timeline-company">
                  <span className="timeline-company-name">{c.name}</span>
                  <span className="timeline-company-meta">
                    <span className="timeline-company-period">
                      {periodText(c.startMonth, c.endMonth, c.ongoing)}
                    </span>
                    {(c.position || c.team) && (
                      <span className="timeline-company-role">
                        {[c.position, c.team].filter(Boolean).join(' · ')}
                      </span>
                    )}
                  </span>
                </li>
              ))}
            </ul>
          </div>
        )}

        <a className="home-more-link" href="/portfolio">
          포트폴리오 전체 보기 →
        </a>
      </div>
    </section>
  );
}

/** 시간축 — 축과 막대가 스크롤에 맞춰 왼쪽에서 그어진다 (흐름, kh-motion.css) */
function CareerAxis({ companies }: { companies: TimelineCompany[] }) {
  const { years, bars } = careerAxis(companies);
  return (
    <div className="kh-seep timeline-axis" aria-label="재직 기간">
      <div className="kh-mono timeline-years" style={{ '--years': years.length } as CSSProperties}>
        {years.map((y) => (
          <span key={y}>{y}</span>
        ))}
      </div>
      <div className="timeline-axis-line kh-flow-rule" aria-hidden="true" />
      <div className="timeline-lanes">
        {bars.map(({ company, s, e }) => (
          <div key={`${company.name}-${company.startMonth}`} className="timeline-lane">
            <div
              className={`timeline-bar kh-flow-grow${company.ongoing ? ' now' : ''}`}
              style={{ '--s': s, '--e': e } as CSSProperties}
            >
              <b>{company.name}</b>
              <span className="kh-mono">
                {periodText(company.startMonth, company.endMonth, company.ongoing)}
                {(company.position || company.team) && ` · ${[company.position, company.team].filter(Boolean).join(' · ')}`}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
