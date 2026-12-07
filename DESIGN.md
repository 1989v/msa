<!-- source: packages/design-system/src/tokens.css, docs/conventions/frontend-design.md, docs/conventions/design-system.md -->
<!-- standard: docs/standards/design-md.md -->
---
version: 2.7.0
archetype: dark-trading
# 브랜드/포트폴리오 화면(portal-fe `/`, `/portfolio`, resume 호스트)만 두 번째 아키타입을
# 쓴다 — §12 참조. 공유 토큰은 그대로 dark-trading 이다.
archetype_secondary: k-heritage
mood: [data-dense, calm-night, korean-fintech]
last_updated: 2026-12-06
owners: [frontend-platform]
default_theme: dark
themes: [dark, light]
agent_entry: "AI 에이전트는 FE 코드 작성 전 반드시 본 파일의 토큰을 우선 참조한다."

tokens:
  colors:
    # Surface — dark navy hierarchy (샘플 1/2 정확 매칭)
    surface_0: { hex: "#0c1424", oklch: "0.17 0.025 252", role: "page background" }
    surface_1: { hex: "#1a2238", oklch: "0.24 0.025 254", role: "card background" }
    surface_2: { hex: "#222b44", oklch: "0.29 0.025 254", role: "hover / active card" }
    surface_3: { hex: "#2c3550", oklch: "0.34 0.025 254", role: "nested element" }

    # Text
    text_primary:   { oklch: "0.96 0.005 250", role: "headings, body" }
    text_secondary: { oklch: "0.78 0.01 250",  role: "secondary text" }
    text_muted:     { oklch: "0.62 0.015 250", role: "labels, captions" }
    text_disabled:  { oklch: "0.45 0.01 250" }

    # Border
    border_subtle:  { oklch: "0.32 0.015 250" }
    border_default: { oklch: "0.42 0.015 250" }
    border_strong:  { oklch: "0.55 0.02 250" }

    # Accent — primary action (focus, CTA)
    primary:        { hex: "#0ea5e9", oklch: "0.68 0.16 245", role: "primary CTA, focus, links" }
    primary_hover:  { oklch: "0.74 0.16 245" }
    primary_active: { oklch: "0.62 0.16 245" }
    primary_bg:     { oklch: "0.30 0.10 245", role: "soft primary surface" }

    # Accent — secondary (segment active)
    secondary:       { oklch: "0.78 0.14 180", role: "secondary toggle/segment" }
    secondary_hover: { oklch: "0.83 0.14 180" }

    # Status — P/L semantic (백테스트 PnL, 페이퍼/실매매 성과, 전략 평가 전용)
    profit:          { hex: "#22c55e", oklch: "0.72 0.19 145", role: "P/L positive — backtest, paper, live trading" }
    profit_bg:       { oklch: "0.30 0.09 145" }
    loss:            { hex: "#ef4444", oklch: "0.65 0.22 25",  role: "P/L negative — backtest, paper, live trading" }
    loss_bg:         { oklch: "0.30 0.12 25" }
    warning:         { oklch: "0.80 0.15 75",  role: "caution / pending" }
    info:            { oklch: "0.75 0.10 240", role: "informational" }
    danger:          { hex: "#dc2626", oklch: "0.55 0.22 25", role: "destructive action (full-width stop)" }

    # Quote — 한국 시세 관습 (캔들/가격 변동/시세 칩 전용)
    # P/L 의미와 의도적 분리: 시세는 한국 관습(상승=빨강), P/L 은 글로벌(수익=녹색).
    quote_rise:        { hex: "#FA616D", oklch: "0.69 0.20 18",  role: "candle up / price rise — KR convention" }
    quote_rise_strong: { hex: "#F04251", oklch: "0.61 0.23 22",  role: "strong rise emphasis" }
    quote_rise_bg:     { oklch: "0.30 0.10 18" }
    quote_fall:        { hex: "#3485FA", oklch: "0.63 0.18 254", role: "candle down / price fall — KR convention" }
    quote_fall_link:   { hex: "#449BFF", oklch: "0.71 0.17 250", role: "link / hover variant" }
    quote_fall_bg:     { oklch: "0.30 0.10 254" }

  typography:
    family:        "Pretendard, -apple-system, BlinkMacSystemFont, system-ui, sans-serif"
    family_mono:   "'SF Mono', 'JetBrains Mono', Monaco, Consolas, monospace"
    scale:         { xs: 12, sm: 14, base: 16, lg: 18, xl: 20, "2xl": 24, "3xl": 30, "4xl": 36 }
    weight:        { regular: 400, medium: 500, semibold: 600, bold: 700 }
    line_height:   { tight: 1.2, normal: 1.5, relaxed: 1.7 }
    numeric:       "tabular-nums"  # 숫자 정렬 (KPI / 가격 / 변동률)

  spacing:
    base: 4  # 4px grid
    scale: { "0": 0, "1": 4, "2": 8, "3": 12, "4": 16, "5": 20, "6": 24, "8": 32, "10": 40, "12": 48, "16": 64 }

  radius:
    sm:   4
    md:   8    # 버튼, 입력
    lg:   12   # 카드 (샘플 1/2 메인)
    xl:   16
    full: 9999

  shadow:
    sm: "0 1px 2px 0 rgba(0,0,0,0.18)"
    md: "0 2px 6px -1px rgba(0,0,0,0.22), 0 2px 4px -2px rgba(0,0,0,0.18)"
    lg: "0 8px 16px -4px rgba(0,0,0,0.28), 0 4px 8px -4px rgba(0,0,0,0.22)"
    xl: "0 16px 32px -8px rgba(0,0,0,0.32)"

  motion:
    duration: { fast: "100ms", normal: "150ms", slow: "250ms" }
    easing:   { out: "cubic-bezier(0,0,0.2,1)", in_out: "cubic-bezier(0.4,0,0.2,1)" }
    reduced_motion: "respect prefers-reduced-motion: reduce → 0ms"

  layout:
    max_width: { content: 1280, mobile_app: 480 }
    breakpoint: { sm: 640, md: 768, lg: 1024, xl: 1280 }
    touch_target_min_px: 44
---

# DESIGN.md — Commerce Platform

본 파일은 [표준 `docs/standards/design-md.md`](docs/standards/design-md.md) 의 인스턴스. 모든 frontend (`admin-fe`, `portal-fe`, `quant-fe`, `gifticon-fe`, `agent-viewer-fe`) 가 따른다.

토큰 값은 위 YAML front-matter 가 단일 출처. 실제 CSS 정의는 [`packages/design-system/src/tokens.css`](packages/design-system/src/tokens.css) 에 OKLCH 로 박혀있다 (이 파일과 sync).

---

## 1. Overview

데이터 밀도가 높은 한국 핀테크 — **자동매매 / 차트 / 포트폴리오** 톤. 다크 네이비 surface 위에 큰 KPI 숫자 (tabular-nums) + 강한 profit/loss 색 + 12px 카드 모서리. 평소엔 차분하고 (chroma 0.005~0.04) 액션·delta 에서만 채도가 튄다.

샘플 출처: 네이버 증권 / 빗썸 모바일 차트 / 자체 포트폴리오 사진 — `docs/assets/design-system/sample-1-tranche-detail.png`, `sample-2-portfolio.png`.

## 2. Colors

| 역할 | 사용 규칙 |
|---|---|
| **Primary** `{colors.primary}` | 화면당 가장 중요한 1개의 액션 / 활성 탭 underline / focus ring. 둘 이상 쓰면 위계 무너짐. |
| **Secondary** `{colors.secondary}` | segment control 활성 / 토글. primary 와 같은 화면 공존 가능. |
| **Surface 0/1/2/3** | 페이지 → 카드 → hover → nested 의 4단 계층. 카드 안에 카드 중첩 시 한 단계만 더 밝게. |
| **Profit/Loss** `{colors.profit}` `{colors.loss}` | **P/L 의미 전용** — 백테스트 PnL, 페이퍼/실매매 성과, 전략 평가. 글로벌(수익=녹색) 관습. 항상 ▲/▼ 같은 형태 신호와 병기. |
| **Quote Rise/Fall** `{colors.quote_rise}` `{colors.quote_fall}` | **시세 표시 전용** — 캔들 색, 가격 변동률, 시세 microcontext 칩. 한국 관습(상승=빨강 / 하락=파랑). P/L 색상과 절대 혼용 금지. |
| **Danger** | 비가역 파괴 액션 전용 (계정 삭제 / 전략 정지). 일반 취소 버튼엔 사용 금지. |

WCAG: text 색은 항상 surface 와 4.5:1 (large 18pt+ 는 3:1) 이상 — light/dark 양 테마 모두 보장 (light token 은 `tokens.css` 하단 참조).

## 3. Typography

- **family**: Pretendard 우선 (한글 가독성). monospace 는 코드/티커/지표 식별자.
  portal-fe 는 Pretendard 를 함께 싣는다(`public/fonts/pretendard-1.3.9`, 동적 서브셋 — 화면에 나온 글자가 든 조각만 받는다). 이름만 적어 두면 기기에 설치된 글꼴로 떨어지고, 안드로이드에서는 사용자가 고른 글꼴(손글씨체 등)이 그대로 나온다.
  **글꼴 CSS 의 family 이름은 토큰이 찾는 `'Pretendard'` 다.** 이름이 다르면(`'Pretendard Variable'`) `--ko-font-family` 를 직접 쓰는 화면이 전부 기기 글꼴로 떨어진다. 다른 호스트의 FE(quant · admin · agent-viewer)는 같은 파일을 `https://1989v.com/fonts/…` 로 부른다 — 글꼴은 다른 출처에서 부르면 CORS 허용이 있어야 받으므로 portal-fe nginx 가 `/fonts/` 에 연다.
  **버튼 · 입력란은 본문 글꼴을 물려받지 않는다**(브라우저 기본은 Arial 같은 기기 글꼴). portal-fe 는 `index.css` 가 `font-family: inherit` 를 건다.
  **라벨 · 날짜 · 태그 · 숫자도 본문과 같은 글꼴이다**(`--kh-font-label`). 고정폭은 코드에만 쓴다(`--kh-font-code`) — 고정폭 글꼴은 기기마다 설치된 것이 달라 같은 화면이 기기마다 다르게 보인다.
- **scale 적용**:
  - `xs(12)` 캡션 / 작은 라벨
  - `sm(14)` secondary 텍스트
  - `base(16)` 본문
  - `lg(18)` 섹션 제목
  - `2xl(24)` 페이지 제목
  - `3xl(30)` KPI 숫자
  - `4xl(36)` hero 숫자 (포트폴리오 평가액 등)
- **숫자**: `font-variant-numeric: tabular-nums` 항상. 가격·수익률·수량 정렬 안정성.
- 모호어 금지: "큰 글자" / "조금 더 두껍게" 대신 토큰 값 명시.

## 4. Layout & Spacing

- **4px base grid**. 모든 padding / margin 은 `{spacing.N}` 토큰으로.
- **Container**:
  - 데스크탑 콘텐츠 max-width `1280` (`max-w-7xl`)
  - 모바일 앱 화면 (quant-fe / portal-fe 의 메인 SPA) max-width `480` (`max-w-app`) — 데스크탑에서도 가운데 정렬로 모바일 톤 유지.
- **Breakpoint**: `sm 640 / md 768 / lg 1024 / xl 1280`.
- **Touch target**: 모바일 인터랙션 요소 최소 44×44px.
- **반응형 우선순위**: 모바일 우선. 데스크탑은 max-w 안에서 같은 레이아웃 그대로.

## 5. Elevation & Depth

다크 테마라 shadow 가 약하다. 계층 표현은:

1. **surface 단계 차이** (primary)
2. **border subtle** (보조)
3. **shadow** (3순위, lg/xl 만 사용 — modal, popover)

flat 디자인 지향. 카드 사이에 그림자 남발 금지.

## 6. Shapes

| 요소 | radius |
|---|---|
| 카드 (KpiCard / StatCard / TrancheCard / AreaChartCard) | `lg(12)` |
| 버튼 / 입력 | `md(8)` |
| 배지 / 칩 / pill | `full` |
| Avatar / 아이콘 컨테이너 | `full` 또는 `md` |

크기가 다른 요소가 같은 모서리 곡률을 가지면 안 된다 (시각 위계).

## 7. Components × States

`packages/design-system/src/components/` 의 컴포넌트가 표준. 새 화면은 우선 import. 직접 만들기 전에 기존 컴포넌트 확장 검토.

| 컴포넌트 | default | hover | active | focus | disabled |
|---|---|---|---|---|---|
| **PrimaryButton** | bg=`{colors.primary}` text=white | bg=`{colors.primary_hover}` | bg=`{colors.primary_active}` | + 2px outline `{colors.primary}` offset 2 | opacity 0.4, cursor not-allowed |
| **SegmentControl** | text=muted | text=primary bg=`{colors.surface_2}` | bg=`{colors.secondary}` text=on-secondary | outline | - |
| **KpiCard** | surface_1, value=text-3xl tabular | surface_2 (clickable variant) | - | - | - |
| **ListRow** | surface_1, border-bottom subtle | surface_2 | surface_3 | outline | - |
| **Checkbox** | border default | border primary | bg=primary check=white | + ring | opacity 0.4 |
| **AreaChartCard** | profit / loss / neutral 3 톤. gradient stop=color@0.4 → transparent | - | - | - | - |
| **TrancheCard** | header + 3-col grid | - | - | - | - |

## 8. Do's and Don'ts

### Do
- 토큰만 사용한다. hex 직접 입력 금지 (lint 대상).
- 변동률은 `{colors.profit}` / `{colors.loss}` + ▲/▼ 같은 비-색상 신호 병기.
- `tabular-nums` 를 가격·수량·시간에 항상 적용.
- 모바일 우선으로 작성하고 데스크탑 max-w 안에서 같은 레이아웃 유지.
- `prefers-reduced-motion` 을 존중 (animation 0ms).

### Don't
- ❌ AI slop 패턴: gradient pastel + 모서리 16px+ + emoji-heavy. 우리 톤 아님.
- ❌ `Primary` 색을 화면당 2개 이상 큰 액션에 사용.
- ❌ 일반 텍스트 강조에 profit/loss 색 사용 (예: 일반 강조 "중요!" 를 빨강).
- ❌ **시세(캔들/가격 변동률)에 `{colors.profit}` / `{colors.loss}` 사용**. 시세는 `{colors.quote_rise}` / `{colors.quote_fall}` 로 분리. P/L(전략 성과, 백테스트) 만 profit/loss 사용.
- ❌ 카드 그림자 남발 — shadow 는 modal/popover 만.
- ❌ 모호 사이즈 "조금 크게 / 살짝 어둡게" — 항상 토큰 값 명시.
- ❌ 토큰 외 색상 추가 시 review 없이 1회용으로 inline. 추가는 `tokens.css` PR 로.

## 9. Agent Prompt Guide

권장 프롬프트:

```
"DESIGN.md 의 토큰만 사용해 [화면명] 을 만들어.
- packages/design-system 컴포넌트 우선 import (KpiCard / StatCard / ListRow / SegmentControl / PrimaryButton / AreaChartCard / TrancheCard / Checkbox).
- 모바일 우선 + max-w-app 정렬.
- 변동률은 profit/loss 색 + ▲/▼ 병기.
- §7 매트릭스대로 hover/focus/disabled 상태 모두 구현.
- §8 의 Don't 위반 시 자체 거절."
```

## 10. 변경 / Versioning

- **patch**: 토큰 값 미세 조정, 오탈자 (이번 1.0.0 → 1.0.1)
- **minor**: 토큰 / 컴포넌트 신규 (1.0.x → 1.1.0)
- **major**: archetype 교체 (`dark-trading` → 다른 톤) — 별도 브랜치에서 작업 후 main 교체

변경 시 본 파일 YAML 의 `version` + `last_updated` 갱신, `packages/design-system/package.json` 도 동기 bump.

## 12. Archetype 2 — `k-heritage` (브랜드/제품 화면 전용)

> **디자인 작업 전 [`docs/design/k-heritage.html`](docs/design/k-heritage.html) 를 먼저 연다.**
> 재료·표면·활자·여백·형태·상태·프리미티브가 **살아 있는 견본**으로 들어 있고, 원본 시안
> 13장이 함께 있다. 이 절은 규칙의 요약이고, 무엇이 어떻게 보이는지는 그 문서가 원본이다.

`1989v.com` 브랜드 면은 **고대비 기술 미니멀리즘과 한국 전통 공간 감각의 합**이다.
정서적 목표는 *따뜻한 정밀함* — 기술적으로 단단하되 장인의 손이 닿은 느낌.

**세 정경** — 라이트가 기본이고 다크가 파생인 구조가 **아니다.** 각각 별도 설계다.

| 정경 | 바탕 | 액션 | 구조 | 쓰는 곳 |
|---|---|---|---|---|
| 라이트 | 찬 흰 바탕 `#F8FAFC` | 파랑 `#2563EB` (채움 버튼은 남색 `#0F172A`) | 머리띠·탭바는 기와 먹빛 | 브랜드·제품 면 |
| 다크 (Heritage Tech) | `#131313` | **청자 `#2B4B63`** | 황토 `#B38B6D` | 같은 화면의 야간 |
| 아케이드 | 송연 `#0A0A0A` | **연지 `#A2231D`** | 황토 | `/games/**` |

**적용 범위**

| 화면 | 아키타입 |
|---|---|
| `/`, `/portfolio`, `/search` (검색 런처), `resume.1989v.com` | `k-heritage` |
| `/shop/**`, `place.1989v.com` | `k-heritage` |
| `/games/**` · `game.1989v.com` | `k-heritage` + `.kh-arcade` (액션이 연지) |
| `/tech` (IT 개념 사전) | `k-heritage` — 2026-09-24 전환. 옛 트리맵·3D·히트맵 뷰는 걷어냈다 |
| admin-fe, quant-fe, gifticon-fe | `dark-trading` 유지 |

**구현 규칙**

- 토큰 정의는 `portal-fe/src/styles/k-heritage.css` 한 곳. **`packages/design-system` 은
  건드리지 않는다** — 공유 토큰을 바꾸면 트레이딩·백오피스까지 따라 바뀐다.
- 켜는 방법은 `useHeritageSurface()`. `:root` 에 속성을 걸고 언마운트 시 되돌리며
  참조 카운트를 쓴다 — 라우트 전환에서 해제가 나중에 돌면 깜빡인다.
- 사용자 선택을 저장하고 없으면 시스템 설정을 따른다 (`useHeritageTheme`).

**화면 색 (2026-12-06)** — 본문 면은 남색·파랑·찬 흰 바탕을 쓴다. 아래 브랜드 상수는 머리띠·하단 탭바·인장·강조 낱말·황토 라벨에 남는다.

| 토큰 | 값 | 역할 |
|---|---|---|
| `--kh-mist` | `#F8FAFC` | 라이트 바탕 |
| `--kh-navy` | `#0F172A` | 글씨·채움 버튼(`--kh-action`)·장치의 외곽선 |
| `--kh-blue` | `#2563EB` | 포인트 — 링크·포커스·선택. 글씨로는 한 단계 짙은 `#1D4ED8`(`--ko-accent-text`) |
| `--kh-violet` | `#8B5CF6` | 보조 |

**브랜드 상수** — 팔레트에서 근사하면 그냥 다른 색이 된다. hex 로 고정한다.

| 토큰 | 값 | 이름 | 역할 |
|---|---|---|---|
| `--kh-hanji` | `#F9F8F2` | 한지 | 머리띠·탭바·판 위 글씨, 뽑기 장치의 흰 면 |
| `--kh-giwa` | `#1D1D1F` | 기와 | 먹빛 구조·타이포·채움 버튼·어두운 판 |
| `--kh-ink` | `#0A0A0A` | 송연 | 아케이드 바탕 |
| `--kh-pine` | `#1A472A` | 소나무 | 블로그 본문의 팁 표식 등 일부 (라이트 액션은 파랑으로 옮겼다) |
| `--kh-celadon` | `#2B4B63` | 청자 | **다크 액션** — 기와 유약에서 왔다 |
| `--kh-yeonji` | `#A2231D` | 연지 | 인장·라이트 강조 낱말·아케이드 액션 |
| `--kh-ocher` | `#B38B6D` | 황토 | 테두리·라벨·구조 강조 |

**구조 토큰**

| 토큰 | 값 | 근거 |
|---|---|---|
| `--kh-void` | `clamp(5rem, 11vw, 8rem)` | 여백의 법칙 — 섹션 사이 죽은 공간 |
| `--kh-radius` | `4px` | 기본 |
| `--kh-radius-asym` | `0 8px 0 8px` | 좌상/우하 각짐, 우상/좌하 둥긂 — 어두운 판의 모서리 |
| `--kh-card` · `--kh-card-border` | 한지보다 한 단계 밝은 면 · 얇은 테두리 | 밝은 카드 — 목록·색인·결과처럼 읽는 면 |
| `--kh-radius-card` · `--kh-radius-pill` | `14px` · `9999px` | 밝은 카드의 모서리 · 알약 버튼과 검색창 |
| `--art-*` | 하늘 · 먼 산 · 능선 · 풀 · 잎 · 물 · 모래 · 산호 · 금 · 분홍 · 보라 · 흰 면 · 그늘 · 먹 | 그림 색 — 히어로 풍경, 뽑기 장치, 서비스 아이콘 함. 브랜드 상수와 섞어 만들지 않고 **정경마다 값을 따로 둔다**(어두운 정경은 밤 풍경). **채움 전용** |
| `--kh-display` | `clamp(2rem, 5vw, 3rem)` | 디스플레이 |
| `--kh-font-label` · `--kh-font-code` | 본문 글꼴 · JetBrains Mono → 기기의 고정폭 | 라벨 · 날짜 · 태그 · 숫자는 본문과 같은 글꼴, 고정폭은 코드에만 |
| `--kh-grain-ink` | 면이 정한다 (밝은 면 먹, 판 위 흰선) | 결의 색 |

**프리미티브** (`.kh-*`)

| 클래스 | 무엇 |
|---|---|
| `.kh-card` | 밝은 카드 — 바탕보다 한 단계 밝고 얇은 테두리가 경계다. 서비스 카드·블로그 카드·찜 카드·결과 화면 |
| `.kh-slab` / `.kh-slab-offset` | 판 — 라이트에서도 어두운 카드 / 어긋난 판으로 만든 깊이. **직접 조작하는 장치와 코드에만** |
| `.kh-seal` / `.kh-seal-ink` | 인장 — 연지 낙관 / 먹빛 기본형 |
| `.kh-section-head` / `.kh-index` | 순번(`01_`)이 제목 앞, 아래로 전폭 괘선 |
| `.kh-section-label` | 황토색 섹션 라벨 |
| `.kh-caps` | 대문자 라벨 — 본문 서체 캡스. 카드 모서리 표식 |
| `.kh-icon-box` | 아이콘 함 — 얇은 테두리 안의 작은 사각 |
| `.kh-display` / `.kh-display-accent` | 디스플레이 + **낱말 하나만** 연지 (다크는 색 없음) |
| `.kh-button` / `.kh-button-ghost` | 채움(라이트 남색 / 다크 청자) / 테두리만 |
| `.kh-field` · `.kh-status` · `.kh-table` | 입력 · 상태 · 표 |
| `.kh-eave-edge` · `.kh-grain` | 처마 곡선 · 목재 결 (**어두운 면 전용**) |
| `.portfolio-dialog` 계열 | 상세 모달 — 먹빛 backdrop blur, 비대칭 모서리, 그림자 없음 |
| `.kh-arcade` | 아케이드 스코프 — 액션을 연지로 되돌린다 |
| `DrawPanel` · `DrawSheet` (`components/draw`) | **뽑기 장치** — 서비스마다 다르다: 관광은 주사위 보드, 게임은 캡슐 기계, 쇼핑은 선물 상자. 쇼핑은 첫 화면에 패널로 펼쳐 두고(`DrawPanel`), 관광 허브는 목록 맨 위에 접어 둔 한 줄로 두어 누르면 그 자리에 보드를 펼치며(`PlaceDrawFold`), 게임은 홈에서도 목록에서도 인기·추천 줄 아래에 낮은 띠(`compact` — 장치는 작게 왼쪽, 제목과 버튼은 오른쪽)로 둔다. 메인은 뽑기 단추 셋(관광지·게임·글)을 한 줄에 두고 누른 것의 패널을 바로 아래에 펼친다 — 상품 뽑기는 쇼핑 화면에만 둔다. 버튼으로 여는 자리는 시트를 쓴다(`DrawSheet` · `PickSheet`). 패널은 놓인 칸의 폭이 넓으면 장치와 결과를 나란히, 좁으면 번갈아 세운다. 관광 보드는 두 번 굴린다 — 시도가 놓인 넓은 판(6×5)에서 지역을, 그 지역의 판(5×5)에서 한 곳을 정한다. 둘째 판은 칸을 뒤집어 두고(`faceDown`) 도착한 칸만 앞면을 보인다. 항목이 칸보다 적으면 남는 칸은 「한 번 더」 칸이다(같은 항목을 두 번 놓으면 그 항목만 두 배로 걸린다). 셈은 `drawLogic.ts` 가 하고 화면은 그 값을 그린다 |
| `.dsp-stage` · `PickPanel` · `PickSheet` | **카드 디스펜서** — 판 위에 옆으로 꽂힌 카드 중 정면 것이 일어난다. 장치 자체는 npm 패키지 `card-dispenser`(의존성 0, 소스는 `1989v/card-dispenser`), 판 위 배치·뽑기 시트는 `components/dispenser`. 블로그의 "글 뽑기"가 쓴다 |

**모션 어휘 — 여섯 동사** (`portal-fe/src/styles/kh-motion.css`)

색이 재료에서 왔듯 모션은 행위에서 온다. 전 화면이 이 여섯만 쓴다.

| 동사 | 클래스 | 값 | 쓰는 곳 |
|---|---|---|---|
| 스밈 | `.kh-seep` | opacity + translateY(8px→0), 560ms | 히어로 카피·카드·섹션 콘텐츠 |
| 긋기 | `.kh-rule-draw` | 괘선 scaleX(0→1) origin-left | `.kh-section-head`, 탭 활성 |
| 어긋남 | `.kh-settle` | 뒤판이 카드 밑에서 미끄러져 어긋남 | `.kh-slab-offset` |
| 찍힘 | `.kh-stamp` | scale(1.06→1), 240ms | `.kh-seal`, 배지, 칩 |
| 눌림 | `:active` | translateY(1px), 120ms | 모든 인터랙티브 |
| 흐름 | `.kh-flow-rule` / `.kh-flow-grow` | 스크롤 진행도에 물린 scaleX(0→1), `animation-timeline: view()` | 시간축·재직 막대 — 지나가는 동안 그어진다 (2026-09-03) |

- 토큰: 등장 560ms / 상태 240ms / 피드백 120ms, `--kh-ease-enter: cubic-bezier(0.16,1,0.3,1)`.
- **흐름은 발화가 아니라 스크롤 위치가 진행도다.** 범위는 `cover` 로 잡아야 과정이 보인다(`entry` 만 쓰면 요소 높이만큼 스크롤하는 사이에 끝난다). 미지원 브라우저는 다 그어진 상태가 폴백이라 콘텐츠가 숨는 일이 없다. 디스펜서의 회전도 데스크탑에서는 스크롤이 주는 각이지만 **터치 기기에서는 스크롤에 물리지 않는다** — 아래 주의.
- **transform + opacity 만.** 퇴장은 fade 만, 입장의 75% 속도. 스태거는 자식 50ms, 6번째까지만.
- 발화는 `useReveal()` 이 붙이는 `data-reveal` 로만 — 프리렌더·무 JS 에서는 아무것도
  숨지 않는다. `prefers-reduced-motion` 이면 발화 자체가 없다.
- **먹 캔버스** `<InkWash>` — 메인(`/`)은 `fullPage`: 페이지 전체가 지면이라
  스크롤해도 먹이 지면에 남는다. `/portfolio` 는 히어로 스코프. 먹 색은 정경 토큰
  `--kh-ink-wash` — 한지 위 먹빛, 송연 위 흰 안개. 먹이 마르면 rAF 완전 정지. 첫 낙묵은 카피 칼럼(가로 42%)에 찍는다 —
  66% 는 데스크탑에서 히어로 판 뒤라 보이지 않았다.
- **시스템 코어** `<SystemCore>` — 히어로의 밝은 카드 위에 먹선으로 그리는 운영 토폴로지 캔버스(요청이 gateway → 서비스 → kafka 로 흐른다). 범위(`.home-hero-visual`)가 판의 토큰을 밝은 값으로 바꾸고 캔버스는 그 값을 읽는다.
  배터리 계약은 먹과 같다(깨운 뒤 12초면 정지, 포인터·스크롤이 깨움). 색은 판의 토큰을 읽고 테마가 바뀌면 다시 읽는다.

**모바일 앱 셸** (`kh-shell.css`, 뷰포트 < 768px 에서만)

| 프리미티브 | 무엇 |
|---|---|
| `.kh-tabbar` / `KhTabBar` | 하단 탭바 — 호스트별 구성은 `shell/appShell.tsx`. 기와 먹빛 판, 활성은 긋기. resume·deal·게임 플레이 화면은 없음 |
| `.kh-sheet` / `KhSheet` | 바텀시트 — 먹빛 veil, 비대칭 귀, 드래그 닫기. 모바일의 다이얼로그 대체 |
| 카드 상태 배지 `.place-card-badges` | place 허브 결과 카드의 확인된 상태(휴무·무료·반려·무장애·주차) 최대 3 — 9999px, 항상 한 줄(24px). 상세 「배지 줄」과 다른 것. 부정값·모름은 그리지 않는다 |
| 상세 하단 행동 바 `.place-action-bar` | place 상세(≤640px) — 기와 먹빛 판(`.kh-slab` 범위), 행동 줄이 머리띠 밑으로 지나간 뒤에만. 길찾기·찜·공유·전화, 칸 44px 이상·높이 56px, 탭바 위에 앉는다 |
| `.kh-skeleton` | 스켈레톤 — 정경 톤 opacity pulse. **shimmer 그래디언트 금지** |
| 스택 전환 | RR7 `viewTransition` — 상세 진입 push / 뒤로 pop / 탭 간 cross-fade. 방향은 `<html data-nav>` |
| 공유 내비게이션 | 문서 최상단에서 공통 줄 표시. 스크롤하면 공통 줄을 150ms로 접고 최상단에서는 250ms로 펼친다. 서비스 줄은 화면 맨 위에 유지하며 동작 줄이기 설정에서는 즉시 전환한다. 모바일 서비스 줄도 유지하며 고정 높이는 `--gnb-height`로 전달 |

**주의**

- **한글에 대문자 변환·넓은 자간을 걸지 않는다.** 효과가 없고 자간만 벌어진다.
- **라벨 · 날짜 · 태그 · 숫자는 본문과 같은 글꼴로 쓴다** (`--kh-font-label`). 고정폭은 코드에만 쓴다(`--kh-font-code`) — 그 안의 한글과
  띄어쓰기는 본문 글꼴이 받는다(고정폭의 띄어쓰기 칸 0.6em 이 한글 낱말 사이를 벌린다). 클래스마다 글꼴을 따로 적지 않는다.
- **본문은 낱말 단위로 줄을 바꾼다** (`word-break: keep-all`, 브랜드 면 전체). 한 줄이어야 하는 버튼 라벨에는 `white-space: nowrap`.
- **연지 강조 낱말은 라이트 전용.** 어두운 바탕의 붉은 글자는 강조가 아니라 경고로
  읽힌다. 다크의 강조 자리는 청자색 액션이 갖는다.
- 그림자를 쓰지 않는다. 깊이는 면의 색 단차와 얇은 테두리로 만든다.
- **읽는 면은 밝다.** 목록·색인·결과는 찬 흰 바탕과 흰 카드(`.kh-card`)로 그린다. 어두운 판(`.kh-slab`)은 코드 조각과
  게임 카드에만 남긴다 — 판이 흔해지면 지면이 무거워진다.
- **브랜드의 먹빛·한지·황토는 머리띠와 하단 탭바에 남긴다.** 본문 면의 색을 남색·파랑으로 옮겨도 머리띠는 기와 먹빛 판이고
  활성 표시는 황토 괘선이다. 연지 강조 낱말과 황토 라벨(`01_`)도 그대로 둔다(메인 히어로의 제목은 시안대로 한 색이다).
- **뽑기 장치와 풍경은 그림처럼 부드럽게 그린다** — 밝은 면에서 깊은 면으로 흐르는 색, 옅은 선(`--draw-line`), 아래로 두께가 보이는 턱과 바닥에 지는 흐린 그림자. 굵은 외곽선은 쓰지 않는다.
  **색은 그림 색(`--art-*`)만 쓴다.** 브랜드 상수나 한 가지 선명한 색을 바탕에 섞어 만들지 않는다 — 어두운 정경에서 장치 색을 검은 바탕에 섞으면 검붉게 가라앉는다. 어두운 정경에서 장치가 놓이는 자리는 밤하늘 남색 하나로 두고, 장치 뒤에만 옅은 빛을 둔다. 그림 속의 흰 물건(주사위 · 등대)은 정경과 무관하게 흰 면(`--art-white`)이다.
  주사위 보드는 풀밭 위에 **뒤로 눕힌 판**이다(`--draw-tilt`). 말 · 주사위 · 나무는 판 위에 세워 그리고, 가운데는 연못이다.
  **그림은 운영자가 준 시안에서 잘라 쓰거나 새로 그린다.** 시안의 그림은 `portal-fe/src/assets/art/` 에 WebP 로 두고
  (게임 홈의 조종기 · 캡슐 기계 · 트로피 · 장르 아이콘 · 맺음 풍경, 메인의 히어로 풍경 · 뽑기 단추 그림), 물건 그림은 바탕을 걷어내 어느 정경에나 놓는다.
  칸에 실제 이름이 놓이고 말이 움직이는 주사위 보드와 뚜껑이 열리는 선물 상자는 코드로 그린다. 낮 풍경 그림은 어두운 정경에 그대로 걸지 않는다 —
  메인 히어로는 어두운 정경에서 벡터 밤 풍경으로 바꾸고, 게임 홈의 맺음 풍경은 어둡게 눌러 바탕에 녹인다.
  다른 보드게임의 이름·칸 이름·말·캐릭터·판 그림은 쓰지 않는다(주사위로 테두리를 도는 방식 같은 놀이 규칙은 누구나 쓸 수 있지만 표현은 아니다).
- **뽑기 장치는 결과를 먼저 정하고 그 값을 그린다.** 그리는 쪽이 결과를 따로 고르면 화면에 선 칸과 열리는 항목이 갈린다.
  주사위 눈·도착 칸·떨어진 캡슐·올라온 이름표가 결과와 같은지는 `components/draw/__tests__` 가 본다.
- **놀이 색은 채움 전용이다.** 치자·황토는 밝은 카드 위에서 3:1 에 못 미치므로 아이콘에 쓸 때는 본문색 쪽으로 섞어 쓴다.
- **처마 곡률은 폭을 따라 커진다.** 넓은 머리띠에 걸면 활처럼 휘므로 폭이 제한된 구획선에만 쓴다.
- **결은 어두운 면에만 쓴다.** 밝은 면에서는 1px 반복선이 결이 아니라 골판지로 읽히고, 값을
  낮춰도 해결되지 않는다 — 보일 만큼 올리면 줄무늬, 안 보일 만큼 내리면 없는 것과 같다.
  밝은 면의 결이 필요하면 CSS 가 아니라 텍스처 이미지를 써야 한다.
- **채움색과 글씨색을 나눈다** (`--ko-accent-text`, `--kh-ocher-text`). 같은 색이라도 바탕일 때와
  글자일 때 요구 대비가 다르다 — 청자 원색은 채움으로 8.6:1 이지만 글씨로는 2.03:1, 황토 원색은
  한지 위 글씨로 2.89:1 로 AA 에 못 미친다. 라이트의 황토 글씨는 `--kh-ocher-text`(#8a6346, 5.0:1),
  다크는 원색 그대로(6.04:1).
- 표에 세로선을 긋지 않는다. 격자가 촘촘해지면 지면이 서식이 된다.
- **아케이드는 표면이 아니라 카드가 어둡다.** 페이지는 모드를 따르고 게임 카드만
  판으로 고정한다 — "화면 속의 화면"이라 주변이 밝아져도 게임은 검은 화면이어야 한다.
- `.kh-section-head` 와 `.kh-rule` 을 겹쳐 쓰지 않는다. 괘선이 두 줄 그어진다.
- **디스펜서는 터치 기기에서 스크롤로 돌리지 않는다.** 엄지 아래에서 판이 계속 움직이면 읽을 수 없고 관성 스크롤과
  싸운다. 판은 멈춰 있고 44px "뽑기"가 두 바퀴 돌려 하나를 세우며, 뽑힌 것은 판 바로 아래에 온다. 옆으로 쓸면 돈다
  (`touch-action: pan-y`). 기준은 폭이 아니라 `pointer: coarse` 다. 항목이 최소 칸 수보다 적으면 있는 것을 돌려 채우되
  뽑히는 건 실제 항목뿐이고, 스핀 중에는 제목을 바꾸지 않다가 멈춘 뒤 한 번만 바꾼다.
  **두 단계** — 판이 움직이는 동안(스핀·드래그·스크롤)에는 정면 부근의 카드가 덱에서 살짝(18px) 올라왔다 내려가기만 하고,
  멈춘 뒤(스핀 종료·스냅·스크롤 260ms 정지)에야 한 장이 완전히 나와 얼굴을 보인다. 돌 때마다 카드가 튀어나오면 움직임만 보이지 뽑힘이 안 보인다.
  **올라오는 것은 한 장이 아니라 정면 ±2.4칸의 무리다** — 한 장만 올리면 스핀이 한 칸을 수십 ms 만에 지나가 눈에 안 보인다
  (실측: 올라온 카드 중앙값 1장 → 4장). 물결이 판을 도는 것으로 읽혀야 뽑히는 과정이 보인다.
  **그림은 정면 ±2칸에, 판이 멈춘 뒤에 붙는다** — 판이 돌면 모든 카드가 정면을 지나므로 주소를 얼굴에 그대로 박으면
  스핀 한 번에 전부 내려받는다(실측 18장 → 49장, 지금은 10장 → 15장). 옆으로 선 카드의 그림은 어차피 안 보인다.
  **터치에서는 40장까지만 꽂고 먼 카드는 요소 둘(보이는 면 하나·옆면 하나)로 줄인다** — 카드 한 장이 컴포지터 레이어
  다섯 개라 80장짜리 판이 폰에서 400 레이어를 넘겨 스크롤이 버벅였다. 같은 이유로 **페이지 고정 캔버스를 콘텐츠 아래에
  깔지 않는다** — 그 위에 그려지는 것 전부가 별도 레이어로 승격된다. 터치의 먹 캔버스는 히어로 안에만 둔다.
- **테마 전환은 누른 자리에서 먹처럼 번진다** (View Transitions, `data-theme-wipe`). 화면 전환(`data-nav`, kh-shell.css)과
  범위를 가른다 — 같은 `::view-transition-*(root)` 를 쓰므로 한쪽 규칙이 다른 쪽을 덮으면 안 된다.

## 11. Related

- 표준 (이 파일의 작성 규칙): [`docs/standards/design-md.md`](docs/standards/design-md.md)
- 컨벤션 (Why / 안티패턴 상세): [`docs/conventions/frontend-design.md`](docs/conventions/frontend-design.md), [`docs/conventions/design-system.md`](docs/conventions/design-system.md)
- 토큰 코드 (Source of truth — CSS): [`packages/design-system/src/tokens.css`](packages/design-system/src/tokens.css)
- 컴포넌트 코드: [`packages/design-system/src/components/`](packages/design-system/src/components/)
- 룩북: `quant/frontend/src/pages/PortfolioDemoPage.tsx`, `TrancheDemoPage.tsx`


## 13. Cafe surface — `--cafe-*` (`/cafe/**` only)

승인된 v3 모바일 시안(2026-10-22)을 따른다. 화면은 480px 읽기 폭, 20px 안쪽 여백,
44px 최소 터치 영역, 14–16px 카드 모서리와 둥근 검색창을 사용한다. 포털 공통 하단 탭바는 유지한다.
공유 design-system 버전과 토큰은 변경하지 않는다. 이 절의 로컬 표면 버전만 root 문서 minor에 반영한다.

토큰 정의의 실행 원본은 `portal-fe/src/pages/rank/CafePage.css`의 `.cafe-page`와
`:root[data-theme='dark'] .cafe-page`다. 카페 자식 요소에만 적용하고 다른 서비스와 공통 내비게이션으로 전파하지 않는다.
기존 주변 지도/매장 화면의 `--ko-*` 참조는 이 스코프 안에서 카페 토큰으로 연결한다.

| 역할 / 토큰 | Light | Dark |
|---|---|---|
| `--cafe-bg` / `surface` / `soft` | `#f7f8f6` / `#ffffff` / `#f4f3ef` | `#182125` / `#202d32` / `#2b383d` |
| `--cafe-text` / `muted` | `#202a28` / `#606569` | `#f3f4ed` / `#bdc8c9` |
| `--cafe-line` | `#e8ebe8` | `#425257` |
| `--cafe-cta` / `on-cta` | `#244d46` / `#ffffff` | `#b5ddd8` / `#133b40` |
| `--cafe-active` / `active-text` | `#d9eee3` / `#174d3b` | `#25483e` / `#d5f4df` |
| `--cafe-sugar-bg` / `sugar-text` | `#fceced` / `#a51c39` | `#442c36` / `#ffbed0` |
| `--cafe-caffeine-bg` / `caffeine-text` | `#e1f1fa` / `#174765` | `#294450` / `#d0edf9` |
| `--cafe-kcal-bg` / `kcal-text` | `#fcf2e2` / `#864619` | `#42362a` / `#f6d3a7` |
| `--cafe-icon-sugar-top` / `sugar-front` / `sugar-side` | `#8dcc65` / `#59a441` / `#32823c` | `#a6dc85` / `#75b859` / `#4b9456` |
| `--cafe-icon-flame-outer` / `flame-inner` | `#ff7047` / `#d94332` | `#ff8b67` / `#ef6552` |
| `--cafe-banner` / `banner-text` | `#fff1d3` / `#3c321e` | `#403726` / `#f9e2b8` |
| `--cafe-badge-bg` / `badge-text` | `#e1f1fa` / `#174765` | `#294450` / `#d0edf9` |

수치의 높고 낮음으로 색을 바꾸지 않는다. 당류는 분홍, 카페인은 파랑, 칼로리는 주황으로 고정하고
조건 결과 카드는 중립 배경을 사용한다. 단위·제목·최저 배지의 문자로 색상 이외 신호를 함께 제공한다.
기본 본문·보조 본문·활성·CTA·세 지표·배너·배지·브랜드 이니셜의 18쌍을 두 테마에서 검사했다.
WCAG sRGB 상대 휘도 계산상 최소 대비는 light **5.31:1**, dark **7.07:1**로 4.5:1을 넘는다.
`CafeDesign.test.ts`가 이 대비와 색상 토큰 경계를 검증한다.

음료 장식은 직접 생성한 투명 배경 WebP 12종을 로컬 `/cafe/drinks/`에서 불러온다.
`cafeDrinkImages.ts`의 `cafeDrinkImages` 매핑을 사용하고, 로드 실패 시 기존 `CafeCup` SVG로 대체한다.
이미지는 장식용(`alt=""`)이며 브랜드 로고나 공식 제품 사진을 사용하지 않는다. `--cafe-art-*` 고정 토큰은
커피 갈색, 라떼 크림, 에이드 노랑, 스무디 분홍, 말차 녹색을 구분한다.
`--cafe-brand-{green,blue,yellow,purple,brown,teal}`은 브랜드명 첫 글자 원의 고정 배경이며
`--cafe-brand-on-dark` / `--cafe-brand-on-yellow`가 글자색이다. 영양 상태나 수치에 따라 바뀌지 않는다.
조건 타일은 녹색 설탕 큐브 3개(아래 2개·위 1개), S자 홈의 갈색 원두, 주황·빨강 불꽃 SVG를 사용한다.
큐브의 세 면과 불꽃 두 겹은 `--cafe-icon-*`, 원두는 기존 `--cafe-art-*` 토큰을 따른다.
장식은 `aria-hidden`이고 원천·제품 사진이나 공식 로고로 오인시키지 않는다.

Popover는 버튼과 그룹, 확장 상태, Escape/바깥 클릭 닫기, 닫을 때 포커스 복원을 제공한다.
상세 탭은 좌우/Home/End 키를 지원하고, 범위 입력은 라벨과 현재 값·단위를 읽는다.
`prefers-reduced-motion`에서 모션을 제거한다. 위치는 기존 명시적 액션·메모리 보관 계약을 유지한다.
