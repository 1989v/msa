import { useEffect, useRef, useState, type FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search } from 'lucide-react';
import GNB from '../components/GNB';
import Footer from '../components/Footer';
import AboutSection from '../components/AboutSection';
import ServiceCards from '../components/home/ServiceCards';
import DrawSections from '../components/home/DrawSections';
import PulseStrip from '../components/home/PulseStrip';
import SystemCore from '../components/brand/SystemCore';
import PortfolioTimeline from '../components/home/PortfolioTimeline';
import OpenSourceSection from '../components/home/OpenSourceSection';
import {
  fetchDisplayServices,
  fetchOpenSourceItems,
  fetchPortfolioTimeline,
  type DisplayService,
  type OpenSourceItem,
  type PortfolioTimeline as Timeline,
} from '../api/displayApi';
import { portalTitle, portalUrl, websiteJsonLd } from '../seo/copy.mjs';
import { unifiedSearchHref } from '../shell/serviceHref';
import { useSeo } from '../seo/useSeo';
import { useHeritageSurface } from '../hooks/useHeritageSurface';
import { useReveal } from '../hooks/useReveal';
import InkWash from '../components/brand/InkWash';
import { useCoarsePointer } from '../components/dispenser/useDispenser';
import '../components/home/Home.css';

/** About 은 데이터가 없어도 항상 렌더된다 */
const ABOUT_ITEM = { label: 'About', anchor: 'about' };

/**
 * 1989v.com 메인 — 브랜드 + 서비스 런처 (ADR-0066).
 *
 * 위에서부터 소개와 검색, 서비스 전체, 뽑기 순서다. 읽는 면은 밝은 카드로 그리고
 * 어두운 판은 뽑기 장치 안에만 남긴다. 시각화·개념 사전은 여기 없다 — `/tech` 에 있다.
 */
export default function HomePage() {
  useHeritageSurface();
  const reveal = useReveal();
  const revealServices = useReveal();
  const navigate = useNavigate();
  const searchInput = useRef<HTMLInputElement>(null);
  // 통합 검색 화면으로 보낸다 — 빈 값이면 보내지 않고 입력란을 가리킨다
  const submitSearch = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const q = searchInput.current?.value.trim() ?? '';
    if (q === '') {
      searchInput.current?.focus();
      return;
    }
    const href = unifiedSearchHref(q);
    if (/^https?:/.test(href)) window.location.assign(href);
    else void navigate(href);
  };
  useSeo({
    title: portalTitle(''),
    description:
      '한국 관광지 검색, 웹게임, 블로그, IT 개념 사전, 쇼핑 데모까지 백엔드 엔지니어 권기덕이 직접 만들어 운영하는 서비스 모음입니다.',
    canonical: portalUrl('/'),
    jsonLd: [websiteJsonLd()],
  });

  const [services, setServices] = useState<DisplayService[] | null>(null);
  const [timeline, setTimeline] = useState<Timeline | null>(null);
  const [openSource, setOpenSource] = useState<OpenSourceItem[] | null>(null);
  const [failed, setFailed] = useState(false);
  const [retry, setRetry] = useState(0);

  useEffect(() => {
    let cancelled = false;

    fetchDisplayServices()
      .then((data) => {
        if (!cancelled) setServices(data);
      })
      .catch(() => {
        if (!cancelled) setFailed(true);
      });

    // 타임라인은 보조 정보다 — 실패해도 서비스 진입은 막지 않는다.
    fetchPortfolioTimeline()
      .then((data) => {
        if (!cancelled) setTimeline(data);
      })
      .catch(() => undefined);

    // 오픈소스도 마찬가지 — 실패하면 섹션이 통째로 빠진다.
    fetchOpenSourceItems()
      .then((data) => {
        if (!cancelled) setOpenSource(data);
      })
      .catch(() => undefined);

    return () => {
      cancelled = true;
    };
  }, [retry]);

  // 실제로 렌더된 섹션만 메뉴에 올린다 — 데이터가 비면 섹션이 통째로 빠지므로,
  // 고정 메뉴를 두면 눌러도 아무 일이 없는 항목이 남는다.
  const hasTimeline = Boolean(
    timeline && (timeline.companies.length > 0 || timeline.projects.length > 0),
  );
  const hasOpenSource = Boolean(openSource && openSource.length > 0);
  const coarse = useCoarsePointer();
  const gnbItems = [
    ...(services && services.length > 0 ? [{ label: '서비스', anchor: 'services' }] : []),
    { label: '뽑기', anchor: 'draw' },
    ...(hasTimeline ? [{ label: '경력과 프로젝트', anchor: 'portfolio' }] : []),
    ...(hasOpenSource ? [{ label: '오픈소스', anchor: 'opensource' }] : []),
    ABOUT_ITEM,
  ];

  return (
    <div className="home-page">
      {/* 먹 캔버스 — 페이지 전체가 지면이다. 배경 위·콘텐츠 아래 (isolation).
          터치 기기는 히어로 안에만 둔다 — 고정(fixed) 캔버스는 페이지 콘텐츠 전부를 별도 레이어로 밀어 올려
          스크롤이 버벅인다. 터치에는 포인터를 따라가는 낙묵이 없으니 첫 화면의 먹 자국이면 충분하다 */}
      {!coarse && <InkWash fullPage />}
      <GNB items={gnbItems} />

      <header className="home-hero" ref={reveal}>
        {coarse && <InkWash />}
        <div className="home-inner home-hero-grid">
          <div className="home-hero-copy kh-stagger">
            <h1 className="kh-display kh-seep home-hero-statement">
              서비스를 처음부터
              <br />
              <span className="kh-display-accent">끝까지</span> 만듭니다.
            </h1>
            <p className="kh-seep home-hero-lead">
              관광지 검색부터 웹게임, 블로그, 쇼핑까지 한 개발자가 직접 기획하고 운영합니다.
            </p>
            <form className="kh-seep home-search" role="search" onSubmit={submitSearch}>
              <Search className="home-search-icon" size={20} aria-hidden="true" />
              <input
                ref={searchInput}
                type="search"
                name="q"
                placeholder="관광지, 게임, 글, 상품 검색"
                aria-label="전체 서비스에서 검색"
                autoComplete="off"
                enterKeyHint="search"
              />
              <button type="submit" aria-label="검색">
                <Search size={18} aria-hidden="true" />
              </button>
            </form>
            <div className="kh-seep home-hero-actions">
              <a className="home-hero-link" href={hasTimeline ? '#portfolio' : '#about'}>{hasTimeline ? '경력과 프로젝트 보기' : '운영자 소개'}</a>
              {timeline && (
                <span className="kh-mono home-hero-meta">
                  {timeline.career.yearsInField}년차 · 백엔드
                </span>
              )}
            </div>
          </div>

          {/* 서비스 구성도 — 장식이 아니라 내용이라 모바일에도 둔다. 히어로에서는 밝은 카드 위에 그린다 */}
          <div className="home-hero-visual kh-seep">
            <SystemCore />
          </div>
        </div>
      </header>

      <section id="services" className="home-section" ref={revealServices}>
        <div className="home-inner">
          <div className="kh-section-head kh-rule-draw">
            <span className="kh-mono kh-index">01_</span>
            <h2 className="home-section-title">서비스 한눈에 보기</h2>
          </div>
          {services && <ServiceCards services={services} />}
          {!services && (
            <>
              <p className="kh-status home-status">
                {failed
                  ? '서비스 목록을 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.'
                  : '불러오는 중…'}
              </p>
              {failed && <button className="kh-button" onClick={() => { setFailed(false); setRetry((value) => value + 1); }}>다시 불러오기</button>}
            </>
          )}
        </div>
      </section>

      <DrawSections />

      <PulseStrip
        openServices={services ? services.filter((s) => s.status === 'OPEN').length : null}
        openSourceCount={openSource ? openSource.length : null}
        yearsInField={timeline ? timeline.career.yearsInField : null}
      />

      {timeline && <PortfolioTimeline timeline={timeline} />}

      {openSource && <OpenSourceSection items={openSource} />}

      <AboutSection />

      <Footer />
    </div>
  );
}
