import { useEffect, useRef, useState, type FormEvent, type MouseEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { ChevronRight, Search } from 'lucide-react';
import GNB from '../components/GNB';
import Footer from '../components/Footer';
import AboutSection from '../components/AboutSection';
import ServiceCards from '../components/home/ServiceCards';
import ServiceMap from '../components/home/ServiceMap';
import DrawSections from '../components/home/DrawSections';
import PulseStrip from '../components/home/PulseStrip';
import SystemCore from '../components/brand/SystemCore';
import HeroScene from '../components/home/HeroScene';
import PortfolioTimeline from '../components/home/PortfolioTimeline';
import RecentWork from '../components/home/RecentWork';
import ServiceExplorer from '../components/chrome/ServiceExplorer';
import { listGames } from '../api/gameApi';
import {
  fetchDisplayServices,
  fetchOpenSourceItems,
  fetchPortfolioTimeline,
  type DisplayService,
  type OpenSourceItem,
  type PortfolioTimeline as Timeline,
} from '../api/displayApi';
import { BLOG_ORIGIN, portalTitle, portalUrl, websiteJsonLd } from '../seo/copy.mjs';
import { unifiedSearchHref } from '../shell/serviceHref';
import { useSeo } from '../seo/useSeo';
import { useHeritageSurface } from '../hooks/useHeritageSurface';
import { useReveal } from '../hooks/useReveal';
import InkWash from '../components/brand/InkWash';
import { useCoarsePointer } from '../components/dispenser/useDispenser';
import '../components/home/Home.css';

/**
 * 추천 검색어 — 낱말만 넣으면 다른 분류가 먼저 나오는 것이 있어(「웹게임」 에 관광지가 먼저) 분류를 함께 건다.
 * 넷 다 그 분류의 결과가 나오는 것을 확인한 조합이다.
 */
const SUGGESTED: Array<{ label: string; q: string; type?: string }> = [
  { label: '관광지', q: '관광지', type: 'attraction' },
  { label: '웹게임', q: '게임', type: 'game' },
  { label: '혜택', q: '혜택', type: 'deal_offer' },
  { label: '개발용어', q: '개발용어', type: 'concept' },
];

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
  const revealSystem = useReveal();
  const navigate = useNavigate();
  const searchInput = useRef<HTMLInputElement>(null);
  const servicesHeading = useRef<HTMLHeadingElement>(null);
  const focusServices = (event: MouseEvent<HTMLAnchorElement>) => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    // Let the native fragment navigation scroll/update history before moving keyboard focus.
    requestAnimationFrame(() => servicesHeading.current?.focus({ preventScroll: true }));
  };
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
  const [explorerOpen, setExplorerOpen] = useState(false);
  // 통계 줄과 같은 조회 — 게임 카드의 소개에 지금 게임 수를 붙인다
  const games = useQuery({ queryKey: ['home', 'games-count'], queryFn: () => listGames({ size: 1 }), staleTime: 10 * 60_000 });
  const gameCount = games.data?.totalElements ?? null;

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
  const hasOpenSource = Boolean(openSource && openSource.length > 0);
  const coarse = useCoarsePointer();
  const gnbItems = [
    ...(services && services.length > 0 ? [{ label: '서비스', anchor: 'services' }] : []),
    { label: '포트폴리오', to: '/portfolio' },
    ...(hasOpenSource ? [{ label: '오픈소스', anchor: 'opensource' }] : []),
    { label: '블로그', href: BLOG_ORIGIN },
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
        <div className="home-inner">
          <div className="home-hero-copy kh-stagger">
            <p className="kh-seep home-hero-kicker">개발 · 서비스 · 콘텐츠 플랫폼</p>
            <h1 className="kh-display kh-seep home-hero-statement">
              생각한 것을 직접 만들고
              <br />
              쓸 수 있는 서비스로 완성합니다.
            </h1>
            <p className="kh-seep home-hero-lead">
              관광지 검색부터 웹게임, 랭킹, 혜택까지 직접 기획하고 개발한 서비스를 만나보세요.
            </p>
            <HeroScene />
            <form className="kh-seep home-search" role="search" onSubmit={submitSearch}>
              <Search className="home-search-icon" size={20} aria-hidden="true" />
              <input
                ref={searchInput}
                type="search"
                name="q"
                placeholder="서비스나 콘텐츠를 검색해 보세요"
                aria-label="전체 서비스에서 검색"
                autoComplete="off"
                enterKeyHint="search"
              />
              <button type="submit" aria-label="검색">
                <Search size={18} aria-hidden="true" />
              </button>
            </form>
            <div className="kh-seep home-suggest">
              <span className="home-suggest-label">추천 검색어</span>
              <ul>
                {SUGGESTED.map((s) => (
                  <li key={s.label}>
                    <a className="home-suggest-chip" href={unifiedSearchHref(s.q, s.type)}>{s.label}</a>
                  </li>
                ))}
              </ul>
            </div>
            <a className="kh-seep home-services-shortcut" href="#services" onClick={focusServices}>
              주요 서비스 바로가기
              <ChevronRight size={16} aria-hidden="true" />
            </a>
          </div>
        </div>
      </header>

      <section id="services" className="home-section" ref={revealServices}>
        <div className="home-inner">
          <div className="home-head">
            <div>
              <h2 ref={servicesHeading} className="home-section-title" tabIndex={-1}>주요 서비스</h2>
              <p className="home-head-sub">1989v에서 이용할 수 있는 서비스예요</p>
            </div>
            <button type="button" className="home-head-more" aria-haspopup="dialog" onClick={() => setExplorerOpen(true)}>
              전체보기
              <ChevronRight size={16} aria-hidden="true" />
            </button>
          </div>
          {services && <ServiceCards services={services} gameCount={gameCount} />}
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

      <RecentWork timeline={timeline} openSource={openSource} />

      {timeline && <PortfolioTimeline timeline={timeline} />}

      {/* 구조도 — 만든 사람의 영역(프로젝트 · 경력) 뒤에 둔다. 서비스를 찾는 사람에게는 위의 카드가 먼저다 */}
      <section id="system" className="home-section" ref={revealSystem}>
        <div className="home-inner">
          <div className="home-head">
            <h2 className="home-section-title">서비스가 이어지는 구조</h2>
          </div>
          <p className="home-section-desc">여러 서비스를 하나의 플랫폼에서 연결해 제공합니다.</p>
          <div className="home-system">
            {services && <ServiceMap services={services} />}
            <figure className="home-system-visual">
              <SystemCore />
              <figcaption>요청이 각 서비스와 저장소로 흐르는 길입니다</figcaption>
            </figure>
          </div>
        </div>
      </section>


      <AboutSection />

      <Footer />
      {explorerOpen && <ServiceExplorer onClose={() => setExplorerOpen(false)} />}
    </div>
  );
}
