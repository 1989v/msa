<!-- source: ranking/domain/src/main/kotlin/com/kgd/ranking/domain/cafe/model/CafeAlternativeMilk.kt, ranking/feature/src/main/kotlin/com/kgd/ranking/presentation/controller/CafeDrinkController.kt, portal-fe/src/pages/rank/cafeMilkOptions.ts, portal-fe/src/pages/rank/CafeMilkBrandResults.tsx, portal-fe/src/pages/rank/CafeOfficialMenu.tsx, portal-fe/src/pages/rank/cafeNamedMenus.ts -->
# 대체 우유 변경 조건

`GET /api/v1/ranking/cafe/drinks`, `GET /api/v1/ranking/cafe/drink-names/compare`의 선택 쿼리와
`POST /api/v1/ranking/cafe/nearby-search`의 선택 본문 필드 `milkOption`은
`lactose-free`, `soy`, `almond`, `oat` 중 하나다. 다른 값은 400이다.
값을 지정하면 `verifiedAlternativeMilk=true` 없이도 해당 우유로 변경 가능한 메뉴만 조회한다.
기존 `verifiedAlternativeMilk=true`만 지정한 주소는 네 종류 중 하나라도 확인된 메뉴를 조회한다.
두 조건을 함께 쓰면 `milkOption`으로 좁힌다. 둘 다 생략하면 우유 변경 조건을 적용하지 않는다.

변경 가능 근거는 공식 상품 URL, 브랜드, 레시피 키, 온도, 사이즈, 원문 용량이 모두 일치해야 한다.
공식 메뉴 근거의 `verified` 상태와 해당 대체 우유 옵션을 함께 요구한다.
저지방만 제공하는 메뉴, 원래 대체 우유를 쓰는 `native` 메뉴, `unavailable` 메뉴, 미확인 메뉴는 제외한다.
이 조건은 SQL count와 페이지 처리 전, 브랜드·메뉴 묶기 전, 주변 지점·지도·집계 생성 전에 적용한다.
조건과 다른 명시 선택키는 주변 검색에서 400으로 거부하며 다른 레시피로 몰래 대체하지 않는다.

브랜드 공통 안내나 메뉴 이름으로 특정 메뉴의 변경 가능 여부를 추정하지 않는다.
이번 변경은 근거 목록에 긍정 자료를 추가하지 않는다. 매장별 옵션 제공과 재고도 확인된 것으로 표시하지 않는다.
화면의 영양정보는 기본 레시피 값이다. 상세 화면의 기존 공식 참고 메뉴 선택과 미공개 수치 처리도 유지한다.
소스·토핑에 우유가 포함될 수 있음을 알리며, 의료상 적합성을 보장하지 않는다.

재검증 대상: `CafeMilkEvidenceTest`, `CafeDrinkServiceTest`, `CafeNearbyServiceTest`,
`cafeMilkOptions.test.ts`, `cafeUrl.test.ts`, `CafePage.test.tsx`, `CafeQuickCompare.test.tsx`, `CafeNearby.test.tsx`.

## 공식 메뉴 안내와 기본 영양정보 (2026-12-09)

전국·주변 우유 필터의 브랜드 묶음은 현재 `named-product-statement`를 별도 대안으로 보여준다.
같은 브랜드와 정확히 같은 메뉴명의 기본 레시피만 연결한다. 공백과 명시된 온도·크기 장식만
제거하며 녹차/말차 별칭이나 맛 이름으로 다른 메뉴를 연결하지 않는다.
공식 메뉴가 있는 브랜드를 앞에 두고, 확인 레시피 수와 공식 메뉴 안내 수를 구분한다.
기본 레시피는 실제 온도·크기 선택, 선택한 제공량 기준의 당류·카페인·칼로리와 실제 상세 URL을
제공한다. 메뉴별 온도·크기 변경 가능 여부와 변경 후 영양정보는 미확인으로 명시하고
확인 레시피의 순위·최저값·수량에는 포함하지 않는다. 주변 매장 판매·재고도 추정하지 않는다.

당류·카페인·칼로리 한도와 카페인 상태 조건은 변경 후 자료가 필요하므로 이 안내를
조건 일치 결과에서 제외한다. 브랜드·검색어는 근거 메뉴에, 온도·크기·종류는 기본 레시피에
적용한다. 기존 drinks API를 브랜드+메뉴로 최대 8회, 각 200행까지만 조회한다.
자동 추가 페이지 조회 없이 5분 캐시를 공유하며 매장 안내와 과거 근거는 기본 메뉴를 조회하지 않는다.
API와 데이터의 우유 변경 검증 계약은 그대로 유지한다.

| 자리 | 코드에서 확인한 동작·상태 | 문구 |
|---|---|---|
| 기본 레시피 선택 | 실제 레시피 키를 선택해 수치와 상세 링크를 함께 변경 | 크기·온도 |
| 기본 레시피 링크 | 선택한 실제 메뉴 상세로 이동, 목록 복귀 위치 보존 | 메뉴명 HOT/ICE 기본 레시피 상세 › |
| 대안 브랜드 링크 | 해당 브랜드 페이지와 섹션으로 이동 | 브랜드명 |
| 기본 레시피 로딩/실패 | 해당 메뉴 조회의 pending/error | 기본 레시피 영양정보를 불러오는 중입니다. / 기본 레시피 영양정보를 불러오지 못했습니다. |
| 우유 모드 수량 | 확인 레시피와 공식 메뉴 안내를 별도로 셈 | 온도·크기별 우유 변경 확인 레시피 N개 · 공식 메뉴 안내 M개 |

회귀: `CafeMilkBrandResults.test.tsx`, `cafeNamedMenus.test.ts`, `CafeQuickCompare.test.tsx`,
`CafePage.test.tsx`, `CafeNearby.test.tsx`.
