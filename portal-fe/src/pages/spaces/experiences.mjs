/** Shared by the portal page and its initial HTML. Destinations remain independently hosted. */
export const SPACE_FILTERS = [
  { value: 'all', label: '전체' },
  { value: 'travel', label: '3D 지도' },
  { value: 'walk', label: '산책·휴식' },
];

/** 카드 없이 위 공간 안에서 여는 페이지. 주소가 따로 있어 검색에도 따로 나온다. */
export const SPACE_EXHIBITS = [
  { parent: 'gyeongju', label: '경주 유적 전시', href: 'https://place.1989v.com/dioramas/gyeongju/exhibits.html', localHref: '/dioramas/gyeongju/exhibits.html' },
  { parent: 'gyeongju', label: '첨성대 3D 전시', href: 'https://place.1989v.com/dioramas/gyeongju/index.html', localHref: '/dioramas/gyeongju/index.html' },
  { parent: 'season-walk', label: '계절 산책 디오라마', href: 'https://game.1989v.com/games/season-walk/diorama.html', localHref: 'https://game.1989v.com/games/season-walk/diorama.html' },
];

export const SPACE_EXPERIENCES = [
  {
    id: 'gyeongju',
    category: 'travel',
    categoryLabel: '3D 지도',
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
    id: 'jeju', category: 'travel', categoryLabel: '3D 지도',
    title: '제주 3D 디오라마', description: '제주시와 서귀포시, 주변 섬을 입체 지도에서 둘러보세요.',
    action: '제주 둘러보기', href: 'https://place.1989v.com/dioramas/jeju/index.html',
    localHref: '/dioramas/jeju/index.html', image: '/images/place/jeju-port.jpg',
    imageAlt: '제주항과 해안 도시를 위에서 바라본 입체 풍경', width: 1440, height: 900,
  },
  {
    id: 'winter-shelter',
    category: 'walk',
    categoryLabel: '산책·휴식',
    title: '겨울 쉼터',
    description: '눈 내리는 노천탕에 몸을 담그고, 찜질방에서 맥반석 계란을 까 보세요.',
    action: '쉼터 들어가기',
    href: 'https://game.1989v.com/games/season-walk/shelter.html',
    localHref: 'https://game.1989v.com/games/season-walk/shelter.html',
    image: '/images/spaces/winter-shelter.jpg',
    imageAlt: '눈 내리는 밤, 양머리 수건을 쓰고 노천탕에서 쉬는 캐릭터',
    width: 1500,
    height: 938,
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
