<!-- source: ranking/domain/src/main/kotlin/com/kgd/ranking/domain/cafe/model/CafeAlternativeMilk.kt, ranking/feature/src/main/kotlin/com/kgd/ranking/presentation/controller/CafeDrinkController.kt, portal-fe/src/pages/rank/cafeMilkOptions.ts -->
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
