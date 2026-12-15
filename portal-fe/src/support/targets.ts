export const services = {
  portal: '메인',
  game: '게임',
  place: '장소',
  blog: '블로그',
  rank: '랭킹',
  deal: '혜택',
  shop: '샵',
  quant: '투자',
  gifticon: '기프티콘',
  account: '계정',
};
export const pages = {
  service: '서비스 전체',
  home: '첫 화면',
  list: '목록',
  detail: '상세 화면',
  search: '검색',
  favorites: '찜 목록',
  login: '로그인',
  other: '그 밖의 화면',
};
export const categories = {
  BUG: '오류 신고',
  IMPROVEMENT: '개선 제안',
  USAGE: '이용 문의',
  PARTNERSHIP: '제휴 문의',
  ADVERTISING: '광고 문의',
};
export const problems = {
  NOT_LOADING: '화면이 열리지 않음',
  WRONG_CONTENT: '내용이 잘못됨',
  HARD_TO_USE: '이용 방법이 어려움',
  TOO_SLOW: '속도가 느림',
  MISSING_FEATURE: '필요한 기능이 없음',
  AD_PLACEMENT: '광고 위치 또는 내용',
  OTHER: '그 밖의 문의',
};
// Keep topics compatible with the registered backend problem codes.
export const categoryProblems: Record<string, Record<string, string>> = {
  BUG: { NOT_LOADING: problems.NOT_LOADING, WRONG_CONTENT: problems.WRONG_CONTENT, TOO_SLOW: problems.TOO_SLOW, OTHER: problems.OTHER },
  IMPROVEMENT: { MISSING_FEATURE: problems.MISSING_FEATURE, HARD_TO_USE: problems.HARD_TO_USE, OTHER: problems.OTHER },
  USAGE: { HARD_TO_USE: '이용 방법 문의', OTHER: '그 밖의 이용 문의' },
  PARTNERSHIP: { OTHER: '협업·제휴 제안' },
  ADVERTISING: { AD_PLACEMENT: '광고 게재 문의', OTHER: '그 밖의 광고 문의' },
};
export function problemsForCategory(category: string): Record<string, string> {
  return Object.hasOwn(categoryProblems, category) ? categoryProblems[category] : categoryProblems.BUG;
}

export const replies: Record<string, string> = {
  RECEIVED: '문의 내용을 확인했습니다',
  INVESTIGATING: '원인을 확인하고 있습니다',
  PLANNED: '개선할 예정입니다',
  RESOLVED: '수정했습니다',
  NEEDS_REVIEW: '추가 확인이 필요합니다',
  DECLINED: '현재는 반영하기 어렵습니다',
};
export const statuses: Record<string, string> = {
  OPEN: '접수',
  REVIEWED: '확인 중',
  ANSWERED: '답변 완료',
  CLOSED: '종료',
};
export const analyses: Record<string, string> = {
  NOTIFY_OPERATOR: '운영자 확인 필요',
  LOW_RISK_SUGGESTION: '개선 제안 검토 필요',
  REVIEW_PENDING: '검토 대기',
  REVIEW_REQUIRED: '검토 필요',
  CHECK_LOADING: '화면 로딩 확인',
  CHECK_CONTENT: '표시 내용 확인',
  REVIEW_NAVIGATION: '이용 흐름 검토',
  PROFILE_PERFORMANCE: '성능 측정 검토',
  EVALUATE_FEATURE: '기능 추가 검토',
};
export const gamePages: string[] = [
  "game:abyss-drill",
  "game:abyssal-crown",
  "game:acid-rain",
  "game:aero-vendetta",
  "game:age-of-siege",
  "game:alley-pool",
  "game:archer-outbreak",
  "game:arena",
  "game:ashen-warband",
  "game:bankshot-poc",
  "game:beat-dojo",
  "game:bee-guard",
  "game:block-burst",
  "game:bracket-battle",
  "game:breeze-links",
  "game:card-flip",
  "game:cave-glide",
  "game:circle-trace",
  "game:cliff-climber",
  "game:cog-foundry",
  "game:coin-corgi",
  "game:crate-shift",
  "game:crimson-ravine",
  "game:curfew-siren",
  "game:dawn-ward",
  "game:deadline",
  "game:depth-delver",
  "game:dice-citadel",
  "game:drift-continent",
  "game:duel-defense",
  "game:echo-duel",
  "game:element-pilgrim",
  "game:ember-temple",
  "game:frost-outpost",
  "game:gate-holdout",
  "game:gear-bastion",
  "game:golden-forge",
  "game:gwiyahaeng",
  "game:hand-alchemy",
  "game:hero-dispatch",
  "game:hoop-order",
  "game:infinity-step",
  "game:infinity-tower",
  "game:iron-vanguard",
  "game:ladder-draw",
  "game:landslide",
  "game:last-one",
  "game:marble-race",
  "game:marine-command",
  "game:midnight-tide",
  "game:mine-pioneer",
  "game:monster-tamer",
  "game:moon-angler",
  "game:neon-drifter",
  "game:nether-return",
  "game:nine-bells",
  "game:nova-strike",
  "game:number-garden",
  "game:outlaw-frontier",
  "game:overworld-quest",
  "game:pixel-logic",
  "game:pixel-mine",
  "game:quad-weave",
  "game:raging-fist-saga",
  "game:random-card-defense",
  "game:random-tower-defense",
  "game:relic-heir",
  "game:rift-front",
  "game:rope-works",
  "game:royal-grid",
  "game:rune-merge",
  "game:rustline-hold",
  "game:serpent-legion",
  "game:seven-seconds",
  "game:sketch-sleuth",
  "game:snake",
  "game:spud-arena",
  "game:starlight-farm",
  "game:stone-sage",
  "game:storm-corridor",
  "game:sum-trail",
  "game:territory",
  "game:territory-curve",
  "game:territory-lab",
  "game:twin-banner-defense",
  "game:wall-breaker",
  "game:windwake",
  "game:woodland-haven",
  "game:word-warden",
  "game:zombie-lane",
  "game:zombie-march",
];
export type SupportTarget = { service: keyof typeof services; page: string };

export function safeSupportTarget(service: string | null, page: string | null): SupportTarget {
  const safeService = service && Object.hasOwn(services, service) ? service as keyof typeof services : 'portal';
  const safePage = page && (Object.hasOwn(pages, page) || (safeService === 'game' && gamePages.includes(page))) ? page : 'service';
  return { service: safeService, page: safePage };
}

export function currentSupportTarget(pathname: string, hostname: string): SupportTarget {
  const segments = pathname.split('/').filter(Boolean);
  if (segments[0] === 'en') segments.shift();
  const first = segments[0] ?? '';
  if (first === 'support') return { service: 'portal', page: 'service' };
  const host = hostname.endsWith('.1989v.com') ? hostname.split('.')[0] : '';
  const routes: Record<string, keyof typeof services> = {
    games: 'game', place: 'place', attractions: 'place', regions: 'place',
    blog: 'blog', rank: 'rank', deal: 'deal', shop: 'shop', quant: 'quant', gifticon: 'gifticon',
    login: 'account', account: 'account',
  };
  const hosts: Record<string, keyof typeof services> = {
    game: 'game', place: 'place', blog: 'blog', rank: 'rank', deal: 'deal',
    shop: 'shop', quant: 'quant', gifticon: 'gifticon', account: 'account',
  };
  const service = Object.hasOwn(hosts, host) ? hosts[host] : Object.hasOwn(routes, first) ? routes[first] : 'portal';
  const gameKey = `game:${first === 'games' ? segments[1] ?? '' : first}`;
  if (service === 'game' && gamePages.includes(gameKey)) return { service, page: gameKey };
  if (first === 'login') return { service, page: 'login' };
  if (first === 'search') return { service, page: 'search' };
  if (first === 'favorites') return { service, page: 'favorites' };
  if (!first) return { service, page: 'home' };
  // Only route families we recognize can imply a detail or list screen.
  return { service, page: Object.hasOwn(routes, first) ? (segments.length > 1 ? 'detail' : 'list') : 'service' };
}

export function supportHref(pathname: string, hostname: string): string {
  const target = currentSupportTarget(pathname, hostname);
  const origin = hostname === '1989v.com' || hostname.endsWith('.1989v.com') ? 'https://1989v.com' : '';
  return `${origin}/support?service=${target.service}&page=${encodeURIComponent(target.page)}`;
}
