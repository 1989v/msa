import { Link, useLocation } from 'react-router-dom';
import { useSeo } from '../seo/useSeo';
import { useHeritageSurface } from '../hooks/useHeritageSurface';
import './NotFoundRecovery.css';

/**
 * 없는 주소.
 *
 * 이 화면이 없던 동안 알 수 없는 경로는 `<Routes>` 가 아무것도 그리지 않아 **빈 본문 + 셸의
 * 기본 타이틀**로 남았다. nginx 는 SPA 폴백이라 200 을 주므로, 검색엔진에는 "본문 없는
 * 페이지가 같은 제목으로 수없이 많은 사이트" 로 보인다 (서치콘솔의 소프트 404 · 중복 제목).
 *
 * 서버가 상태 코드를 못 바꾸는 자리라 **noindex 가 그 일을 대신한다.** follow 는 남긴다 —
 * 링크 그래프까지 끊을 이유는 없고, 아래 되돌아가는 링크가 크롤러의 출구가 된다.
 */
export default function NotFoundPage() {
  useHeritageSurface();
  const { pathname } = useLocation();
  const hostPrefix = window.location.hostname.split('.')[0];
  const sub = Object.prototype.hasOwnProperty.call(RECOVERY_LINKS, hostPrefix) ? hostPrefix : 'default';
  const lang = /^\/en(?:\/|$)/.test(pathname) ? 'en' : 'ko';
  const L = lang === 'en' ? EN : KO;
  // Only game/place have an English home. The apex /en redirects to the game host.
  const prefix = lang === 'en' && (sub === 'game' || sub === 'place') ? '/en' : '';
  const destinations = RECOVERY_LINKS[sub] ?? RECOVERY_LINKS.default;

  useSeo({ title: L.title, description: L.description, lang, noindex: true });

  return (
    <main className="not-found-recovery" aria-labelledby="not-found-heading" lang={lang}>
      <div className="not-found-recovery__message">
        <p className="not-found-recovery__code">404</p>
        <div className="not-found-recovery__content">
          <h1 id="not-found-heading">{L.heading}</h1>
          <p className="not-found-recovery__description">{L.description}</p>
          <Link className="kh-button not-found-recovery__home" to={prefix || '/'}>
            {L.home[sub] ?? L.home.default}<span aria-hidden="true"> →</span>
          </Link>
        </div>
      </div>
      <nav className="not-found-recovery__navigation" aria-labelledby="not-found-navigation">
        <h2 id="not-found-navigation">{L.navigation}</h2>
        <ul>
          {destinations.map(({ path, label }) => (
            <li key={path}><Link to={`${prefix}${path}`}>{L.links[label]}</Link></li>
          ))}
        </ul>
      </nav>
    </main>
  );
}

/** 되돌아갈 곳은 호스트마다 다르다 — game 호스트에서 "메인으로" 는 게임 허브를 뜻한다 */
const KO = {
  title: '찾을 수 없는 페이지 | 1989v',
  heading: '페이지를 찾을 수 없습니다',
  description: '주소가 바뀌었거나 삭제된 페이지입니다.',
  home: {
    game: '게임 허브로',
    place: '관광지 탐색으로',
    blog: '블로그 홈으로',
    deal: '혜택 허브로',
    rank: '랭킹 홈으로',
    resume: '이력서 홈으로',
    ads: '광고주 콘솔로',
    default: '메인으로',
  } as Record<string, string>,
  navigation: '다른 메뉴에서 찾기',
  links: {
    games: '전체 게임', history: '플레이 기록', markets: '전통시장', favorites: '내 찜',
    cafe: '카페 음료', search: '통합 검색', about: '사이트 소개', contact: '연락처',
    tech: 'IT 개념 사전', shop: '스토어', portfolio: '포트폴리오',
  },
} as const;

const EN = {
  title: 'Page not found | 1989v',
  heading: 'Page not found',
  description: 'This address has moved or no longer exists.',
  home: {
    game: 'Back to games',
    place: 'Back to Explore Korea',
    blog: 'Back to the blog',
    deal: 'Back to deals',
    rank: 'Back to rankings',
    resume: 'Back to the resume',
    ads: 'Back to the advertiser console',
    default: 'Back to home',
  } as Record<string, string>,
  navigation: 'Explore another page',
  links: {
    games: 'All games', history: 'Play history', markets: 'Traditional markets', favorites: 'Favorites',
    cafe: 'Cafe drinks', search: 'Search', about: 'About', contact: 'Contact',
    tech: 'IT glossary', shop: 'Store', portfolio: 'Portfolio',
  },
} as const;

type RecoveryLink = { path: string; label: keyof typeof KO.links };

// Constant routes verified in App.tsx; the apex fallback omits cross-host redirect routes.
const RECOVERY_LINKS: Record<string, RecoveryLink[]> = {
  game: [{ path: '/games', label: 'games' }, { path: '/history', label: 'history' }],
  place: [{ path: '/markets', label: 'markets' }, { path: '/favorites', label: 'favorites' }],
  rank: [{ path: '/cafe', label: 'cafe' }, { path: '/favorites', label: 'favorites' }],
  blog: [{ path: '/search', label: 'search' }, { path: '/favorites', label: 'favorites' }],
  deal: [{ path: '/search', label: 'search' }, { path: '/favorites', label: 'favorites' }],
  resume: [{ path: '/about', label: 'about' }, { path: '/contact', label: 'contact' }],
  ads: [{ path: '/about', label: 'about' }, { path: '/contact', label: 'contact' }],
  default: [
    { path: '/tech', label: 'tech' }, { path: '/shop', label: 'shop' },
    { path: '/portfolio', label: 'portfolio' },
  ],
};
