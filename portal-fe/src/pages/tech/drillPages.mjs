// tech 드릴다운 페이지 목록 — 라우트 · NAV · 아틀라스 카드 · 렌더 · 프리렌더 · sitemap 이 이 목록 하나를 돈다.
// 도메인을 더하려면 code-dictionary 의 DrillExportSpec `DRILLS` 에 한 줄, 여기에 한 줄, copy.mjs 의 PORTAL_PAGES 에 한 줄.
// 데이터는 `src/content/drill/<domain>.json`(온톨로지에서 내보낸 것)이고 렌더가 `generated/<domain>-drill.json` 을 만든다.

/**
 * @typedef {{ domain: string, path: string, title: string, area: string, card: string, module: string }} DrillPage
 * `area` 는 머리 줄 · 카드의 분야 이름, `card` 는 아틀라스 첫 화면 카드의 한 줄 설명.
 * `module` 은 그 페이지 파일(src/pages/tech/<module>.tsx) — 프리렌더가 빌드 매니페스트에서 청크를 찾아 미리 받게 한다.
 */

/** @type {DrillPage[]} */
export const DRILL_PAGES = [
  {
    domain: 'search',
    path: '/tech/search',
    title: '검색 아키텍처',
    area: '검색',
    card: '콘텐츠 이해부터 서빙까지, 검색 시스템을 단계별로 따라가며 개념과 이 서비스의 적용 상태, 코드를 살펴봅니다.',
    module: 'SearchArchitecturePage',
  },
  {
    domain: 'recommendation',
    path: '/tech/recommendation',
    title: '추천 아키텍처',
    area: '추천',
    card: '행동 신호가 추천 목록이 되기까지, 후보 생성 · 랭킹 · 재정렬 · 서빙 · 실험을 단계별로 살펴봅니다.',
    module: 'RecommendationArchitecturePage',
  },
  {
    domain: 'commerce-order',
    path: '/tech/order',
    title: '주문 · 결제 아키텍처',
    area: '주문 · 결제',
    card: '주문서 한 장이 결제 · 이행 · 정산까지 가는 과정을 사가 · 결제 결과 미상 · 원장 단계로 나눠 살펴봅니다.',
    module: 'OrderArchitecturePage',
  },
  {
    domain: 'ads',
    path: '/tech/ads',
    title: '광고 아키텍처',
    area: '광고',
    card: '광고 요청 하나가 노출 · 클릭 · 정산이 되기까지, 자격 · 경매 · 무효 트래픽 방어 · 원장을 단계별로 살펴봅니다.',
    module: 'AdsArchitecturePage',
  },
  {
    domain: 'commerce-catalog',
    path: '/tech/catalog',
    title: '상품 · 재고 아키텍처',
    area: '상품 · 재고',
    card: '상품 등록부터 장바구니 · 재고 예약 · 혜택 보류까지, 판매자 입점 · 잠금 · 창고 선택 · 쿠폰을 단계별로 살펴봅니다.',
    module: 'CatalogArchitecturePage',
  },
];

/** IT 개념 사전 GNB — 개념 지도(사전 첫 화면), 드릴다운 페이지들, 홈. 첫 화면과 드릴다운 페이지가 같은 줄을 쓴다 */
export const DRILL_NAV = [
  { label: '개념 지도', href: '/tech' },
  ...DRILL_PAGES.map((p) => ({ label: p.title, href: p.path })),
  { label: '홈', href: '/' },
];

/** @param {string} domain */
export function drillPage(domain) {
  const page = DRILL_PAGES.find((p) => p.domain === domain);
  if (!page) throw new Error(`드릴다운 페이지가 없다: ${domain}`);
  return page;
}
