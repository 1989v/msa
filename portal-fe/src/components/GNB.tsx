import { useContext, useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { InstallContext } from '../shell/appInstall';
import { AppInstallButton } from './shell/AppInstall';
import AuthButton from './AuthButton';
import KhSheet from './shell/KhSheet';
import ServiceExplorer from './chrome/ServiceExplorer';
import { useResumeStatus } from '../hooks/useResumeStatus';
import ThemeToggle from './ThemeToggle';
import './GNB.css';
import { portalHomeHref, unifiedSearchEntryHref } from '../shell/serviceHref';
import { openGameProfile } from '../game-profile/profileStore';

export interface GNBItem {
  label: string;
  /** 같은 화면 안의 섹션으로 스크롤 */
  anchor?: string;
  /** 다른 화면으로 이동 */
  href?: string;
  /** Router destination for service-local, URL-backed views. */
  to?: string;
  current?: boolean;
}

interface GNBProps {
  /** 로고 옆에 붙는 페이지 성격 (메인 / IT / 게임 …). 메인에서는 생략한다. */
  pageLabel?: ReactNode;
  items?: GNBItem[];
  desktopItems?: GNBItem[];
  showProfileLinks?: boolean;
  onSearchFocus?: () => void;
  serviceHome?: { label: string; to: string; current?: boolean };
  serviceActions?: ReactNode;
}

/** IT(코드 사전) 화면의 기본 메뉴 */
const TECH_ITEMS: GNBItem[] = [
  { label: '테크', anchor: 'tech' },
  { label: '서비스 카탈로그', anchor: 'services' },
  { label: 'About', anchor: 'about' },
  { label: '홈', href: '/' },
];

export default function GNB({ pageLabel, items = TECH_ITEMS, onSearchFocus, serviceHome, serviceActions, desktopItems, showProfileLinks = true }: GNBProps) {
  // 구직 중일 때만 이력서 진입점을 띄운다 (ADR-0064)
  const resumeVisible = useResumeStatus();
  const header = useRef<HTMLElement>(null);
  const commonRow = useRef<HTMLDivElement>(null);
  const serviceRow = useRef<HTMLDivElement>(null);
  const [scrolled, setScrolled] = useState(() => window.scrollY > 0);
  const [motionReady, setMotionReady] = useState(false);
  const [hasGlobalRow, setHasGlobalRow] = useState(false);
  const { hidden: installHidden } = useContext(InstallContext);
  // 모바일(< 768px)에서는 메뉴·토글·로그인이 전부 서랍으로 들어간다 — 좁은 폭에서
  // 로그인 칩이 머리띠 밖으로 밀려 나가던 가로 오버플로의 근본 수술이다.
  const [drawerOpen, setDrawerOpen] = useState(false);
  const menuTrigger = useRef<HTMLButtonElement>(null);
  const [explorerOpen, setExplorerOpen] = useState(false);
  // 지금 보고 있는 섹션 — 탭 활성은 긋기(밑줄)로 표시한다
  const [activeAnchor, setActiveAnchor] = useState<string | null>(null);

  useEffect(() => {
    const els = items
      .map((item) => (item.anchor ? document.getElementById(item.anchor) : null))
      .filter((el): el is HTMLElement => el !== null);
    if (els.length === 0) return;
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((en) => {
          if (en.isIntersecting) setActiveAnchor(en.target.id);
        });
      },
      { rootMargin: '-30% 0px -60% 0px' },
    );
    els.forEach((el) => io.observe(el));
    return () => io.disconnect();
  }, [items]);

  const scrollToSection = (id: string) => {
    const section = document.getElementById(id);
    if (!section) return;
    const offset = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--gnb-height')) || 0;
    window.scrollTo({ top: Math.max(0, window.scrollY + section.getBoundingClientRect().top - offset), behavior: 'smooth' });
  };

  const menuItems = [
    ...items,
    ...(showProfileLinks && resumeVisible ? [{ label: '이력서', href: 'https://resume.1989v.com' }] : []),
  ];

  const desktopMenuItems = desktopItems ?? (items.length === 1 && items[0].href === '/' ? [] : items);
  const globalOnly = !serviceHome && !pageLabel && desktopMenuItems.length === 0 && !serviceActions;

  useLayoutEffect(() => {
    const root = document.documentElement;
    const previous = root.style.getPropertyValue('--gnb-height');
    const measure = () => {
      const commonHeight = commonRow.current?.getBoundingClientRect().height ?? 0;
      const serviceHeight = serviceRow.current?.getBoundingClientRect().height ?? 0;
      header.current?.style.setProperty('--gnb-global-height', `${commonHeight}px`);
      // The global-only install trigger is absolute, not a persistent service row.
      root.style.setProperty('--gnb-height', `${globalOnly && commonHeight > 0 ? 0 : serviceHeight}px`);
      setHasGlobalRow(commonHeight > 0);
    };
    measure();
    const observer = typeof ResizeObserver === 'undefined' ? null : new ResizeObserver(measure);
    if (commonRow.current) observer?.observe(commonRow.current);
    if (serviceRow.current) observer?.observe(serviceRow.current);
    window.addEventListener('resize', measure);
    return () => {
      observer?.disconnect();
      window.removeEventListener('resize', measure);
      if (previous) root.style.setProperty('--gnb-height', previous);
      else root.style.removeProperty('--gnb-height');
    };
  }, [globalOnly]);

  useEffect(() => {
    // Exact document-top policy. Direction and row height never affect this state.
    // Keep the complete flow slot so short pages cannot oscillate around scrollY=0.
    const sync = () => setScrolled(window.scrollY > 0);
    sync();
    const onScroll = () => { setMotionReady(true); sync(); };
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  return (
    <nav ref={header} aria-label="사이트 내비게이션" className={`gnb${motionReady ? ' gnb--motion-ready' : ''}${scrolled ? ' gnb--scrolled' : ''}${globalOnly ? ' gnb--global-only' : ''}${installHidden ? '' : ' gnb--install'}`}>
      <div className="gnb-chrome">
        <div ref={commonRow} className="gnb-global" inert={scrolled} aria-hidden={scrolled || undefined}>
          <a className="gnb-logo" href={portalHomeHref()} aria-label="1989v 홈">1989v</a>
          <a className="gnb-menu-item" href={unifiedSearchEntryHref()}>통합 검색</a>
          <button type="button" className="gnb-menu-item" aria-haspopup="dialog" aria-expanded={explorerOpen} onClick={() => setExplorerOpen(true)}>서비스 탐색</button>
          <div className="gnb-right">
            {showProfileLinks && resumeVisible && <a className="gnb-menu-item" href="https://resume.1989v.com">이력서</a>}
            {showProfileLinks && <button type="button" className="gnb-menu-item" aria-haspopup="dialog" onClick={openGameProfile}>게임 닉네임</button>}
            <ThemeToggle />
            <AuthButton />
            {onSearchFocus && (
              <button className="gnb-search-btn" onClick={onSearchFocus} aria-label="검색">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <circle cx="11" cy="11" r="8" />
                  <line x1="21" y1="21" x2="16.65" y2="16.65" />
                </svg>
              </button>
            )}
          </div>
        </div>
        <div ref={serviceRow} className="gnb-inner" inert={scrolled && globalOnly && hasGlobalRow}>
          <a className="gnb-logo gnb-mobile-logo" href="/">
            1989v
            {pageLabel && <span className="gnb-page-label">{pageLabel}</span>}
          </a>
          {serviceHome ? <Link className="gnb-logo gnb-service-logo" to={serviceHome.to} aria-current={serviceHome.current ? 'page' : undefined}>{serviceHome.label}</Link> : pageLabel && <span className="gnb-service-logo gnb-page-label">{pageLabel}</span>}
          <ul className="gnb-menu" aria-label="서비스 메뉴">
            {desktopMenuItems.map((item) => (
              <li key={item.label}>
                {item.to ? (
                  <Link className="gnb-menu-item" to={item.to} aria-current={item.current ? 'page' : undefined}>{item.label}</Link>
                ) : item.href ? (
                  <a className="gnb-menu-item" href={item.href === '/' ? portalHomeHref() : item.href} aria-current={item.current ? 'page' : undefined}>
                    {item.label}
                  </a>
                ) : (
                  <button
                    className={`gnb-menu-item${item.anchor === activeAnchor ? ' is-active' : ''}`}
                    onClick={() => scrollToSection(item.anchor!)}
                  >
                    {item.label}
                  </button>
                )}
              </li>
            ))}
          </ul>
          {serviceActions && <div className="gnb-service-actions">{serviceActions}</div>}
          <a className="gnb-search" href={unifiedSearchEntryHref()} aria-label="통합 검색">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
              <circle cx="11" cy="11" r="7" />
              <line x1="16.500" y1="16.500" x2="21" y2="21" />
            </svg>
          </a>
          <button
            type="button"
            ref={menuTrigger}
            className={`gnb-hamburger${installHidden ? '' : ' gnb-hamburger--install'}`}
            aria-label="메뉴"
            aria-haspopup="dialog"
            aria-expanded={drawerOpen}
            onClick={() => setDrawerOpen(true)}
          >
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
              <line x1="4" y1="7" x2="20" y2="7" />
              <line x1="4" y1="12" x2="20" y2="12" />
              <line x1="4" y1="17" x2="20" y2="17" />
            </svg>
          </button>
        </div>

      </div>

      {/* 서랍은 바텀시트다 — 모바일 다이얼로그는 시트 하나로 통일돼 있고(장르·지역·상세),
          다이얼로그는 포털로 렌더링해 내비게이션 이동의 영향을 받지 않는다. */}
      {drawerOpen && (
        <KhSheet label="메뉴" onClose={() => setDrawerOpen(false)}>
          <AppInstallButton onBeforeInstall={() => setDrawerOpen(false)} />
          <ul className="gnb-drawer-list">
            {menuItems.map((item) => (
              <li key={item.label}>
                {item.to ? (
                  <Link className="gnb-drawer-item" to={item.to} onClick={() => setDrawerOpen(false)}>{item.label}</Link>
                ) : item.href ? (
                  <a className="gnb-drawer-item" href={item.href}>
                    {item.label}
                  </a>
                ) : (
                  <button
                    type="button"
                    className="gnb-drawer-item"
                    onClick={() => {
                      setDrawerOpen(false);
                      scrollToSection(item.anchor!);
                    }}
                  >
                    {item.label}
                  </button>
                )}
              </li>
            ))}
            {onSearchFocus && (
              <li>
                <button
                  type="button"
                  className="gnb-drawer-item"
                  onClick={() => {
                    setDrawerOpen(false);
                    onSearchFocus();
                  }}
                >
                  검색
                </button>
              </li>
            )}
            <li>
              <Link className="gnb-drawer-item" to="/favorites" onClick={() => setDrawerOpen(false)}>
                내 찜
              </Link>
            </li>
            <li>
              <button
                type="button"
                className="gnb-drawer-item"
                aria-haspopup="dialog"
                onClick={() => {
                  setDrawerOpen(false);
                  setExplorerOpen(true);
                }}
              >
                서비스 탐색
              </button>
            </li>
          </ul>
          {showProfileLinks && <button type="button" className="gnb-drawer-item" aria-haspopup="dialog" onClick={() => {
            setDrawerOpen(false);
            requestAnimationFrame(() => { menuTrigger.current?.focus(); openGameProfile(); });
          }}>게임 닉네임</button>}
          <div className="gnb-drawer-actions">
            <ThemeToggle />
            <AuthButton />
          </div>
        </KhSheet>
      )}

      {explorerOpen && <ServiceExplorer onClose={() => setExplorerOpen(false)} />}
    </nav>
  );
}
