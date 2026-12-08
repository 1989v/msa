import type { ComponentType } from 'react';
import { Compass, Gamepad2, Heart, Home, Layers, MapPin, Search, Shuffle, User } from 'lucide-react';

/**
 * 모바일 앱 셸 — 호스트별 하단 탭 구성 (kh-motion-app-shell spec §4).
 *
 * 탭바는 뷰포트 < 768px 에서만 보인다 (kh-shell.css). 호스트 인식은
 * App.tsx / serviceHref.ts 와 같은 서브도메인 규칙을 쓴다.
 *
 * - apex: 홈·포트폴리오·내 찜·서비스 — 기술/샵은 상시 탭에서 내리고(약한 진입점)
 *   서비스 탐색 오버레이와 홈 타일 그리드가 받는다.
 * - blog: 홈·내 찜·서비스 — apex 탭을 그대로 내면 블로그 origin 아래로 다른 서비스
 *   화면이 새므로(cross-host) 자기 탭을 갖는다. 카테고리·스튜디오는 BlogShell 머리가 맡는다.
 * - game: 홈·게임 찾기·랜덤 게임·내 게임·기록 — 게임 안에서 오가는 다섯 곳. 다른 서비스로 가는 길은
 *   머리띠의 메뉴(서비스 탐색)가 맡는다.
 * - place: 지도·내 찜·서비스 — 관광지를 찜해 두고 **다시 찾아가는** 것이 이 서비스의
 *   본 흐름이라 찜 목록이 상시 진입점이어야 한다 (ADR-0080). 셸이 없던 동안 찜은
 *   할 수 있는데 볼 수가 없었다 — 라우트도 화면도 있는데 길만 없었다.
 * - resume / deal: 셸 없음 — 문서·단일 목록 성격에 탭바는 소음이다.
 * - 게임 플레이 화면: 탭바 숨김 — 게임 rAF 와의 경합 + 몰입 면.
 */

export interface ShellTab {
  key: string;
  label: string;
  icon: ComponentType<{ size?: string | number; strokeWidth?: string | number }>;
  /** 내부 라우트 — Link(viewTransition) 이동 */
  to?: string;
  /** 호스트 간 — 풀 내비게이션 */
  href?: string;
  /** 눌렀을 때 여는 시트 — explorer: 서비스 탐색 오버레이 */
  sheet?: 'explorer';
  /** 활성 판정 */
  isActive: (pathname: string) => boolean;
}

/* 탭 간 이동은 push 스택 전환이 아니라 cross-fade 다 — 클릭 시 1회성 표식을 남기고
 * AppShellChrome 이 방향 판정 때 소비한다. */
let tabNav = false;

export function markTabNav() {
  tabNav = true;
}

export function consumeTabNav(): boolean {
  const was = tabNav;
  tabNav = false;
  return was;
}

/** 서비스 탐색 탭 — 어느 호스트에서든 같은 오버레이를 연다 (하드 내비게이션 없음) */
const EXPLORER_TAB: ShellTab = {
  key: 'services',
  label: '서비스',
  icon: Compass,
  sheet: 'explorer',
  isActive: () => false,
};

const FAVORITES_TAB: ShellTab = {
  key: 'favorites',
  label: '내 찜',
  icon: Heart,
  to: '/favorites',
  isActive: (p) => p === '/favorites' || p === '/en/favorites',
};

const APEX_TABS: ShellTab[] = [
  {
    key: 'home',
    label: '홈',
    icon: Home,
    to: '/',
    isActive: (p) => p === '/' || p === '/en',
  },
  {
    key: 'portfolio',
    label: '포트폴리오',
    icon: Layers,
    to: '/portfolio',
    isActive: (p) => p.startsWith('/portfolio'),
  },
  FAVORITES_TAB,
  EXPLORER_TAB,
];

/** 순서 정하기 · 추첨에 쓰는 게임 묶음 — 장르 목록과 그 안에서 여는 화면(랜덤레이스 · 내기 방) */
const GAME_RANDOM_PATH = /^\/(en\/)?(games\/genre\/decider|draw|party(\/[^/]+)?)\/?$/;

/** 게임 탭은 보고 있는 언어의 주소로 간다 — 영문 화면에서 누른 탭이 국문 화면으로 떨어지지 않게 */
function gameTabs(en: boolean): ShellTab[] {
  const prefix = en ? '/en' : '';
  return [
    {
      key: 'home',
      label: en ? 'Home' : '홈',
      icon: Home,
      to: prefix || '/',
      isActive: (p) => p === '/' || p === '/en',
    },
    {
      key: 'browse',
      label: en ? 'Browse' : '게임 찾기',
      icon: Gamepad2,
      to: `${prefix}/games`,
      isActive: (p) => /^\/(en\/)?games(\/genre\/[^/]+)?\/?$/.test(p) && !GAME_RANDOM_PATH.test(p),
    },
    {
      key: 'random',
      label: en ? 'Decide' : '랜덤 게임',
      icon: Shuffle,
      to: `${prefix}/games/genre/decider`,
      isActive: (p) => GAME_RANDOM_PATH.test(p),
    },
    // 찜·평점이 이 호스트에서 일어나는데 목록은 GNB 서랍에만 있었다 — 모바일에서
    // 서랍을 열어야만 닿는 것은 상시 진입점이 아니다 (ADR-0080).
    { ...FAVORITES_TAB, label: en ? 'My games' : '내 게임', to: `${prefix}/favorites` },
    {
      key: 'history',
      label: en ? 'History' : '기록',
      icon: User,
      to: `${prefix}/history`,
      isActive: (p) => p === '/history' || p === '/en/history',
    },
  ];
}

/**
 * place — 지도·내 찜·서비스.
 *
 * 장르 같은 분류 탭을 두지 않는다: 지역 드릴다운은 화면 안에서 일어나고(지도·지역 페이지),
 * 탭으로 올리면 지도 위 컨텍스트를 버리는 이동이 된다.
 */
const PLACE_TABS: ShellTab[] = [
  {
    key: 'map',
    label: '지도',
    icon: MapPin,
    to: '/',
    isActive: (p) => p === '/' || p === '/en',
  },
  FAVORITES_TAB,
  EXPLORER_TAB,
];

const BLOG_TABS: ShellTab[] = [
  {
    key: 'home',
    label: '홈',
    icon: Home,
    to: '/',
    isActive: (p) => p === '/',
  },
  FAVORITES_TAB,
  EXPLORER_TAB,
];

/** 게임 플레이 화면 — 허브(/games)·장르(/games/genre/*)가 아닌 /games/{slug} */
const GAME_PLAY_PATH = /^\/(en\/)?games\/(?!genre\/)[^/]+\/?$/;

/**
 * place 관광지 상세 — 하단 행동 바(찜·길찾기·공유)가 탭바 자리를 쓴다. 둘을 겹쳐 쌓으면
 * 모바일 첫 화면 아래가 막대 둘로 덮이고, 상세에서 탭바 이동은 뒤로 가기와 겹친다.
 */
const PLACE_DETAIL_PATH = /^\/(en\/)?attractions\/[^/]+\/?$/;

export function shellTabsFor(hostname: string, pathname: string, search = ''): ShellTab[] | null {
  if (GAME_PLAY_PATH.test(pathname)) return null;
  // 로그인·OAuth 콜백 — 일회성 중단 화면이라 탭바가 목적을 흐린다 (게임 플레이와 같은
  // 몰입 판정). 나가는 길은 LoginShell 의 로고·푸터 서비스 탐색이 이미 제공한다.
  // `/login` 은 blog 호스트에만 라우트가 있어 다른 호스트에선 무해하다.
  if (pathname === '/login' || pathname === '/oauth/callback') return null;

  const sub = hostname.split('.')[0];
  // ads: 광고주 콘솔은 자기 탭(대시보드·캠페인·리포트)을 갖는 작업 화면이다.
  if (sub === 'resume' || sub === 'deal' || sub === 'ads') return null;
  if (sub === 'place') return PLACE_DETAIL_PATH.test(pathname) ? null : PLACE_TABS;
  if (sub === 'game') return gameTabs(pathname === '/en' || pathname.startsWith('/en/'));
  if (sub === 'blog') return BLOG_TABS;
  if (pathname === '/cafe' || pathname.startsWith('/cafe/')) {
    const cafeQuery = new URLSearchParams(search);
    if(pathname !== '/cafe' || ['nearby','saved','my'].includes(cafeQuery.get('view')??'') || [...cafeQuery.keys()].some(key=>!['view','page','size','basis','direction','match','includeRelated'].includes(key))) return null;
    const cafeDestination = (view:string) => { const query=new URLSearchParams(search);if(pathname.startsWith('/cafe/drink/'))query.set('q',decodeURIComponent(pathname.slice('/cafe/drink/'.length)));query.set('view',view);return `/cafe?${query}`; };
    return [
    {key:'cafe-home',label:'홈',icon:Home,to:'/cafe?view=home',isActive:()=>pathname==='/cafe'&&(!search||new URLSearchParams(search).get('view')==='home')},
    {key:'cafe-compare',label:'음료 비교',icon:Search,to:cafeDestination('compare'),isActive:()=>pathname!=='/cafe'||!!search&&!new URLSearchParams(search).has('view')||new URLSearchParams(search).get('view')==='compare'},
    {key:'cafe-nearby',label:'내 주변',icon:MapPin,to:cafeDestination('nearby'),isActive:()=>new URLSearchParams(search).get('view')==='nearby'},
    {key:'cafe-saved',label:'찜',icon:Heart,to:cafeDestination('saved'),isActive:()=>new URLSearchParams(search).get('view')==='saved'},
    {key:'cafe-my',label:'마이',icon:User,to:cafeDestination('my'),isActive:()=>new URLSearchParams(search).get('view')==='my'},
  ];
  }
  if (sub === 'rank' || pathname === '/rank' || pathname === '/events') return [
    { key: 'rank-home', label: '랭킹 홈', icon: Home, to: sub === 'rank' ? '/' : '/rank', isActive: p => p === '/' || p === '/rank' },
    { key: 'events', label: '오늘 뭐하지?', icon: MapPin, to: '/events', isActive: p => p === '/events' },
    EXPLORER_TAB,
  ];
  return APEX_TABS;
}
