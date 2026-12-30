# ADR-0062 — SEO / AEO / 검색 유입 설계 (전 호스트)

- Status: Accepted (2026-08-07, 2026-08-19 place·포털·AEO 로 확장, 2026-08-22 §8 개정 — 상세 선별 프리렌더, 2026-09-10 §13 — 셸이 색인을 오염시키던 세 경로, §14 — AEO 저자·이용안내·원천 마크업, §15 — 소셜 카드, §16 — /tech 분류별 용어집, §17 — 양방향 그래프·게임 카드 폴백; 2026-09-30 §8 관광지 상세 선별 프리렌더는 ADR-0103 서버 렌더로 대체 — 지역 프리렌더는 유지)
- Date: 2026-08-07
- Relates: ADR-0058(FE 통합), ADR-0059(게임 플랫폼), ADR-0064(이력서 게이트), ADR-0065(K-관광), ADR-0066(서비스 런처), ADR-0019(K8s 전환)

## Context

`game.1989v.com` 에 브라우저 게임 28종(PUBLISHED)이 서비스 중이지만 검색 유입 경로가 사실상
막혀 있었다. 실측(2026-08-07, `portal-fe` main):

| 항목 | 상태 |
|---|---|
| 렌더링 | Vite CSR SPA — `index.html` 한 벌, nginx `try_files $uri /index.html` |
| 타이틀 | 전 페이지 동일(`kgd.dev — 풀스택 백엔드 엔지니어 포털`). `document.title` 세팅 코드 0건 |
| 게임 상세 | 제목·설명·평점·태그가 전부 런타임 API — 초기 HTML 에 텍스트 0바이트 |
| robots / sitemap | 없음 |
| 구조화 데이터 | 없음 |
| i18n | `titleEn`/`descriptionEn` 시드는 있으나 `localStorage` 로만 전환 → 영문 콘텐츠에 URL 이 없어 색인 불가 |
| 원시 게임 프레임 | `/games/<slug>/index.html` 이 `<title>` 만 있는 상태로 크롤 가능 → 상세 페이지와 색인 경합 |

초기 HTML 에 콘텐츠가 없으면 자바스크립트 수집·렌더링에 의존하게 되고, 메신저 언퍼러에는
게임 정보가 전달되지 않는다. 네이버도 SPA 수집·색인을 지원하지만 주요 HTML 은 서버에서
렌더링할 것을 권장한다. 따라서 검색 수집과 공유 미리보기 모두 초기 HTML 에 게임 정보를
제공하는 설계를 유지한다. (2026-10-11 설명 정정: [네이버 공식 가이드](https://searchadvisor.naver.com/guide/seo-advanced-javascript))

## Decision

### 1. 빌드타임 프리렌더 + 런타임 메타 (이중화)

`vite build` 산출물의 `dist/index.html` 을 틀로 삼아 게임 페이지별 정적 HTML 을 찍는다
(`portal-fe/scripts/prerender-seo.mjs`). 자산 태그(`script`/`modulepreload`/`stylesheet`)를
그대로 물려받으므로 SPA 는 정상 부팅하고, React 가 마운트되면 `#root` 본문을 교체한다.

```
dist/prerender/_hosts/<host>[.en].html       →  호스트별 루트 (게임 허브 / place 허브 / 포털)
dist/prerender/{tech,portfolio,shop}.html    →  apex 정적 페이지
dist/prerender/games/index.html              →  /games
dist/prerender/games/genre/<genre>.html      →  장르 랜딩 9종
dist/prerender/games/<slug>.html             →  게임 상세
dist/prerender/en/games/**                   →  게임 영문 전량
dist/prerender/(en/)?attractions/<id>.html   →  관광지 상세 — 개요 있는 문서만, 상한 아래 (§8 개정)
dist/prerender/(en/)?regions/<code>.html     →  지역 상세 양언어 (§8 개정)
dist/seo/<host>/robots.txt                   →  호스트별 크롤 정책
dist/seo/<host>/sitemap*.xml                 →  호스트별 sitemap (place 는 인덱스 + 분할)
dist/seo/<host>/llms.txt                     →  호스트별 AEO 진입 문서
```

nginx 가 정확히 매칭되는 프리렌더 파일이 있으면 그것을, 없으면 기존처럼 SPA 셸을 준다.
SPA 내부 전환은 `src/seo/useSeo.ts` 훅이 같은 메타를 갱신한다.

**카피는 `src/seo/copy.mjs` 단일 원본**이다. 빌드 스크립트(Node)와 런타임(TS)이 같은 문자열을
만들어야 색인 결과와 탭 타이틀이 어긋나지 않아, TS 가 아닌 순수 JS 로 두고 양쪽에서 import 한다
(`tsconfig.app.json` 의 `allowJs`).

### 2. URL 로 승격하는 상태 — 언어와 장르만

| 상태 | URL 승격 | 근거 |
|---|---|---|
| 언어 | `/games/<slug>` (ko) ↔ `/en/games/<slug>` (en) | 영문 콘텐츠에 주소가 없으면 색인 자체가 불가 |
| 장르 | `/games/genre/puzzle` | "무료 퍼즐게임" 류 카테고리 키워드의 착지점 |
| 정렬(인기/신작/평점) | ✗ | 같은 목록의 재배열 — 중복 콘텐츠 |
| 태그 | ✗ | 장르와 크게 겹쳐 얇은 페이지가 양산됨 |

장르 필터는 `<button>` 에서 `<Link>` 로 바꿨다. 크롤러는 버튼 클릭을 따라가지 못한다.

### 3. canonical 은 `game.1989v.com` 하나로

apex 의 `/games/*` 는 이미 게임 호스트로 리다이렉트하고(ADR-0059), 프리렌더 페이지는 어느
호스트로 서빙되든 canonical 로 게임 호스트를 가리킨다. hreflang 은 ko/en/x-default 3쌍이며
x-default 는 영문 — 비한국어권이 기본 트래픽이라는 판단이다.

### 4. 원시 게임 프레임은 `noindex, follow`

`/games/<slug>/index.html` 은 상세 페이지가 iframe 으로 물고 있는 소스다. 단독 색인되면
설명·평점·내부링크가 없는 얇은 페이지가 상세 페이지와 경합한다. nginx 가 헤더로 막는다
(50개 파일을 각각 고치지 않는다):

```nginx
location ~ ^/games/[a-z0-9][a-z0-9-]*/index\.html$ {
    add_header X-Robots-Tag "noindex, follow";
}
```

robots.txt 에서 `Disallow` 하지 **않는다** — 크롤이 막히면 `noindex` 헤더 자체를 못 읽는다.

### 5. 호스트별 robots / sitemap

portal-fe 한 벌이 `1989v.com` 과 `game.1989v.com` 을 동시에 서빙하므로 `$host` 로 가른다.
sitemap 은 호스트 경계를 넘지 않아야 Search Console 이 그대로 받는다.

```nginx
location = /robots.txt  { try_files /seo/$host/robots.txt /seo/1989v.com/robots.txt =404; }
location = /sitemap.xml { try_files /seo/$host/sitemap.xml =404; }
```

이 블록들에는 **`Cache-Control` 을 반드시 명시한다.** 비워 두면 Cloudflare 가 기본 4시간을
붙여, 배포가 끝난 뒤에도 엣지가 옛 robots 를 계속 내보낸다. 2026-08-20 deal 호스트를 새로
붙였을 때 `cf-cache-status: HIT` · `age: 1979` 로 apex 폴백 robots 가 계속 나갔고, PoP 마다
캐시 나이가 달라 응답이 요청마다 갈리는 바람에 파드 혼재로 오진했다. 크롤러가 자주 읽는
파일이 아니라 짧은 TTL(300s)의 비용은 사실상 없다.

가상여행 페이지(place 의 디오라마, game 의 산책 · 쉼터)는 라우터에도 카탈로그에도 없는 정적 HTML 이라
`src/pages/spaces/experiences.mjs` 의 목록에서 호스트별 sitemap 으로 보낸다. 디오라마는 모든 호스트가 같은 파일을
내므로 빌드가 place 주소를 canonical 로 넣는다. `public/dioramas` 에 HTML 을 더하고 목록에 안 적으면 테스트가 막는다.
구글봇은 파일마다 압축을 푼 크기로 앞 2MB 까지만 읽으므로
([Googlebot](https://developers.google.com/search/docs/crawling-indexing/googlebot)), 이를 넘는 디오라마 HTML 은 빌드가
뷰어 스크립트를 옆 파일로 빼고, 그래도 넘으면 빌드를 세운다.

게임 sitemap 은 142 URL(허브 2 + 장르 18 + 상세 122, 2026-08-19 기준 61종 × 2언어)이었으며,
각 URL 에 `xhtml:link` hreflang 대체 주소를 붙인다.
2026-10-12 보완: 홈페이지 `lastmod` 는 실제 FE 소개 변경일과 목록 콘텐츠 날짜의 최신 유효일이다.
고유 안내가 있는 대표3상세는 실제 안내 변경일과 API `contentUpdatedAt`/`releasedAt`의 최신 유효일,
비대상 상세는 기존 `contentUpdatedAt` 우선·`releasedAt` 폴백이다. API timestamp는 기존UTC 날짜변환을 유지한다.
빌드 날짜로 전체 URL을 갱신하지 않는다. [범위·검증](../specs/2026-10-12-webgame-discovery/README.md).

### 6. 구조화 데이터

| 페이지 | schema.org |
|---|---|
| 게임 상세 | `VideoGame` (+ 평점이 있으면 `aggregateRating`) + `BreadcrumbList` |
| 게임 허브 / 장르 | `CollectionPage` + `ItemList` (+ 허브는 `WebSite`) |
| 관광지 상세 | `TouristAttraction` (+ `PostalAddress` · `GeoCoordinates`) + `BreadcrumbList` |
| place 허브 | `CollectionPage` |
| 포털 루트 | `WebSite` + `SearchAction` |

`CollectionPage` 는 소속 사이트를 인자로 받는다 — 기본값(게임)이 새면 place 페이지가
`1989v 게임` 소속으로 선언된다.

`aggregateRating` 은 `ratingCount > 0` 일 때만 넣는다 — 0표에 별점을 선언하면 리치 결과에서
스팸으로 취급된다.

### 7. og:image 는 래스터만

SVG 썸네일은 카카오톡·슬랙·X·페이스북 언퍼러가 렌더하지 못한다. `socialImage()` 가
`png/jpg/webp` 일 때만 `og:image` 를 내보내고, 아니면 `twitter:card=summary`(텍스트 카드)로
떨어뜨린다. place 의 관광지 사진은 TourAPI 원본(jpg)이라 그대로 쓴다.

### 8. place — 상세는 sitemap 전용, 프리렌더하지 않는다 (2026-08-19)

관광지는 국문 44,911건 · 영문 14,658건, 합계 **59,569 URL** 이다(무필터 조회의 10,000 은
OpenSearch 집계 상한이고 실제 규모가 아니다). 전량 프리렌더하면 9KB × 6만 = 540MB 가 이미지에
들어가 OCI 무료 범위 제약과 정면으로 부딪히고, 국문의 85% 는 개요가 없어 제목·주소뿐인 얇은
페이지가 대량 생긴다. 그래서 상세는 **라우트(`/attractions/:id`) + `useSeo` + sitemap** 으로만
연다. 구글은 렌더링 후 색인하고, 네이버·언퍼러는 상세를 못 보지만 그 손실을 감수한다.

- 정규 주소: `place.1989v.com/attractions/{id}` · 영문 `place.1989v.com/en/attractions/{id}`
  (경로에 `attractions` 를 남겨 영문 키워드를 URL 에 싣는다)
- **hreflang 을 걸지 않는다.** TourAPI 가 국문/영문을 별도 콘텐츠로 관리해 같은 장소라도
  id·contentId 가 다르다(경복궁 ko 126508 / en 264337). 짝을 알 수 없으므로 잘못된 대체 주소를
  선언하느니 생략한다. 허브(`/` ↔ `/en`)만 진짜 번역쌍이라 거기에만 붙인다
- 문서의 `lang` 필드가 SEO 기준이다 — `/en/attractions/{국문id}` 처럼 어긋난 주소가 들어와도
  canonical 이 올바른 쪽을 가리킨다
- 열거는 지역코드 17개로 잘라 훑는다. 무필터는 상위 10,000 에서 잘리고 페이지 크기는 서버가
  100 으로 고정한다. 약 600회 요청 · 100초. 실패한 조각은 건너뛴다 — 일부가 빠진 sitemap 이
  sitemap 이 없는 것보다 낫다
- sitemap 은 파일당 20,000 URL 로 쪼개고 `sitemap.xml` 을 인덱스로 둔다(상한 50,000)
- 검색 목록 카드는 `<article onClick>` 에서 **`<a href>`** 로 바꿨다. 크롤러는 onClick 을
  따라가지 못하고, sitemap 에만 있고 내부 링크가 없는 URL 은 잘 크롤되지 않는다

**개정 (2026-08-31) — 개요 없는 문서는 색인하지 않는다.**
sitemap 은 `hasOverview` 인 문서만 싣고, 상세 화면은 개요가 비면 `noindex` 를 단다.

개요 없는 문서는 제목·주소·좌표뿐이라 본문이 없다. 그런 URL 이 36,092개(전체의 60%)로
도메인의 대다수를 차지했고, 2026-08-31 AdSense 심사가 사이트 전체를 **'가치가 별로 없는
콘텐츠'** 로 반려했다. 얇은 페이지를 크롤 예산 우선순위(`priority: 0.4`)로 낮추는 것만으로는
부족했다 — 색인에 들어가 있는 한 도메인의 정체를 만든다.

**지우는 것이 아니라 조건부로 여는 문이다.** 개요 수집 CronJob(ADR-0070)이 하루 약 2,300건씩
채우고 원천에 개요가 없는 건은 26건뿐이므로, 채워지는 대로 조건이 참이 되어 저절로 다시
실린다. 2026-08-31 기준 보유 23,643 / 59,735(39.6%), 국문이 26.0% 로 남은 대부분이다.

**행사는 정적 sitemap 에 싣지 않는다 (2026-10-02, ADR-0104).** 빌드 사이에 끝나므로 place 호스트 `/sitemap-places-events.xml` 을
search 가 요청 시점에 만들고, 종료 + 31일부터 상세가 `noindex` 다.

noindex 를 화면(`useSeo`)에서 다는 이유는 개요 없는 문서에는 프리렌더 HTML 이 없어서다
(위 §8 본문의 상한 정책). sitemap 에서 빼는 것만으로는 **이미 색인된 URL 이 빠지지 않는다** —
빼는 일은 noindex 가 한다.

**개정 (2026-08-22) — 개요 있는 상세만 선별 프리렌더한다.** "전량 프리렌더 금지"의 근거
두 가지(용량, 얇은 페이지) 는 개요 있는 문서에는 해당하지 않고, JS 를 실행하지 않는 AEO
크롤러(GPTBot·ClaudeBot·PerplexityBot — robots 에서 명시적으로 열어 둔)는 프리렌더 없이는
본문을 영영 못 본다. 그래서:

- **관광지 상세** *(2026-09-30 ADR-0103 으로 대체 — search 가 요청 때 서버 렌더하고 이 프리렌더는 제거됐다)*: 개요(`overview`) 있는 문서만, 사진 있는 쪽 우선, 언어당
  `SEO_PLACE_DETAIL_CAP`(기본 3,000 — 최악 ~9KB×6,000 ≈ 54MB) 아래에서
  `dist/prerender/(en/)?attractions/<id>.html` 로 찍는다. 메타 + `TouristAttraction`
  (+`alternateName`=원어 병기명) + breadcrumb + 읽히는 본문(h1·주소·개요·지역/주변 링크).
  개요 없는 나머지는 원 결정대로 sitemap 전용이다. hreflang 없음도 그대로다
- **지역 상세**: 건수>0 지역 전부 양언어(`(en/)?regions/<code>.html`). `TouristDestination`
  + 시군구/대표 관광지 내부 링크. hreflang 은 양언어에 실재하는 코드만 (sitemap 과 동일 규칙)
- **키는 경로다, `_hosts` 가 아니다** — §9 의 호스트 키는 호스트마다 내용이 갈리는 `/`·`/en`
  의 것이고, `/attractions/*`·`/regions/*` 는 어느 호스트로 오든 같은 place 콘텐츠에
  canonical 이 place 호스트를 가리킨다. nginx 는 프리렌더 파일을 먼저 찾고 없으면 SPA 폴백
  (`portal-fe/nginx.conf` 의 attractions|regions location)
- **열거 축을 구 areaCode → 법정동 sidoCode 로 교체.** 구 코드는 폐기 중이라 문서의 ~43% 에서
  비어 그 축의 샤딩은 그만큼을 sitemap 에서 누락시켰다. 시도 17개 정적 목록으로 훑는다
  (ADR-0071 의 지역 축과 일치, 10,000건 창 회피는 동일)

#### 개정 — 언어 대체 짝에만 hreflang (2026-10-09)

위 「hreflang 을 걸지 않는다」는 짝을 알 수 없어서였다. S1-8 실측(영문 300·수동 30쌍)으로 짝을 고르는 규칙이 생겨,
**그 규칙을 통과한 일대일 짝에만** 상세 hreflang 을 걸 수 있게 한다. 거는지 여부는 search:batch 설정
`search.alternate-pairs.enabled`(CronJob env `SEARCH_ALTERNATE_PAIRS_ENABLED`)가 정하고 **기본은 꺼짐**이다 —
꺼져 있으면 짝을 계산해 로그만 남기고 문서 `alternateId` 는 null 이라 hreflang 이 0건이다. 켜는 것은 사용자 승인 뒤 운영 30쌍
수동 확인과 함께 한다(2026-10-11 승인·켬 — 수동 재색인 `Alternate pairs: 2600`, 상세 SSR 과 portal-fe `f920457` sitemap 에 ko·en·x-default 확인). 되돌리면 재색인 뒤 portal-fe 를 다시 빌드해 sitemap 에서도 지운다. 나머지 상세는 지금처럼 없다.

- 규칙: googlePlaceId 같음 · 50m 이내 · 언어 중립 유형 같음(국 12 ↔ 영 76 등 대응표) · 영문 `titleLocal` 과 국문 표시명이
  NFKC·공백 제거·소문자화 후 같음 · 후보 간선이 양쪽 모두 하나뿐 · 양쪽 모두 개요 있음(noindex 아님). 행사·코스는 제외.
  placeId·거리·유형만으로는 관광특구 ↔ 놀이공원, 같은 아울렛의 다른 브랜드가 이어졌다(S1-8 #19~#22) — 제목 조건이 그것을 막는다.
- 계산은 재색인 1차 패스의 search:domain 순수 함수(`AlternateLanguagePairer`), 결과는 문서 필드 `alternateId`.
  SSR·하이드레이션·sitemap 이 같은 헬퍼 값을 쓴다(x-default = 영문, 허브와 같은 규칙).
- 검증: S1-8 30쌍 오라클에서 짝 16 · 오탐 0. 운영 AC 는 「상호 참조·양쪽 색인 대상 위반 0」.
- 감수: placeId 가 없거나 서로 다른 짝·대표점이 50m 를 넘는 긴 시설은 놓친다(재현율 손실, 오연결 아님).
- `/en/attractions/{국문id}` 같은 어긋난 주소에서도 문서 `lang` 기준으로 ko·en 을 정한다(위 canonical 규칙과 같다).

#### 개정 — 핵심 sitemap 분리·noindex 헤더·언어 어긋난 주소 301 (2026-10-10)

Googlebot 의 place 상세 크롤은 하루 약 17건이고 sitemap 은 6만 URL 이다. 크롤 수를 늘리는 것은 외부 신뢰의 몫이라,
이 개정은 **받은 크롤을 어디에 쓰게 할지**와 **같은 문서가 두 주소로 나가는 것**만 고친다.

- **핵심 sitemap**: `sitemap-places-core.xml` = 허브 항목(허브·지역·색인 켜진 랜딩·게시된 편집 페이지) + **티어 A** 상세
  (관광 분류 `SIGHT_CATEGORIES` · 개요 · 사진 · googlePlaceId 를 모두 가진 것, 판정은 `isTierA` 하나). 나머지 상세는
  `sitemap-places-{n}.xml`, 색인 순서는 core → 나머지 → 행사. `sitemap-places-hub.xml` 은 없어졌다. core 가 2만을 넘으면
  `sitemap-places-core-2.xml` 로 이어 쓴다. 상세가 1만 건 이상인데 티어 A 가 0이면 수신 필드가 빠진 것으로 보고 빌드를 세운다.
  place_id 만으로 가르지 않는 이유: 사진·place_id 를 가진 국문의 41% 가 쇼핑이다 — 갈림은 분류가 만든다.
- 상세 `lastmod` 는 `contentUpdatedAt` 의 날짜 부분(KST 문자열 앞 10자) → 없으면 `modifiedAt` → 둘 다 없으면 비운다.
  `isoDate` 를 거치지 않는다 — UTC 로 바꾸면 KST 자정 근처 시각이 하루 앞 날짜가 된다.
- **내부 링크 깊이**: 시군구 프리렌더에 대표 관광지 최대 10곳(티어 A 먼저, 개요 없는 문서 제외)을 싣는다. 전에는 시군구에서
  상세로 가는 링크가 0이라 시도 대표에 못 든 상세는 허브에서 3클릭 안에 닿지 않았다.
- **noindex 헤더**: 색인하지 않는 랜딩·편집 초안은 프리렌더가 `prerender/_noindex/` 아래에 쓰고, nginx `@place_noindex` 가
  `X-Robots-Tag: noindex, follow` 를 단다. 판단은 프리렌더 한 곳에만 있다(nginx 는 스위치를 모른다). `_noindex` 직접 경로는 404.
- **언어가 어긋난 상세 주소는 301**: `/en/attractions/{국문 id}` → `/attractions/{id}`(반대도 같다). 행선은 문서 자신의 canonical 이고
  영문 짝으로 보내지 않는다. Location 은 경로만, 301 에도 `Cache-Control: no-cache, must-revalidate` 를 단다 — 영구 캐시되면
  언어 판정을 고쳐도 되돌릴 수 없다. 렌더러와 같이 en 외 언어는 ko 로 보아 비교한다(정규화 없이 비교하면 이동이 돈다).

#### 개정 — 상세 sitemap 은 티어 A 만 · 빈 칸 제거 · 원천 개요를 뒤로 · 지역 링크 확대 (2026-10-28)

Search Console 기준 도메인 색인 90 / 미색인 63,454, place 상세 대부분이 「크롤링됨 - 현재 색인 미생성」이다. 구글은 사유를
주지 않으므로 아래는 추정에 대한 대응이다: 본문의 가장 긴 문단이 TourAPI 개요 원문(같은 원천을 쓰는 사이트에 똑같이 있다),
방문 요약에 「정보 없음」 줄이 여럿, 신뢰가 낮은 새 도메인이 6만 URL 을 알렸다.

- **상세 sitemap = 티어 A 이면서 방문 정보 칸(요금·이용시간·쉬는 날·주차·반려동물) 2개 이상**(`VISIT_FACTS_MIN`). 나머지 상세는
  sitemap 에서 빠진다 — noindex 는 아니고 지역 페이지 링크로 계속 닿는다. 시장 지도(`/attractions/{id}/market`)는 가게 배치가
  본문이라 예전 조건(개요)을 유지한다. `sitemap-places-{n}.xml` 에는 이제 시장 지도만 남는다.
- **방문 요약은 값 없는 칸을 줄째 뺀다**(화면·서버 렌더 공통, 골든 패리티 유지). 「불가」로 채우지 않는 규칙은 그대로고,
  「확인 상태」 칸은 늘 남는다.
- **서버 렌더 본문 순서**: 이 사이트가 만든 절(가는 법·방문 요약·지역 안 위치·같은 분류 가까운 곳) 뒤에 원천 개요·사진을 둔다.
  화면(SPA) 순서와 다르다 — JS 를 돌리지 않는 크롤러(네이버 Yeti 등)는 이 HTML 만 본다.
- **화면 정보 탭은 고르지 않은 탭도 DOM 에 `hidden` 으로 둔다** — 조건부로 그리면 JS 를 돌린 렌더 결과에서 무장애 상세가 사라졌다.
- **시군구 페이지에 「관광지 더 보기」 최대 40곳**을 대표 10곳 뒤에 싣는다(조회 크기 30 → 100).

### 9. `/en` 은 호스트로 가른다 (2026-08-19)

`location = /en` 이 호스트를 보지 않아 **place 영문 홈에 게임 허브 프리렌더가 나가고 있었다** —
canonical 까지 `game.1989v.com/en` 을 가리켜 place 영문 페이지가 통째로 오색인됐다. 루트(`/`)와
같은 규칙으로 `_hosts/$host.en.html` 을 먼저 찾게 고쳤다.

한 벌의 번들이 4개 호스트를 서빙하는 구조에서는 **호스트로 갈리는 경로마다 프리렌더도 호스트
키를 가져야 한다**. 경로만 보고 파일을 고르면 다른 서비스의 페이지가 새어 나간다.

### 10. AEO — llms.txt + AI 크롤러 명시 (2026-08-19)

답변형 검색에 인용되는 쪽이 이득이라고 보고 명시적으로 연다. robots.txt 에 GPTBot ·
OAI-SearchBot · ChatGPT-User · ClaudeBot · Claude-User · PerplexityBot · Google-Extended ·
Applebot-Extended 를 `Allow` 로 적는다 (기본 `*` 로도 열리지만, 의도를 기록으로 남긴다).

호스트마다 `/llms.txt` 를 둔다 — 게임은 전체 목록과 장르, place 는 데이터 규모·주소 형식·공개
API, 포털은 서비스 목록. **전량 열거는 sitemap 이 하고 llms.txt 는 "무엇을 어디서 보면 되는지"만**
짧게 적는다. 이력서 호스트는 llms.txt 도 sitemap 도 두지 않는다 (ADR-0064).

### 11. deal — 색인은 막되 크롤은 연다 (2026-08-20)

혜택 링크 허브는 P1 에서 색인 대상이 아니다 (ADR-0069 §6 — 링크 모음만 있는 상태로 색인되면
thin affiliate 판정을 자초하고 그 평가가 사이트 전체에 번진다). 다만 **막는 방식이 중요하다.**

robots.txt 로 크롤을 막으면 안 된다. 크롤러가 `noindex` 를 읽지 못해 URL 만 색인되고,
카카오톡·슬랙·X 언퍼러가 OG 카드를 못 만든다. 이 페이지의 유입은 SNS 공유라 OG 카드가 곧
트래픽이다. 그래서 **크롤은 열고 색인만 세 겹으로 막는다.**

| 계층 | 수단 |
|---|---|
| 응답 헤더 | nginx `map $host $host_robots_tag` → `noindex, follow` |
| HTML | 프리렌더가 `<meta name="robots" content="noindex, follow">` 를 심는다 |
| 런타임 | `dealHubMeta()` 의 `noindex: true` 를 `useSeo` 가 적용 |

헤더 하나에 걸어두면 프록시 한 단만 잘못 끼어도 사라지는데, 색인은 한 번 뚫리면 되돌리는 데
몇 주가 걸린다. 되돌리기 비용이 비대칭이면 중복이 낭비가 아니다.

**아웃바운드 리다이렉터 `/go/{slug}` 는 별도로 막는다.** robots.txt 의 `Disallow: /go/` 를
무시하는 수집기가 있고, 공유되는 주소라 외부에서 발견되기도 쉽다. 색인되면 제휴 트래킹 URL 이
검색결과에 노출되고 302 를 따라간 링크 신호가 제휴사로 넘어가므로, 응답에
`X-Robots-Tag: noindex, nofollow` 를 직접 붙인다 (`DealRedirectController`). 이 경로는 ingress 가
gateway 로 보내 portal-fe nginx 를 거치지 않으므로 헤더를 백엔드가 붙여야 한다.

sitemap 과 llms.txt 는 두지 않는다 — 색인하지 않기로 한 면을 답변형 검색에 밀어 넣는 것은
모순이다.

**개정 (2026-08-24) — 세 계층을 전부 풀었다.** ADR-0069 개정에 따라 deal 은 색인 대상이 되었다.
`map $host $host_robots_tag` 에서 행을 지우고, `dealHubMeta()` 의 `noindex` 를 없애고,
프리렌더 허브에서 `noindex` 인자를 뺐다. deal 호스트에도 sitemap.xml(허브 한 장)과 llms.txt 를
둔다. **유지되는 것은 `/go/` 두 겹**이다 — robots.txt 의 `Disallow: /go/` 와
`DealRedirectController` 의 `X-Robots-Tag: noindex, nofollow`. 리다이렉터 색인 차단은 색인 개방과
무관한 축이라 함께 풀리지 않는다.

### 12. SPA 셸에 고정 canonical 을 두지 않는다 (2026-08-24)

`portal-fe/index.html` 의 `<!--seo:start-->` 블록은 **프리렌더 파일이 없을 때만** 그대로 나간다.
apex 루트조차 `_hosts/1989v.com.html` 이 받으므로, 이 블록이 서빙되는 경우는 폴백뿐이고
거기에 적힌 고정 주소는 **항상 틀린다.**

실제로 `https://1989v.com/` 이 적혀 있었고, §8 의 프리렌더 상한(언어당 3,000) 밖에 있는 관광지
약 5만 URL 이 전부 그 canonical 을 받았다. 서치콘솔은 이를 「적절한 표준 태그가 포함된 대체
페이지」로 분류했다 — 2026-08-24 실측 91건, 「크롤링됨 - 현재 색인이 생성되지 않음」 43건 중
상당수도 같은 원인이다.

**셸에서 `canonical` 과 `og:url` 을 지웠다.** 비워 두면 크롤러가 요청 주소로 자기참조하고,
JS 를 실행하는 크롤러는 `useSeo` 가 심는 정확한 값을 받는다. 프리렌더된 페이지는 `metaTags()` 가
canonical 을 항상 넣으므로 영향이 없다.

이 사건의 교훈은 §9 와 같다 — **한 벌의 셸이 여러 호스트·수만 경로를 서빙하는 구조에서
"어느 페이지에나 맞는 기본값"은 존재하지 않는다.** 모르는 것은 비워 두는 쪽이 틀린 값을 적는
것보다 항상 낫다. 이 원칙은 `useSeo` 가 canonical 을 **지우지도 않는** 이유와 짝을 이룬다
(값 없음 = "이 화면이 아직 모른다", 정규 주소가 없다는 뜻이 아니다).

남는 문제는 그대로다: 프리렌더 상한 밖의 URL 은 무 JS 크롤러에게 여전히 본문이 없다. 그쪽은
개요 백필(ADR-0070)이 쌓여 프리렌더 대상이 늘어나는 것으로 푼다 — canonical 수정은 **잘못된
신호를 없앨 뿐 콘텐츠를 만들지 않는다.**

### 13. 한 벌의 셸이 색인을 오염시키던 세 경로를 막는다 (2026-09-10)

외부 진단을 받아 전 호스트의 응답을 실측했다. 태그(메타·OG·JSON-LD·llms.txt)는 문제가 아니었고,
**같은 번들이 7개 호스트를 서빙한다는 구조**가 세 곳에서 새고 있었다.

**(1) 없는 주소가 200 + 옛 브랜드로 나갔다.** `App.tsx` 에 catch-all 라우트가 **없어서**
알 수 없는 경로는 `<Routes>` 가 아무것도 그리지 않았고, nginx 는 SPA 폴백이라 200 을 준다.
그래서 남는 것은 셸의 기본 메타뿐이었는데 그 제목이 옛 도메인 이름(`kgd.dev — IT 개념 사전 ·
백엔드 포트폴리오`)이었다. 폴백은 프리렌더 없는 모든 경로가 지나는 자리라, 그 한 줄이
**사이트에서 가장 많이 색인된 제목**이 되어 있었다 (실측: `game.1989v.com/nonexistent-xyz`,
`place.1989v.com/quant/` 모두 200 + 이 타이틀 + canonical 없음).

- 셸의 메타를 우산 브랜드(`1989v`)로 바꿨다. 호스트를 특정하는 문구를 두지 않는다 — §12 와 같은 이유다
- `NotFoundPage` 를 만들고 `path="*"` 에 걸었다. **서버가 상태 코드를 못 바꾸는 자리라
  `noindex, follow` 가 그 일을 대신한다**

**(2) 서브도메인이 apex 전용 화면을 그대로 서빙했다.** `game.1989v.com/shop` 이 스토어를
200 으로 열었다. canonical 은 apex 를 가리키지만 **canonical 은 보조 수단이지 대체재가 아니다** —
크롤 예산은 이미 쓰이고 검색결과에 그 호스트의 결과로 섞여 나온다. nginx `map $host $apex_only_host`
로 갈라 `/tech`·`/portfolio`·`/shop`·흡수 sub-app 은 서비스 호스트에서 **301 → apex** 한다.
`/privacy` 만 예외로 모든 호스트에서 연다 — 어느 호스트로 들어와도 방침이 그 자리에서 열려야 한다.

**(3) 하이드레이션이 구조화 데이터를 한 벌 더 붙였다.** `useSeo` 는 `[data-seo-multi]` 가
붙은 태그만 지우고 다시 심는데, **미리 심어 두는 쪽(프리렌더·블로그 서버 렌더)이 그 표시를 안
달고 있었다.** 결과는 렌더 후 JSON-LD 4개 — 게임 상세 `VideoGame ×2 + BreadcrumbList ×2`,
관광지 상세·블로그 글도 같은 모양이고 hreflang 도 두 벌이었다. 관광지는 **두 breadcrumb 의
내용까지 달라서**(프리렌더 `…›서울특별시›경복궁` / 클라이언트 `…›경복궁`) 검색엔진이 어느 쪽을
쓸지 임의로 골랐다.

표시 문자열은 `copy.mjs` 의 `SEO_MULTI_ATTR` 이 단일 원본이고 `BlogMetaRenderer` 가 같은 값을
상수로 갖는다. 대상은 프로세스가 달라 import 할 수 없으므로 **검사가 그 짝을 지킨다**
(`BlogMetaRendererTest`, `prerenderPlace.test.ts` — 표시 없는 `ld+json`/`alternate` 가 하나라도
있으면 빨간불).

**중복을 없애면 클라이언트가 이기므로, 클라이언트가 프리렌더만큼 알아야 한다.**
관광지 breadcrumb 의 지역 단계가 그 예다 — 검색 응답에 `sidoCode` 가 없어 클라이언트는 지역을
몰랐고, 프리렌더는 시도 샤드로 훑기 때문에 알았다. 인덱스와 도메인 모델에는 `ldongRegnCd` 가
이미 있었으므로 응답 DTO 에 실었다. `modifiedAt` 도 같은 상태였고 place sitemap 의 `lastmod` 가
그것을 쓴다.

**배포 순서가 있다: search → portal-fe.** 뒤집으면 응답에 `sidoCode` 가 없는 창 동안 관광지
breadcrumb 이 지역 단계를 잃는다 (실측으로 재현했다). 주소 문자열로 지역을 추측하는 폴백은
두지 않았다 — 원천을 고칠 수 있는데 임시방편을 얹으면 그것이 남는다.

**(4) blog·deal·rank 가 사이트 그래프에서 고립돼 있었다.** sitemap 은 호스트 경계를 넘지 못하고
(§5), apex 홈 프리렌더 본문과 루트 `llms.txt` 에는 game·place 만 있었다. apex 에서 그 호스트로
가는 길이 **한 줄도 없었다.** 둘 다 색인 대상 호스트 전부를 싣도록 고쳤다 (resume 제외 — ADR-0064).

### 14. AEO — 저자를 하나로 묶고, 답이 HTML 에 있게 한다 (2026-09-10)

답변형 검색은 **정답 문장이 HTML 에 그대로 있는 페이지**를 인용한다. 그 기준으로 세 가지를 고쳤다.

**저자가 세 사람이었다.** 게임은 `Organization "kgd"`, 블로그는 이름만 있는 `Person`, 관광지는
저자 표시가 없어 검색엔진이 보기에 세 사이트를 서로 다른 주체가 만든 것이었다.
`PORTAL_ORIGIN/#person` 하나로 묶는다 — 전체 노드(`sameAs`)는 **apex 홈 한 곳**이 갖고 나머지는
`@id` 로 가리킨다. 페이지마다 복제하면 프로필이 바뀔 때 고칠 자리가 늘어난다.
`sameAs` 에는 화면(AboutSection)에 실제로 걸려 있는 주소만 적는다 — 없는 주소는 대조에 실패해
신호가 아니라 잡음이 된다. 블로그는 등록제 다중 저자라 **운영자 핸들의 글만** 이 `@id` 로
묶고 다른 저자는 자기 작성자 공간이 정체성이다.

**이용 안내가 화면에만 있었다.** "몇 시에 여나"·"얼마인가"·"쉬는 날인가"는 답변형 검색이 가장
많이 받는 질문인데, `useTime`·`restDate`·`useFee`·`parking` 이 프리렌더 본문에 없어 JS 를
안 돌리는 수집기는 못 봤다. 정의 목록으로 싣는다 (실측: 프리렌더 800장 중 105장에 실렸다).

**`openingHoursSpecification`·`isAccessibleForFree` 로는 구조화하지 않는다.** 원천이 자유
텍스트다 — `useTime` 은 `[1월~2월/11월~12월]09:00~17:00 (입장마감 16:00)…` 처럼 구간이 괄호로
묶여 오고 `<br>` 이 섞인다. `useFee` 는 더 나쁘다: 서울 문화시설 표본에서 값이 있는 1건이
`[개인]- 일반 3,000원…※ 무료 …` 였다. **`무료` 부분 일치로 판정하면 유료 관광지를 무료로
선언한다.** 파싱할 수 없는 것을 구조화한 척하느니 텍스트로 두는 편이 낫다.

**원천 마크업이 크롤러가 보는 본문에 글자로 남아 있었다.** 화면은 `sourceText` 로 정리하는데
프리렌더·메타 설명·JSON-LD 는 그 함수를 안 거쳐 `It&rsquo;s`·`<br />` 가 그대로 실렸다
(실측 3/800 → 0/800). `sourceText` 를 `copy.mjs` 로 옮겨 **화면과 색인이 같은 규칙**을 쓴다 —
그 함수의 주석이 이미 "두 벌로 나뉘면 한쪽만 고쳐진다" 고 예고하고 있었고, 실제로 그렇게 됐다.

### 15. 소셜 카드 — 없으면 텍스트 카드로 나간다 (2026-09-10)

`og:image` 가 있던 곳은 게임(전용 카드 파이프라인)과 게임 허브뿐이었다. apex·blog·rank·deal·
place 허브와 게임 장르·place 지역은 전부 비어 있어 **카카오톡·슬랙 공유가 텍스트 카드**로
나갔다. 링크가 생기는 순간은 대개 메신저 공유라, 그 자리에서 카드 품질이 곧 유입이다.

호스트별 기본 카드 5장(`public/og/<key>.png`, 1200×630)을 만든다. 사진이 있는 문서(관광지
사진·글 표지·게임 스크린샷)는 **그 사진이 이기고 없을 때만** 이 카드가 받는다.

**굽는 것은 빌드가 아니라 사람이다.** `scripts/make-og-cards.mjs` 가 `scripts/og-card.html` 을
헤드리스 크롬으로 찍는다. 빌드에 넣으면 CI 러너(arm64 무료 티어)에 브라우저를 얹어야 하는데,
카드는 문구가 바뀔 때만 다시 구우면 되는 물건이다. 결과 PNG 를 커밋한다.

**카드 목록의 단일 원본은 `make-og-cards.mjs` 의 `CARDS`** 이고, 검사가 `copy.mjs` 의 선언과
짝을 맞춘다 — 없는 파일을 `og:image` 로 선언하면 언퍼러는 그걸 '카드 없음' 이 아니라
**깨진 카드**로 그린다.

카드는 DESIGN.md §12 의 브랜드 상수를 그대로 쓴다. 그리면서 두 가지가 드러났다 —
**수치가 전부 맞아도(1200×630 · 5장) 눈으로 봐야 보이는 것들**이다:

- 한국어가 낱말 중간에서 끊겼다 (`운/영하는`, `사/전`). `word-break: keep-all` 이 없으면
  한글은 어디서나 끊긴다. 서구권 기본값이 한글에 그대로 적용된 것이다
- 장식(어긋난 판)이 카드를 가로질러 잘린 선처럼 보였다. 우하단 안쪽으로 가둬 인장을 감싸게 했다

**`og:image:type` 을 `image/png` 로 고정하고 있었다.** 관광지 사진은 TourAPI 원본 jpg 라
타입을 거짓으로 선언하고 있었다 — 확장자에서 읽는다.

### 16. /tech — 개념이 아니라 **분류**가 URL 을 갖는다 (2026-09-10)

개념 사전이 SPA 한 장에 갇혀 HTML 링크가 9개뿐이었다. "개념마다 `/tech/concepts/closure`" 가
자연스러운 답처럼 보이지만, **콘텐츠를 재 보면 그렇지 않다**:

| 잰 것 | 값 |
|---|---|
| 개념 수 | 162 |
| `description` 길이 중앙값 | **29자** |
| 60자 이상 | 162개 중 **2개** |
| `codeSnippets` / `relatedConcepts` | 표본(variable·closure·generic) 전부 0 |

개념당 한 장이면 **제목 + 29자 한 문장짜리 페이지가 162장** 생긴다. 이 사이트는 같은 일을
이미 겪었다 — 개요 없는 관광지 36,092개가 색인에 들어가 2026-08-31 AdSense 가 사이트 전체를
'가치가 별로 없는 콘텐츠'로 반려했다(§8). 막힌 것은 URL 이 아니라 콘텐츠였다.

**분류가 URL 을 갖는다** — `/tech/<slug>` 13장. 한 장이 8~20개 용어와 풀이를 들고 있어
(실측: 자료구조 14개 용어 · 본문 849자) 그 자체로 읽히고, schema.org 에 이 모양의 이름이
따로 있다 — `DefinedTermSet` + `DefinedTerm`. 풀이가 빈 용어는 `DefinedTerm` 에 넣지 않는다:
이름만 있는 항목은 정의가 아니다.

- 주소는 코드가 아니라 뜻이 읽히는 슬러그다 (`DATA_STRUCTURE` → `data-structure`)
- 개념이 0개인 분류는 **페이지를 만들지 않는다** — 빈 용어집은 얇은 페이지 그 자체다.
  sitemap 도 같은 조건을 따르므로 없는 주소를 알리지 않는다
- 모르는 슬러그(`/tech/nope`)는 `NotFoundPage` 로 떨어진다 (§13)
- `/tech` 본문이 13장을 링크한다 — sitemap 에만 있고 내부 링크가 없는 URL 은 잘 크롤되지 않는다

**개념당 페이지는 기각이 아니라 보류다.** 풀이가 길어지고 코드 스니펫이 붙으면 그때 여는
것이 맞고, 그 판단의 기준은 §8 이 이미 정해 뒀다 — 본문이 있는 문서만 연다.

### 17. 사이트 그래프는 양방향이어야 한다 · 게임 카드 폴백 (2026-09-13)

§13 배포 사흘 뒤 전 호스트를 다시 쟀다. §13~16 은 전부 살아 있고 place sitemap 의 `lastmod` 도
20,000/20,000 채워졌다. 새로 드러난 것 셋.

**허브 다섯이 어디로도 되돌아가지 않았다.** apex 홈만 다섯 허브로 링크하고, 허브에서 apex 나
다른 허브로 가는 링크는 크롤러 사본에 **0개**였다 — 화면의 GNB 는 JS 가 그린다. sitemap 은
호스트 경계를 넘지 못하므로(§5) 크롤러가 본 그래프는 apex 에서 한 방향으로 뻗은 나무였고, 한
허브에 들어온 크롤러는 거기서 끝났다. `shellBody` 가 **모든 프리렌더 페이지**(6,737장)에 6개
호스트 바닥글을 붙인다. apex 홈 본문에 있던 서브도메인 줄은 뺐다 — 같은 링크가 두 번이면
신호가 아니라 잡음이다.

**rank 는 데이터가 0건인 채로 색인 대상이다.** `/api/v1/ranking/boards`·`gas/areas` 모두 `[]`.
사용자에게도 빈 사이트다. 이건 SEO 가 아니라 **수집(ingest) 운영 문제**라 여기서 고치지 않는다.
다만 데이터가 돌아왔을 때 허브가 보드를 링크하도록(값은 굳히지 않고 제목·범위만) 고쳤고,
6개 색인 호스트 중 유일하게 없던 `llms.txt` 를 만들었다.

**게임 77종 중 8종에 전용 OG 아트가 없었다** (사흘 새 3종이 늘었다 — arena·circle-trace·
seven-seconds. 그중 둘은 썸네일조차 없어 텍스트 카드였다). 호스트 카드(§15)와 같은 타이포
템플릿으로 **폴백 카드**를 굽는다. 두 자리를 나눈다 — 전용 아트는 게임 서브모듈
(`public/games/thumbs/og/`)에, 폴백은 사이트(`public/og/games/`)에. 프리렌더가 아트를 먼저
집으므로 아트가 들어오면 폴백은 저절로 진다. 검사가 둘 다 있는 상태를 빨간불로 잡는다 —
그 상태는 "어느 쪽이 이기나"를 사람이 헷갈리는 상태다. 폴백은 손으로 굽는다(§15 와 같은 이유).


### 19. robots 는 `/api/` 를 막지 않는다 — 색인은 응답 헤더로 막는다 (2026-10-11)

모든 호스트의 robots 가 `Disallow: /api/` 를 갖고 있었다. 그런데 화면은 서버 렌더 본문을 그린 뒤 같은 데이터를 API 로 다시 받아 그리고,
받지 못하면 오류 문구로 바꾼다. 구글 렌더러는 robots 를 지키므로 API 를 못 받고, 상세·지역·블로그 글·게임 상세가 전부
「정보를 불러오지 못했습니다」·「찾을 수 없는 글」로 보였다 — URL 검사 결과 Soft 404(`/en/attractions/21`).
재현은 Googlebot UA + `/api/*` 요청 차단으로 했다(본문 4,457자 → 183자).

- robots 의 `User-agent: *` 묶음에서 `Disallow: /api/` 를 뺀다(deal 포함). 렌더링에 필요한 자원을 막지 않는다는 구글 지침과 같다.
- API 응답이 검색 결과에 JSON 으로 나오는 것은 게이트웨이 `ApiNoIndexFilter` 가 `/api/` 응답에 `X-Robots-Tag: noindex` 를 붙여 막는다.
  서버 렌더 페이지도 게이트웨이를 지나므로 경로를 `/api/` 로 한정한다.
- 메타 학습 크롤러 전면 차단은 그대로다 — 렌더링에서 API 를 부르는 부하의 대부분이 그 봇이었다.
- 남는 위험: 화면이 API 실패 때 서버 렌더 본문을 지우는 동작 자체. 사람도 일시 오류 때 빈 화면을 본다. 본문을 남기는 것은 후속 과제다.

## Consequences

- 빌드가 공개 게임 API(`api.1989v.com`)에 의존한다. **fail-soft** — 조회 실패 시 robots/sitemap
  만 남기고 프리렌더를 건너뛴 뒤 성공으로 끝낸다. SEO 자산 때문에 이미지 빌드가 깨지면 안 된다.
- 어드민에서 게임을 추가해도 **다음 portal-fe 배포 전까지 프리렌더에 반영되지 않는다.**
  SPA 로는 즉시 동작하고 구글은 렌더링 후 색인하므로, 네이버/언퍼러 노출만 배포까지 지연된다.
  게임 추가가 잦아지면 sitemap/프리렌더를 백엔드 엔드포인트로 옮기는 것이 다음 단계다.
- `index.html` 의 `<!--seo:start--> … <!--seo:end-->` 마커를 지우면 프리렌더가 조용히 죽는다.
  스크립트가 마커 부재를 에러로 던져 빌드 로그에 남긴다.
- `/en` 은 호스트마다 다른 서비스의 영문 면이다 (게임 허브 / place 허브). 포털(apex)에는 영문 면이
  없어 게임 영문 허브로 폴백하고, canonical 이 게임 호스트를 가리킨다.
- 빌드가 관광지 열거로 100초 늘었다. 실패해도 fail-soft 라 이미지 빌드는 통과한다.
- 관광지가 늘어도 재배포 전까지 sitemap 에 반영되지 않는다 — 게임과 같은 성질의 지연이다.
- SEO 자산 총량은 6MB (place sitemap 3파일 6MB 가 대부분). 프리렌더 HTML 은 149장 1.8MB.

## Alternatives considered

| 대안 | 기각 사유 |
|---|---|
| 런타임 메타만 (useSeo) | 검색엔진의 JS 수집·렌더링에 의존하고, 메신저 언퍼러에 초기 게임 정보를 제공하지 못함 |
| 백엔드 SSR shell (`game:feature`) | 항상 최신이지만 FE 빌드 산출물 경로를 백엔드가 알아야 하고 게이트웨이 라우트·ingress 가 얽힘. ADR-0058 의 FE/BE 경계를 깨는 대가가 이득보다 큼 |
| Next.js 등 SSR 프레임워크 전환 | portal-fe 통합(ADR-0058 R3)을 되돌리는 규모. 현재 트래픽에서 정당화 불가 |
| 태그별 랜딩 페이지 | 장르와 중복도가 높아 얇은 페이지 양산 → 사이트 전체 품질 평가에 역효과 |
| 50개 게임 HTML 에 canonical 직접 주입 | 헤더 한 줄로 끝나는 일을 파일 50개 수정으로 처리 — 새 게임마다 반복 비용 |

## 남은 작업 (검색 유입 운영)

코드로 끝나지 않는, 사람이 해야 하는 항목. 영향 큰 순. (2026-09-13 실측으로 갱신)

1. **검색엔진 등록 + sitemap 제출** — **2026-09-14 완료 (Bing 제외).**
   - Google: `1989v.com` **도메인 속성** 하나에 색인 대상 6개 호스트 사이트맵 전부 제출. 도메인
     속성이라 서브도메인·http/https 를 한 번의 DNS 확인으로 덮는다 — 접두어 속성 6개를 만들지 않는다.
   - 네이버 서치어드바이저: 6개 호스트 각각 등록·소유확인·사이트맵 제출·허브 수집 요청.
     **소유확인 파일은 `portal-fe/public/naver*.html`** — 한 벌의 번들이 모든 호스트를 서빙하므로
     호스트마다 받은 파일을 전부 여기 두면 배포 한 번으로 여섯 호스트가 통과한다(실측 6~7분).
     확인이 끝나도 **지우지 않는다** — 네이버가 주기적으로 다시 읽고, 파일이 사라지면 소유가 풀린다.
     네이버는 미등록 사이트도 자동 수집·반영하지만, 소유확인하면 URL 검사·수집·색인
     리포트를 통해 실제 반영 상태를 점검할 수 있다.
     (2026-10-11 정정: [사이트 등록 및 소유확인](https://searchadvisor.naver.com/guide/faq-start-register),
     [URL 검사](https://searchadvisor.naver.com/guide/url-inspection))
   - Bing Webmaster: 미등록. Search Console 가져오기로 5분이면 끝난다.
   - resume 은 등록하지 않는다 (ADR-0064).
2. **배포 후 지표 추적** — Search Console 「페이지 색인 생성」의 *소프트 404* · *중복(표준 없음)* ·
   *발견됨-미색인* 세 항목. §13 적용 후 2~4주 안에 내려가야 정상.
3. **rank 데이터** — 수집이 멈춰 보드가 0건이다 (§17). 빈 사이트가 색인 대상인 상태라 오래
   두면 안 된다. ingest CronJob 부터 본다.
4. **게임 전용 OG 아트** — 8종은 타이포 폴백으로 나간다 (§17). 아트를
   `public/games/thumbs/og/<slug>.png` 에 넣으면 폴백은 저절로 진다 — 그때 `public/og/games/`
   의 폴백 파일을 지운다(검사가 잡는다).
5. **개념 사전 본문** — 풀이 중앙값 29자 (§16). 길어지고 스니펫이 붙으면 개념별 페이지를 연다.
6. **Core Web Vitals** — 번들 단일 청크. 게임 상세 진입 LCP 가 유입 순위에 직접 걸린다.
   라우트 단위 코드 스플릿이 다음 개선점.
7. **외부 링크 확보** — itch.io / Reddit(r/WebGames, r/incremental_games) / 커뮤니티 등록.
   신규 도메인은 백링크 없이는 경쟁 키워드에서 밀린다.

**해결된 것 (목록에서 뺐다)** — deal 허브 OG(§15), 영문 카피(영문 상세 74장 전부 영문 제목),
게임 설명 길이(meta description 중앙값 89자), place sitemap `lastmod`(§13 search 배포 후 채워짐).

## 2026-10-18 보완 — 선언된 SPA 경로와 초기 404

미등록 URL의 `index.html` 무조건 fallback은 초기 HTTP 200과 색인 가능 메타를 만들었다.
FE 빌드에서 TypeScript AST로 `App.tsx`의 실제 `<Route path>` 선언과 호스트 조건을 추출해 nginx map을 생성한다.
별도 수동 경로 목록은 두지 않는다. 정적 파일·기존 프리렌더·게임 프레임은 기존 우선순위를 유지한다.
프리렌더가 없는 선언된 동적 경로는 SPA로 이어지고, 미등록 경로는 정적 복구 본문+noindex와 실제 404를 반환한다.
route 선언의 리터럴이 아닌 path/알 수 없는 호스트 조건은 빌드 오류로 드러낸다.
URL query는 경로 판정에서 제외하고 trailing slash는 React Router처럼 허용한다.
경로 형태는 자원의 존재를 증명하지 않는다. 없는 상품·관광지·게임 ID의 응답은 기존 API/서버 상세 렌더와 클라이언트 noindex가 담당하며, nginx가 전체 상세를 404로 만들지 않는다.


### 카페 v3 검색·조건 도구 경로 (2026-10-22)

`rank.1989v.com/cafe`를 카페 비교 서비스의 색인·공유 진입으로 유지한다.
빌드 시 host-scoped `cafe.html`은 `cafeMeta()`의 제목·설명·canonical과
검색/조건 탐색 진입 문구를 렌더한다. `/cafe/search`, `/cafe/filter`, `/cafe/results`는
개인 검색·조건 조합을 다루므로 nginx의 좁은 전용 location에서 첫 응답에
`X-Robots-Tag: noindex, follow`를 보낸다. SPA의 `useSeo`도 동일한 noindex를 유지한다.
새 도구 경로는 sitemap에 추가하지 않는다. 기존 `/cafe` query 조합과 상세/이름 비교의
canonical·색인 정책은 유지한다. App.tsx의 세 명시적 Route가 생성된 SPA 경로 맵에도 반영된다.

### 카페 음료명 비교 주소의 색인 (2026-12-29)

`/cafe/drink/:name`은 화면이 같은 조건의 `/cafe?…` 검색 주소로 바꿔 그린다. 주소가 바뀐 뒤에도
`useSeo`는 그 음료의 제목과 canonical(`/cafe/drink/:name`)을 유지하고, 조건을 더 바꾼 경우에만
noindex를 낸다. 바뀐 뒤 일반 카페 메타를 내면 프리렌더 HTML(색인 허용)과 렌더링 결과
(noindex, canonical `/cafe`)가 어긋난다. 색인 기준은 브랜드 수 `CAFE_INDEX_MIN_BRANDS` 하나이고,
프리렌더와 sitemap은 `/api/v1/ranking/cafe/drink-names?minBrands=`로 기준을 넘는 이름 전체를 받는다.
검색어 없는 `drink-names`는 자동완성용이라 스무 개에서 끊긴다.

음료 비교 주소끼리는 「다른 음료 비교」로 잇는다. 프리렌더 HTML과 렌더링 뒤 화면이 같은 함수
(`cafeRelatedDrinkNames`)로 이름을 고른다. 이름에 같은 낱말이 길게 겹치는 음료가 먼저고, 모자라면
파는 곳이 많은 순으로 채운다. `/cafe`와 음료 비교 주소는 경로 표시(BreadcrumbList)를 싣고, 조건이
붙은 주소와 상세에는 싣지 않는다. sitemap의 `lastmod`는 그 음료의 대표 메뉴 가운데 가장 최근 확인일이다.
상세(`/cafe/drinks/:key`)는 계속 색인하지 않고 제목만 브랜드와 메뉴 이름으로 바꾼다.
`/cafe` 홈은 프리렌더 HTML에만 음료 비교 주소가 있고 화면이 뜬 뒤에는 버튼뿐이었다. 렌더링 뒤 홈에도
파는 곳이 많은 음료 열두 개를 「많이 비교하는 음료」 링크로 둔다.

### 카페 브랜드별 음료 주소의 색인 (2026-12-30)

`/cafe/brand/:slug`는 한 브랜드의 음료 목록이다. 음료 이름 주소와 같은 방식으로 화면이 `/cafe?brand=…`
주소로 바꿔 그리고, `useSeo`는 브랜드 하나만 고른 목록인 동안 그 브랜드의 제목과
canonical(`/cafe/brand/:slug`)을 유지한다. 다른 조건이 붙거나 브랜드 목록에 없는 식별자면 noindex다.
nginx는 프리렌더 파일이 있는 브랜드만 색인 허용으로 내보내고, 없는 식별자와 조건이 붙은 주소는
첫 응답부터 `X-Robots-Tag: noindex, follow`다.

대상은 음료를 공개 중인 브랜드 전부다(영양정보 게시를 문의하고 답을 기다리는 브랜드 포함 — 사용자 결정).
프리렌더는 빌드 때 `/api/v1/ranking/cafe/brands`가 주는 브랜드만 만들므로, 어떤 브랜드의 음료를 내리면
다음 빌드에서 그 주소의 프리렌더와 sitemap 항목이 함께 빠지고 주소는 noindex 셸이 된다.
각 문서는 자료 출처와 확인일, 「상호와 로고는 각 권리자의 상표이며 브랜드와 제휴하지 않습니다.」를 싣는다.

표는 메뉴마다 대표 레시피 한 줄이고 순서는 화면의 기본(1회 제공량 당류 낮은 순)과 같다. 화면은
온도·사이즈별 레시피를 모두 세므로 표에는 개수를 적지 않는다. 브랜드 주소로 가는 링크는 `/cafe` 홈의
「브랜드로 둘러보기」, 음료 상세의 브랜드 줄, 브랜드 문서끼리의 「다른 브랜드」에 있다.
sitemap의 `lastmod`는 그 브랜드 자료의 확인일이다.


### 페이지별 PWA 설치 (2026-10-22)

portal-fe 라우터의 공통 설치 provider가 현재 페이지 manifest를 소유한다. 기존 GNB에는
설치 버튼을 넣고, 자체 헤더를 쓰는 place·blog·rank·deal·검색·로그인 등에는 작은 공통
GNB를 앞에 둔다. resume 호스트와 실제 standalone 실행에서는 버튼·동적 manifest를 숨긴다.
모바일은 44px 아이콘 버튼, 데스크톱은 아이콘과 「앱 설치」다. 기존 페이지 GNB가 등록되면
공통 헤더를 그리지 않는다. 설치 후 일반 브라우저에서는 다른 페이지도 계속 설치할 수 있다.

nginx `/app.webmanifest`는 같은 origin의 경로를 `id`와 `start_url`로 쓰고 `scope: /`,
`display: standalone`을 낸다. query·fragment는 저장하지 않는다. OAuth·이력서 제출 토큰
경로(`/oauth/**`, `/resume/**`, `/d/**`), 공유 bearer token(`/shared/**`), 파티 초대 코드
(`/party/:room`, `/en/party/:room`)는 apex에서도 `/`로 줄인다. 서버 map은 512byte 이하
ASCII/UTF-8 한글 경로만 받고, 외부 origin·이중 slash·dot segment·잘못된 percent·encoded
ASCII(따옴표/역슬래시/제어문자/중첩 인코딩 포함)를 거절해 `/`로 대체한다. raw `$arg_start`를
사용하므로 FE는 경로를 다시 URL encode하지 않는다. 개인정보가 담길 수 있는 일반 query는
manifest 요청 자체에도 싣지 않는다. 음료 이름의 공백·괄호만 `%20/%28/%29`로 좁게 허용하며
encoded slash·dot·percent는 계속 거절한다. 응답은 `no-store`, `noindex, nofollow`다.

페이지 title 앞부분을 16 UTF-16 단위의 short name으로 제한하고 제어문자를 제거한다.
nginx `$arg_*`가 percent를 decode하지 않는 제약 때문에 `name`은 정확히 64자리 hex로
전송한다. 서버의 16개 bounded capture를 JSON `\uXXXX`로 변환하므로 한글을 보존하면서
따옴표·역슬래시·줄바꿈 주입을 막는다. 빠지거나 형식이 다르면 호스트별 이름을 쓴다.
이름 끝의 padding 공백은 고정 길이 전송을 위한 것이다. 색상은 DESIGN.md의 `--kh-hanji`,
아이콘은 기존 `/search-icons/search-{192,512}.png`를 재사용한다.
`/search`와 `/s`는 기존 `/search.webmanifest`를 사용해 `id/start_url/scope: /search`를 보존한다.

라우트 commit의 layout effect에서 이벤트·paint 전에 저장된 `beforeinstallprompt`를 즉시 폐기한다. title/manifest
변경도 이벤트를 폐기하고 클릭 때 경로와 manifest 주소를 다시 대조한다. 이벤트가 없거나
실패하면 KhSheet에서 iOS Safari의 공유 → 홈 화면에 추가, 그 외 브라우저의 설치 메뉴를
안내한다. 브라우저의 참여도·설치 지원 여부에 따라 네이티브 prompt가 바로 나오지 않을 수 있다.

새 service worker는 추가하지 않는다. Google의 최신 [설치 기준](https://web.dev/articles/install-criteria)
(2024-09-19 갱신, 2026-10-22 확인)은 beforeinstallprompt 조건에 SW를 요구하지 않는다.
이전 [Chrome 설치 기준 변경 글](https://developer.chrome.com/blog/update-install-criteria)
(2023)은 오래된 조건을 설명한다. 오프라인/캐시는 이번 범위 밖이며, 기존
`quant/frontend/vite.config.ts`의 VitePWA·Workbox와 `/quant/` scope에 새 root SW가 간섭하지 않는다.
`node scripts/verify-spa-http.mjs`는 실제 nginx HTTP로 경로·이름 주입 방어, 기존 search identity,
resume 차단, manifest MIME/cache 및 PNG 실측 크기를 검증한다. 브라우저 설치 UI 실측은 별도다.
