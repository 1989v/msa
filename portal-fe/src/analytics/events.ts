/** 이벤트 모델 — 서버의 `EntityType`/`EventAction` 과 문자열이 같아야 한다 (ADR-0095). */

export type EntityType =
  | 'ATTRACTION'
  | 'PRODUCT'
  | 'POST'
  | 'GAME'
  | 'PAGE'
  | 'SEARCH'
  | 'CONCEPT'
  | 'DEAL_OFFER'
  | 'SERVICE';
export type EventAction = 'IMPRESSION' | 'CLICK' | 'SEARCH' | 'SESSION_START';

/** 화면 종류 — 화면마다 고유한 상수. 새 화면을 붙이면 여기에 추가한다. */
export type ScreenType =
  | 'PLACE_HUB'
  | 'PLACE_REGION'
  | 'ATTRACTION_DETAIL'
  | 'UNIFIED_SEARCH'
  /** place 호스트 부팅 — 탭 세션의 첫 진입(유입 기록). 착지 화면은 payload 의 `landingType` 이 말한다 */
  | 'PLACE_ENTRY'
  /** 내 찜 — 묶음 공유 계측만 보낸다 */
  | 'FAVORITES'
  /** 카페 음료 비교의 화면들. 무엇을 보내고 무엇을 보내지 않는지는 `pages/rank/cafeTracking.ts` 가 정한다 */
  | 'CAFE_HOME'
  | 'CAFE_RESULTS'
  | 'CAFE_DETAIL'
  | 'CAFE_NEARBY'
  | 'CAFE_SAVED'
  | 'CAFE_MY'
  | 'CAFE_FILTER';

/** 섹션 고유 id — 같은 화면 안에서 유일해야 한다. */
export type SectionId =
  | 'ATTRACTION_LIST'
  | 'NEARBY_ATTRACTIONS'
  | 'AMENITY_CAROUSEL'
  /** 관광지 상세 — 같은 시군구·유형·분류의 가까운 곳 (색인이 미리 계산해 둔 목록) */
  | 'SAME_CATEGORY_NEARBY'
  /** 관광지 상세 — 다른 시도의 비슷한 곳 (오프라인 임베딩 유사도, 색인이 싣는 목록) */
  | 'SIMILAR_ELSEWHERE'
  /** 관광지 상세 — 여기 온 사람들이 함께 간 곳 (관광공사 연관 관광지 중 우리 관광지로 이어진 것, 색인이 싣는 목록) */
  | 'RELATED_PLACES'
  /** 관광지 상세 — 반경 안 끝나지 않은 행사 (화면이 검색 API 로 그린다) */
  | 'NEARBY_EVENTS'
  /** 관광지 상세 — 반경 안 숙박. 편의시설 캐로셀에서 옮겨 온 몫이다 */
  | 'NEARBY_STAYS'
  /** 지역 허브 — 그 지역의 이번 달 행사 */
  | 'REGION_EVENTS_THIS_MONTH'
  /** 통합 검색의 타입 묶음. 어느 타입인지는 `entityType`, 묶음 순서는 `sectionIndex` 가 갖는다 */
  | 'SEARCH_GROUP'
  /**
   * 선택 뒤 후속 행동 — 관심 신호가 아니라 인기 집계에서 뺀다. 노출을 보내지 않는다.
   * 서버 `AggregateAttractionPopularityUseCase.POST_SELECTION_SECTIONS` 와 한 몸
   */
  | 'MAP_LINK'
  | 'FAVORITE'
  /**
   * 구글맵 길찾기 링크. 위치는 payload `source`(`'action_bar'` = 상세 하단 행동 바, 없음 = 행동 줄)가 갖는다 —
   * 중복 키에 payload 가 없어 view 당 첫 위치만 남는다
   */
  | 'DIRECTIONS'
  /**
   * 공유 채널 버튼(복사·Web Share·X·LinkedIn). 채널은 payload 가 갖는다 — 중복 키에 채널이 없어
   * 같은 view·대상의 두 번째 채널은 버려진다(채널 분포는 view 당 첫 채널). 위치는 `DIRECTIONS` 와 같은
   * payload `source` 규칙이다(view 당 첫 위치)
   */
  | 'SHARE'
  /**
   * 전화 링크(행동 줄·하단 행동 바, 위치는 payload `source`) — 선택 뒤 행동이라 집계 제외, 노출 없음.
   * 중복 키에 payload 가 없어 view 당 첫 건만 남는다 — 지표는 「전화를 누른 view 비율」로 읽는다
   */
  | 'PHONE'
  /**
   * 상세 절 이동 줄(payload `target`: summary·access·info·nearby) — 선택 뒤 행동이라 집계 제외, 노출 없음.
   * view 당 첫 건만 남는다(두 번째 이동은 다른 target 이어도 버려진다) — 지표는 「이동을 쓴 view 비율」이다
   */
  | 'SECTION_JUMP'
  /** 지도 레이어 핀 — 노출 없는 클릭, 인기 집계 포함 */
  | 'MAP_OVERLAY';

/** 화면 안 어느 섹션에 놓인 대상 — 섹션을 빠뜨리면 컴파일이 막는다. */
export interface PlacedItem {
  entityType: EntityType;
  entityId: string;
  screenType: ScreenType;
  /** 그 화면의 주체. 상세면 그 관광지 id. */
  screenRef?: string;
  sectionId: SectionId;
  /** 화면 안 섹션 순서 — 배치가 바뀌어도 그때 값이 남아야 비교가 된다. */
  sectionIndex?: number;
  /** 섹션 안 순서. 캐로셀 내 위치를 포함한다. */
  itemIndex?: number;
  /**
   * 행마다 다른 부속 값. 컬럼으로 펴지 않는 것만 넣는다 — 통합 검색의 「이해된 타입」·묶음별 건수처럼
   * 대상마다 모양이 달라 정규 컬럼으로는 nullable 만 늘어나는 값 (ADR-0095 · ranking `payload` 와 같은 선택).
   */
  payload?: Record<string, unknown>;
}

/** 화면 그 자체가 대상 — 세션 시작처럼 섹션이 없다. 섹션 키를 주면 컴파일이 막는다. */
export interface PageItem {
  entityType: 'PAGE';
  entityId: string;
  screenType: ScreenType;
  screenRef?: string;
  sectionId?: never;
  sectionIndex?: never;
  itemIndex?: never;
  payload?: Record<string, unknown>;
}

export type TrackedItem = PlacedItem | PageItem;

export type TrackedEvent = TrackedItem & {
  action: EventAction;
  viewId: string;
  occurredAt: number;
};
