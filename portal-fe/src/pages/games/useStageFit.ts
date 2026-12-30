import { type CSSProperties, useCallback, useEffect, useRef, useState } from 'react';

// 잰 값이 있을 때의 하한 — 너무 크게 잡으면 작은 캔버스 아래에 빈 공간이 남는다.
const MIN_H = 200;
const MAX_H = 900;
// Stage scroll margin (12px) and bottom breathing room (12px), besides the measured service row.
const VIEW_SPACING = 24;

/**
 * 데스크톱에서 캔버스 비율로 정하는 높이의 상한 — 창 안에 무대가 다 들어오는 높이.
 * 세로형 캔버스는 폭에 맞추면 900 상한까지 커져 화면 밖으로 반이 잘렸다(1440×900 창에서
 * 무대가 470px 에서 시작해 900px 높이).
 */
function viewCap() {
  if (typeof window === 'undefined') return MAX_H;
  const rowHeight = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--gnb-height'));
  return Math.max(MIN_H, Math.min(MAX_H, window.innerHeight - (Number.isFinite(rowHeight) ? rowHeight : 64) - VIEW_SPACING));
}

/** 좁은 터치 화면 — 여기서는 게임에 화면을 통째로 준다(몰입 모드). */
function isImmersiveViewport() {
  if (typeof window === 'undefined') return false;
  const coarse = window.matchMedia?.('(pointer: coarse)').matches ?? false;
  return coarse && Math.min(window.innerWidth, window.innerHeight) <= 860;
}

/**
 * 게임 iframe 의 높이를 정한다. 화면 종류에 따라 **방식이 다르다**.
 *
 * ## 모바일: 재지 않는다
 *
 * 내용을 재서 높이를 정하면 되먹임이 생긴다. 게임 안의 `lib/touch.js` 는 자기 뷰포트
 * (= iframe 높이)를 보고 캔버스와 조작 영역을 배치하는데, 그 결과를 다시 재서 iframe 높이로
 * 삼으면 서로가 서로의 입력이 된다. 실측으로 두 종착점이 나왔다:
 *  - 메뉴에서 패널 높이가 iframe 을 밀어 올려 상한 900px 까지 증가 (캔버스는 217px)
 *  - 플레이 중에는 218px 로 붕괴 → 게임 쪽에서 390×218 을 **가로모드로 오인** →
 *    조작 영역을 0 으로 두고 높이에 맞춰 캔버스를 줄인 채 고정
 * "화면이 세로로 무한히 늘어난다 / 플레이 중 창이 작아진다" 가 같은 원인의 두 얼굴이었다.
 *
 * 그래서 모바일에서는 iframe 을 **뷰포트 크기 오버레이**로 띄우고(호출 쪽이 immersive 로
 * 처리) 높이 계산을 아예 하지 않는다. 게임은 확정된 크기를 받아 그 안에서만 배치한다 —
 * 의존 방향이 한쪽으로 흐르므로 진동할 여지가 없다.
 *
 * ## 데스크톱: 내용에 맞춘다
 *
 * 조작 패드가 없어 게임이 뷰포트 높이를 보지 않으므로 되먹임이 없다. 고정 높이(560px)면
 * 가로형 캔버스 위아래로 빈 공간이 남으므로 캔버스 비율·패널·흐름 내용 중 최대값을 쓴다.
 */
/**
 * 몰입 모드 상자의 높이 — **보이는 높이**여야 한다.
 *
 * `position:fixed; inset:0` 은 레이아웃 뷰포트를 채우는데, 모바일 브라우저의 레이아웃
 * 뷰포트는 주소창이 숨은 상태 기준이다. 주소창이 떠 있는 동안 상자 아래쪽은 화면 밖으로
 * 밀리고, 하필 조이스틱이 그 잘리는 띠에 있어서 "터치패드가 안 보인다"가 됐다.
 * 게임 쪽에서는 고칠 수 없다 — iframe 안에서 `100dvh` 는 그냥 iframe 높이이고,
 * 주소창의 존재 자체를 알 수 없다. 그래서 호스트가 재서 그만큼만 준다.
 *
 * 뷰포트는 게임이 바꿀 수 없으므로 useStageFit 의 "모바일에서는 내용을 재지 않는다" 원칙은
 * 그대로다 — 재는 대상이 내용이 아니라 창이라 되먹임이 생기지 않는다.
 * 전체화면 중에는 브라우저 크롬이 없어 상자가 곧 화면이므로 높이를 지정하지 않는다.
 *
 * **둘 중 작은 쪽을 쓴다.** 어느 한 값도 혼자서는 "보이는 높이"가 아니다 — 브라우저마다
 * 크롬을 어느 값에 반영하는지가 다르다. 갤럭시 S23 울트라 실측:
 *
 *   삼성인터넷 30  innerHeight 702, visualViewport 882 (화면 883 과 같음, 크롬 미반영)
 *   카톡 WebView   innerHeight 798, visualViewport 790
 *   크롬 안드로이드 innerHeight 는 주소창 숨은 기준(큼), visualViewport 가 줄어듦
 *
 * 삼성인터넷 값을 그대로 믿으면 상자가 보이는 영역보다 180px 커져 조이스틱이 화면 아래로
 * 밀려난다 — 고치려던 증상을 오히려 더 키운다. min 이면 세 경우 다 맞는다.
 */
function visibleHeight(): number | null {
  if (typeof window === 'undefined') return null;
  if (document.fullscreenElement) return null;
  const visual = window.visualViewport?.height ?? Number.POSITIVE_INFINITY;
  return Math.round(Math.min(window.innerHeight, visual));
}

/**
 * `portraitGame` 은 카탈로그 orientation — 세로 게임은 잴 결과(창 높이)를 미리 알므로 처음부터 그
 * 높이로 띄운다. 기본 560 으로 띄웠다가 로드 뒤 늘리면 시작하자마자 무대가 한 번 튄다.
 * 나머지는 첫 측정 전까지 16:9 로 띄운다 — 가로 게임 캔버스가 대부분 16:9 근처라(1150px 폭에서
 * 잰 값 642~690) 560 에서 시작하면 로드 직후 100px 가까이 늘어났다. 창에 맞춰 캔버스를 다시
 * 잡는 게임은 처음 받은 높이를 그대로 쓰므로 이 값이 곧 최종값이다.
 */
export function useStageFit(active: boolean, forceImmersive = false, portraitGame = false) {
  const ref = useRef<HTMLIFrameElement | null>(null);
  const [height, setHeight] = useState<number | null>(null);
  const [responsiveImmersive, setImmersive] = useState(isImmersiveViewport);
  const immersive = forceImmersive || responsiveImmersive;
  const [portrait, setPortrait] = useState(() => window.innerHeight >= window.innerWidth);
  const [stageHeight, setStageHeight] = useState<number | null>(visibleHeight);

  const measure = useCallback(() => {
    const frame = ref.current;
    if (!frame) return;
    let doc: Document | null = null;
    try {
      doc = frame.contentDocument;
    } catch {
      return; // 크로스 오리진 — CSS 기본값 유지
    }
    const canvas = doc?.querySelector('canvas');
    const width = frame.clientWidth;
    if (!doc || !width) {
      setHeight(null);
      return;
    }
    // 캔버스 없는 게임(DOM 기반 데일리 퍼즐 등)도 있다 — 그때는 아래 흐름·패널 높이만 쓴다.
    const canvasFit = canvas && canvas.width && canvas.height ? width / (canvas.width / canvas.height) : 0;

    // 떠 있는 패널이 필요로 하는 높이. **scrollHeight 를 쓰는 게 핵심** — 패널은 컨테이너를
    // 덮도록 만들어져 있어(inset:0) 실제 표시 높이는 iframe 높이를 그대로 따라간다.
    // scrollHeight 는 내용이 정하는 값이라 컨테이너 높이와 무관해 고정점이 된다.
    let panelNeed = 0;
    const view = doc.defaultView;
    doc.querySelectorAll<HTMLElement>('.panel, #menu, #endPanel, [data-stage-panel]').forEach((el) => {
      if (el.hasAttribute('hidden')) return;
      // offsetParent 로 판정하면 안 된다 — position:fixed 요소는 항상 null 이다.
      const cs = view?.getComputedStyle(el);
      if (!cs || cs.display === 'none' || cs.visibility === 'hidden') return;
      // **넘칠 때만 더 달라고 한다.** `scrollHeight` 는 내용이 상자보다 짧으면 내용 높이가
      // 아니라 **상자 높이**를 돌려준다. 패널이 iframe 을 덮고 있으면(inset:0) 그 값이 곧 지금
      // iframe 높이라, 거기에 8 을 더해 다음 높이로 삼으면 잰 값이 자기 입력이 되어 매번 8px 씩
      // 자란다 (2026-08-30 실측: 진입 후 560 → 711 까지 8px 계단, 멈추지 않았다).
      //
      // 딱 맞을 때 0 으로 두지 않고 **지금 높이를 그대로** 돌려주는 이유는, 패널이 유일한
      // 신호인 게임(캔버스도 흐름 내용도 없는 것)에서 높이가 하한으로 떨어졌다가 넘쳐서
      // 다시 커지는 진동이 생기기 때문이다.
      if (el.scrollHeight > 0) {
        const need = el.scrollHeight > el.clientHeight ? el.scrollHeight + 8 : el.clientHeight;
        panelNeed = Math.max(panelNeed, need);
      }
    });

    // 메뉴가 곧 본문인 게임(방치형 상점 목록 등)은 캔버스·패널만 재면 모자라 내용이 잘린다.
    // body 의 **흐름 자식** 높이 합을 쓴다 — 떠 있는 요소(fixed/absolute)는 제외해야 하고,
    // scrollHeight 로 컨테이너를 재면 iframe 높이를 따라가 되먹임이 생기므로 쓰지 않는다.
    // 높이를 **더하지 않고** 가장 아래 자식의 끝을 본다 — 합산은 margin 을 놓쳐 모자란다.
    let flowNeed = 0;
    Array.from(doc.body.children).forEach((child) => {
      const el = child as HTMLElement;
      const cs = view?.getComputedStyle(el);
      if (!cs || cs.position === 'fixed' || cs.position === 'absolute' || cs.display === 'none') return;
      // **캔버스를 담은 자식은 세지 않는다.** 그 높이는 캔버스 높이고, 캔버스는 iframe 에
      // 맞춰 잡히므로(유니티 템플릿) 그 값이 곧 지금 iframe 높이다 — 다시 높이로 삼으면
      // 자기 입력이 되어 조금씩 커진다. 캔버스 몫은 위의 canvasFit 이 비율로 이미 재고 있다.
      if (canvas && el.contains(canvas)) return;
      flowNeed = Math.max(flowNeed, el.offsetTop + el.offsetHeight + (parseFloat(cs.marginBottom) || 0));
    });
    if (flowNeed > 0) flowNeed += parseFloat(view?.getComputedStyle(doc.body).paddingBottom || '0') || 0;

    // 창 상한은 캔버스 몫에만 건다 — 패널·흐름 내용은 잘리면 못 읽으므로 원래대로 MAX_H 까지 준다.
    const fitted = Math.max(Math.min(canvasFit, viewCap()), panelNeed, flowNeed);
    // 잴 것이 아직 없으면(게임 문서가 뜨기 전) 지금 높이를 둔다. 하한으로 줄이면 창 크기에 맞춰
    // 그리는 게임은 그 높이가 곧 캔버스 비율이 되어 다시 커지지 못한다.
    if (fitted <= 0) return;
    setHeight(Math.min(MAX_H, Math.max(MIN_H, Math.round(fitted))));
  }, []);

  // 회전하면 몰입 여부가 바뀔 수 있다 (태블릿 경계).
  // 주소창이 접히고 펴질 때마다 보이는 높이가 바뀌므로 visualViewport 도 같이 듣는다.
  useEffect(() => {
    const sync = () => {
      setImmersive(isImmersiveViewport());
      setPortrait(window.innerHeight >= window.innerWidth);
      setStageHeight(visibleHeight());
    };
    const vv = window.visualViewport;
    window.addEventListener('resize', sync);
    window.addEventListener('orientationchange', sync);
    document.addEventListener('fullscreenchange', sync);
    vv?.addEventListener('resize', sync);
    vv?.addEventListener('scroll', sync);
    return () => {
      window.removeEventListener('resize', sync);
      window.removeEventListener('orientationchange', sync);
      document.removeEventListener('fullscreenchange', sync);
      vv?.removeEventListener('resize', sync);
      vv?.removeEventListener('scroll', sync);
    };
  }, []);

  useEffect(() => {
    if (!active || immersive) return;
    const frame = ref.current;
    if (!frame) return;
    let observer: MutationObserver | null = null;
    let timer = 0;
    const schedule = () => {
      window.clearTimeout(timer);
      timer = window.setTimeout(measure, 120);
    };
    const onLoad = () => {
      measure();
      window.setTimeout(measure, 400);
      // 메뉴 ↔ 플레이 ↔ 결과 전환은 hidden 토글로 일어난다 — 표시가 바뀌면 다시 잰다.
      const doc = (() => {
        try {
          return frame.contentDocument;
        } catch {
          return null;
        }
      })();
      if (doc?.body) {
        observer = new MutationObserver(schedule);
        observer.observe(doc.body, { attributes: true, subtree: true, attributeFilter: ['hidden', 'style', 'class'] });
      }
    };
    const header = document.querySelector('.gnb');
    const headerObserver = header && typeof ResizeObserver !== 'undefined' ? new ResizeObserver(schedule) : null;
    if (header) headerObserver?.observe(header);
    frame.addEventListener('load', onLoad);
    window.addEventListener('resize', schedule);
    window.addEventListener('orientationchange', schedule);
    return () => {
      window.clearTimeout(timer);
      observer?.disconnect();
      headerObserver?.disconnect();
      frame.removeEventListener('load', onLoad);
      window.removeEventListener('resize', schedule);
      window.removeEventListener('orientationchange', schedule);
    };
  }, [active, immersive, measure]);

  // 첫 측정 전에도 세로 게임은 창 높이로 시작한다 — 측정 결과가 같은 값이라 로드 뒤 튀지 않는다
  const initial = active && portraitGame ? viewCap() : null;
  const fitted = immersive ? null : (height ?? initial);
  // 높이를 아직 모르는 가로 게임은 폭에 비율로 맞춘다 — 폭은 레이아웃이 정하므로 CSS 가 계산한다
  const frameStyle: CSSProperties | undefined = fitted
    ? { height: `${fitted}px`, minHeight: 0 }
    : active && !immersive
      ? { aspectRatio: '16 / 9', maxHeight: `${viewCap()}px`, minHeight: 0 }
      : undefined;
  return { ref, height: fitted, frameStyle, immersive, portrait, stageHeight };
}
