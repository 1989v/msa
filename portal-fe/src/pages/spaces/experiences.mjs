/** Shared by the portal page and its initial HTML. Destinations remain independently hosted. */
export const SPACE_FILTERS = [
  { value: 'all', label: '전체' },
  { value: 'travel', label: '가상 여행' },
  { value: 'walk', label: '산책·휴식' },
];

export const SPACE_EXPERIENCES = [
  {
    id: 'gyeongju',
    category: 'travel',
    categoryLabel: '가상 여행',
    title: '경주 3D 디오라마',
    description: '경주 유적을 입체 지도에서 찾고 확대해 보세요.',
    action: '경주 둘러보기',
    href: 'https://place.1989v.com/dioramas/gyeongju/gyeongju.html',
    localHref: '/dioramas/gyeongju/gyeongju.html',
    image: '/images/place/gyeongju-cheomseongdae.webp',
    imageAlt: '초록 들판에 선 첨성대와 경주 유적의 입체 풍경',
    width: 720,
    height: 590,
  },
  {
    id: 'season-walk',
    category: 'walk',
    categoryLabel: '산책·휴식',
    title: '계절 산책과 풍등',
    description: '계절마다 달라지는 물가를 걷고, 소원을 담은 풍등을 띄워 보세요.',
    action: '산책 시작하기',
    href: 'https://game.1989v.com/games/season-walk/',
    localHref: 'https://game.1989v.com/games/season-walk/',
    image: '/images/spaces/season-walk.jpg',
    imageAlt: '밤하늘 아래 등불이 켜진 산책길',
    width: 1500,
    height: 938,
  },
];
