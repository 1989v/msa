import { createContext, useContext, useEffect, useLayoutEffect, useMemo, useRef, useState, type KeyboardEvent } from 'react';
import GNB from '../../components/GNB';
import { useHeritageSurface } from '../../hooks/useHeritageSurface';
import { PORTAL_PAGES, breadcrumbJsonLd, portalUrl, techArticleJsonLd } from '../../seo/copy.mjs';
import { useSeo } from '../../seo/useSeo';
import { NODE_H, NODE_W, layoutDiagram, type DrillDiagram } from './drillLayout';
import { STATUS_LABEL, codeUrl, openPaths, type AppliedStatus } from './drillModel.mjs';
import { DRILL_NAV, type DrillPage } from './drillPages.mjs';
import ConceptFinder from './ConceptFinder';
import './TechDrillPage.css';

interface CodeRef {
  path: string;
  start: number;
  end: number;
  note?: string;
  snippet: string;
}
interface Concept {
  name: string;
  kind: string;
  description: string;
  applied?: { status: AppliedStatus; summary?: string; facts?: { label: string; value: string }[] };
  code?: CodeRef[];
}
interface Step {
  owner: string;
  id: string;
}
export interface DrillData {
  root: string;
  updated: string;
  sourceHash: string;
  concepts: Record<string, Concept>;
  diagrams: Record<string, DrillDiagram>;
}

/** 빌드 커밋은 HTML 에만 적는다 — 코드나 데이터에 넣으면 배포마다 이 청크와 부르는 청크의 이름이 바뀐다. */
const buildCommit = () => document.querySelector<HTMLMetaElement>('meta[name="build-commit"]')?.content || 'dev';

const DrillContext = createContext<DrillData | null>(null);
function useDrill(): DrillData {
  const drill = useContext(DrillContext);
  if (!drill) throw new Error('DrillContext 밖에서 그렸다');
  return drill;
}

const TABS = [
  ['concept', '개념'],
  ['applied', '현재 적용 상태'],
  ['code', '코드'],
] as const;
type Tab = (typeof TABS)[number][0];
/** 이 폭보다 좁으면 그림을 세로로 그린다 */
const VERTICAL_BELOW = 640;
/** 노드 제목은 상자에 안 들어가면 이 크기까지 줄인다 */
const LABEL_MIN_PX = 11;
/** 노드 제목이 들어갈 폭 — 왼쪽 여백 12, 오른쪽은 상태 점 자리 */
const LABEL_ROOM = NODE_W - 32;
/** 제목 줄 간격 — 여러 줄 제목이 있는 그림은 늘어난 줄 수만큼 상자를 키운다 */
const LABEL_LINE = 17;

let measureCtx: CanvasRenderingContext2D | null | undefined;
/** 굵은 14px 제목의 폭. 캔버스가 없으면(jsdom · 서버) 글자 수로 어림한다 */
function labelWidth(text: string): number {
  if (measureCtx === undefined) {
    const real = typeof document !== 'undefined' && !navigator.userAgent.includes('jsdom');
    measureCtx = real ? document.createElement('canvas').getContext('2d') : null;
  }
  if (!measureCtx) return [...text].reduce((w, ch) => w + (/[가-힣]/.test(ch) ? 14 : 8), 0);
  measureCtx.font = `700 14px ${getComputedStyle(document.body).fontFamily}`;
  return measureCtx.measureText(text).width;
}

/** 제목은 이 줄 수까지 접는다 — 넘치면 마지막 줄에 몰고 글자를 줄인다 */
const LABEL_MAX_LINES = 3;

/** 단어 단위로 폭에 맞춰 접는다. 「·」 같은 구분 기호는 앞 단어에 붙여 줄 머리에 오지 않게 한다 */
function wrapWords(text: string): string[] {
  const words = text.split(' ').reduce<string[]>((acc, w) => {
    if (acc.length && /^[·—+]$/.test(w)) acc[acc.length - 1] += ` ${w}`;
    else acc.push(w);
    return acc;
  }, []);
  const lines: string[] = [];
  let cur = '';
  for (const w of words) {
    const next = cur ? `${cur} ${w}` : w;
    if (cur && labelWidth(next) > LABEL_ROOM) {
      lines.push(cur);
      cur = w;
    } else cur = next;
  }
  if (cur) lines.push(cur);
  return lines;
}

/** 상자에 안 들어가는 제목은 여러 줄로 — 괄호 설명 앞에서 먼저 끊고, 그래도 넘치면 단어 단위로 접는다 */
function labelLines(name: string): string[] {
  if (labelWidth(name) <= LABEL_ROOM) return [name];
  const paren = name.indexOf(' (');
  const parts = paren > 0 ? [name.slice(0, paren), name.slice(paren + 1)] : [name];
  const lines = parts.flatMap(wrapWords);
  if (lines.length <= LABEL_MAX_LINES) return lines;
  return [...lines.slice(0, LABEL_MAX_LINES - 1), lines.slice(LABEL_MAX_LINES - 1).join(' ')];
}
/** 가로 배치는 화면에 맞춰 줄이되 이 배율 아래로는 줄이지 않고 그림 상자 안에서 가로로 넘긴다 */
const MIN_SCALE = 0.72;

function readHash(paths: Map<string, Step[]>): Step[] {
  if (typeof window === 'undefined') return [];
  const id = decodeURIComponent(window.location.hash.slice(1));
  return paths.get(id) ?? [];
}

/** 상자 폭 — 처음 한 번은 레이아웃 전이라 창 폭으로 짐작한다 */
function useWidth<T extends HTMLElement>() {
  const ref = useRef<T>(null);
  const [width, setWidth] = useState(() => (typeof window === 'undefined' ? 1200 : Math.min(window.innerWidth, 1200)));
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el) return;
    // 안쪽 여백을 뺀 폭 — 아래 ResizeObserver 의 contentRect 와 같은 기준이어야 첫 그림이 여백만큼 넘치지 않는다
    const cs = getComputedStyle(el);
    const content = el.clientWidth - parseFloat(cs.paddingLeft || '0') - parseFloat(cs.paddingRight || '0');
    setWidth(content > 0 ? Math.round(content) : width);
    if (typeof ResizeObserver === 'undefined') return;
    const ro = new ResizeObserver(([entry]) => setWidth(Math.round(entry.contentRect.width)));
    ro.observe(el);
    return () => ro.disconnect();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  return [ref, width] as const;
}

function Diagram({ owner, picked, onPick }: { owner: string; picked?: string; onPick: (id: string) => void }) {
  const drill = useDrill();
  const [ref, width] = useWidth<HTMLDivElement>();
  const diagram = drill.diagrams[owner];
  const vertical = width < VERTICAL_BELOW;
  // 세로 배치는 줄이지 않고 화면 폭에 맞춰 접는다 — 줄이면 휴대폰에서 글자가 10px 아래로 내려가 읽기 어렵다
  const lines = useMemo(
    () =>
      new Map(
        diagram.nodes.flatMap((n) => [n.id, ...(n.lanes ?? [])]).map((id) => [id, labelLines(drill.concepts[id].name)] as const),
      ),
    [diagram, drill],
  );
  const nodeH = NODE_H + (Math.max(1, ...[...lines.values()].map((l) => l.length)) - 1) * LABEL_LINE;
  const layout = useMemo(
    () => layoutDiagram(diagram, { vertical, maxWidth: vertical ? width - 8 : width, nodeH }),
    [diagram, vertical, width, nodeH],
  );
  const svgRef = useRef<SVGSVGElement>(null);
  // 상자 폭은 고정이라 긴 제목은 그 노드만 글자를 줄여 넣는다 — 글꼴이 늦게 오면 폭이 달라지므로 그때 한 번 더
  useLayoutEffect(() => {
    const fit = () =>
      svgRef.current?.querySelectorAll<SVGTextElement>('.td-label').forEach((t) => {
        if (typeof t.getComputedTextLength !== 'function') return;
        t.style.fontSize = '';
        const room = Number(t.dataset.room);
        const spans = [...t.querySelectorAll('tspan')];
        const len = Math.max(...spans.map((x) => x.getComputedTextLength()), 0);
        if (len > room) t.style.fontSize = `${Math.max(LABEL_MIN_PX, (parseFloat(getComputedStyle(t).fontSize) * room) / len)}px`;
      });
    fit();
    document.fonts?.ready.then(fit);
  }, [layout]);
  if (layout.boxes.length === 0) return <div ref={ref} />;
  const statusOf = (id: string) => drill.concepts[id]?.applied?.status;
  const fit = Math.max(Math.min(layout.width, width - 8), Math.round(layout.width * MIN_SCALE));
  const marker = `td-arrow-${owner}`;
  const key = (id: string) => (e: KeyboardEvent) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      onPick(id);
    }
  };
  const node = (id: string, x: number, y: number, w: number, h: number, hasDetail: boolean) => {
    const c = drill.concepts[id];
    const status = statusOf(id);
    const sub = drill.diagrams[id];
    const more = !hasDetail ? '' : sub.nodes.length > 0 ? ', 상세 다이어그램 있음' : ', 하위 개념 있음';
    const label = lines.get(id) ?? [c.name];
    // 여러 줄 제목이 있는 그림은 상자가 커진다 — 줄이 적은 노드는 글자 묶음을 위아래 가운데에
    const top = (h - NODE_H - (label.length - 1) * LABEL_LINE) / 2;
    const aria = `${c.name}${status ? `, ${STATUS_LABEL[status]}` : ''}${more}`;
    return (
      <g
        key={id}
        className={`td-node${status === 'NONE' ? ' is-none' : ''}${id === picked ? ' is-picked' : ''}`}
        transform={`translate(${x},${y})`}
        role="button"
        tabIndex={0}
        aria-label={aria}
        aria-expanded={id === picked}
        onClick={() => onPick(id)}
        onKeyDown={key(id)}
      >
        {hasDetail && <rect className="td-stack" x={5} y={5} width={w} height={h} rx={4} />}
        <rect className="td-box" width={w} height={h} rx={4} />
        {status && <circle className={`td-dot is-${status.toLowerCase()}`} cx={w - 12} cy={13} r={4} />}
        <text className="td-label" x={12} y={24 + top} data-room={w - 32}>
          {label.map((t, i) => (
            <tspan key={i} x={12} dy={i ? LABEL_LINE : 0}>
              {t}
            </tspan>
          ))}
        </text>
        <text className="td-kind" x={12} y={43 + (label.length - 1) * LABEL_LINE + top}>
          {status ? STATUS_LABEL[status] : '기록 없음'}
        </text>
        {hasDetail && (
          <text className="td-more" x={w} y={h + 16} textAnchor="end">
            [상세보기]
          </text>
        )}
      </g>
    );
  };
  return (
    <div className="td-canvas" ref={ref}>
      <svg
        ref={svgRef}
        viewBox={`0 0 ${layout.width} ${layout.height + 12}`}
        width={fit}
        height={Math.round(((layout.height + 12) * fit) / layout.width)}
        role="group"
        aria-label={`${drill.concepts[owner].name} 다이어그램`}
      >
        <defs>
          <marker id={marker} viewBox="0 0 10 10" refX={9} refY={5} markerWidth={7} markerHeight={7} orient="auto-start-reverse">
            <path d="M0,0 L10,5 L0,10 z" className="td-arrowhead" />
          </marker>
        </defs>
        {layout.routes.map((r) => (
          <g key={`${r.from}>${r.to}`} className="td-edge">
            <path d={r.d} markerEnd={`url(#${marker})`} />
            {r.label && (
              <text x={r.lx} y={r.ly - 5} textAnchor={r.anchor ?? 'middle'}>
                {r.label}
              </text>
            )}
          </g>
        ))}
        {layout.boxes.map((b) =>
          b.lanes.length === 0 ? (
            node(b.id, b.x, b.y, b.w, b.h, Boolean(drill.diagrams[b.id]))
          ) : (
            <g key={b.id} className="td-group">
              <rect className="td-frame" x={b.x} y={b.y} width={b.w} height={b.h} rx={6} />
              <text
                className={`td-group-head${b.id === picked ? ' is-picked' : ''}`}
                x={b.x + 12}
                y={b.y + 19}
                role="button"
                tabIndex={0}
                aria-label={`${drill.concepts[b.id].name}${statusOf(b.id) ? `, ${STATUS_LABEL[statusOf(b.id)!]}` : ''}, 묶음`}
                onClick={() => onPick(b.id)}
                onKeyDown={key(b.id)}
              >
                {drill.concepts[b.id].name} ↗
              </text>
              {b.lanes.map((l) => node(l.id, l.x, l.y, l.w, l.h, Boolean(drill.diagrams[l.id])))}
            </g>
          ),
        )}
      </svg>
    </div>
  );
}

function Related({
  owner,
  picked,
  onPick,
  title = '관련 개념',
}: {
  owner: string;
  picked?: string;
  onPick: (id: string) => void;
  title?: string;
}) {
  const drill = useDrill();
  const related = drill.diagrams[owner]?.related ?? [];
  if (related.length === 0) return null;
  return (
    <div className="td-related">
      <p className="td-related-title">{title}</p>
      <ul>
        {related.map((id) => {
          const status = drill.concepts[id]?.applied?.status;
          return (
            <li key={id}>
              <button type="button" className={`td-chip${id === picked ? ' is-picked' : ''}`} aria-expanded={id === picked} onClick={() => onPick(id)}>
                {status && <span className={`td-chip-dot is-${status.toLowerCase()}`} aria-hidden="true" />}
                {drill.concepts[id].name}
                {status && <span className="td-visually-hidden">, {STATUS_LABEL[status]}</span>}
              </button>
            </li>
          );
        })}
      </ul>
    </div>
  );
}

function TabBody({ c, tab }: { c: Concept; tab: Tab }) {
  if (tab === 'concept') return <p>{c.description}</p>;
  if (tab === 'applied') {
    if (!c.applied) return <p className="td-empty">이 서비스에 적용한 기록이 없습니다.</p>;
    return (
      <>
        {c.applied.summary && <p>{c.applied.summary}</p>}
        {c.applied.facts && c.applied.facts.length > 0 && (
          <dl className="td-facts">
            {c.applied.facts.map((f) => (
              <div key={f.label}>
                <dt>{f.label}</dt>
                <dd>{f.value}</dd>
              </div>
            ))}
          </dl>
        )}
      </>
    );
  }
  if (!c.code || c.code.length === 0) return <p className="td-empty">연결된 코드가 없습니다.</p>;
  return (
    <>
      {c.code.map((ref) => (
        <figure key={`${ref.path}:${ref.start}`} className="td-code">
          <figcaption>
            <a href={codeUrl(ref, buildCommit())} target="_blank" rel="noopener noreferrer">
              {ref.path.split('/').pop()} <span className="td-lines">L{ref.start}–{ref.end}</span> · GitHub ↗
            </a>
            <span className="td-path">{ref.path}</span>
            {ref.note && <span className="td-note">{ref.note}</span>}
          </figcaption>
          <pre>
            <code>
              {ref.snippet.split('\n').map((line, i) => (
                <span key={i} className="td-line">
                  <span className="td-ln" aria-hidden="true">
                    {ref.start + i}
                  </span>
                  {line}
                  {'\n'}
                </span>
              ))}
            </code>
          </pre>
        </figure>
      ))}
    </>
  );
}

/**
 * 펼친 한 단계 — 머리 → 상세 다이어그램 → 탭. 단계들은 같은 폭의 카드로 차례로 쌓는다.
 * 안쪽에 들여 넣으면 단계가 깊어질수록 왼쪽 띠가 겹치고 그림 폭이 줄어든다 — 경계는 카드 간격과 머리 띠가 가른다.
 */
function Level({
  index,
  path,
  pick,
  close,
  navigate,
  focusSibling,
}: {
  index: number;
  path: Step[];
  pick: (level: number, owner: string) => (id: string) => void;
  close: (level: number) => void;
  navigate: (level: number) => void;
  focusSibling: () => void;
}) {
  const drill = useDrill();
  const [tab, setTab] = useState<Tab>('concept');
  const step = path[index];
  const c = drill.concepts[step.id];
  const status = c.applied?.status;
  const tabsRef = useRef<HTMLDivElement>(null);
  const move = (e: KeyboardEvent, i: number) => {
    if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
    e.preventDefault();
    const next = TABS[(i + (e.key === 'ArrowRight' ? 1 : TABS.length - 1)) % TABS.length][0];
    setTab(next);
    tabsRef.current?.querySelector<HTMLButtonElement>(`[data-tab="${next}"]`)?.focus();
  };
  const crumbs = path.slice(0, index + 1).map((s) => drill.concepts[s.id].name).join(' › ');
  // 하위 개념이 있어도 서로 흐름이 없으면 노드가 0개다 — 그때는 그림 대신 하위 개념 목록으로 보인다
  const sub = drill.diagrams[step.id];
  const onPick = pick(index + 1, step.id);
  const parent = drill.diagrams[step.owner];
  const siblings = [...new Set([
    ...(parent?.nodes.flatMap((n) => [n.id, ...(n.lanes ?? [])]) ?? []),
    ...(parent?.related ?? []),
  ])].filter((id) => id !== step.id && !path.slice(0, index).some((s) => s.id === id));
  return (
    <section className={`td-level td-depth-${index + 1}`} id={`td-level-${index}`} aria-label={`${c.name} 상세`} tabIndex={-1}>
      <div className="td-level-head">
        <span className="td-depth" aria-hidden="true">
          {index + 1}
        </span>
        <div className="td-who">
          <p className="td-kicker">
            {index + 1}단계 · {crumbs}
          </p>
          <h3>
            {c.name}
            {status && <span className={`td-pill is-${status.toLowerCase()}`}>{STATUS_LABEL[status]}</span>}
          </h3>
        </div>
        <button type="button" className="td-close" onClick={() => close(index)}>
          접기
        </button>
      </div>
      <nav className="td-trail" aria-label={`${c.name} 개념 경로`}>
        <ol>
          <li><button type="button" onClick={() => navigate(-1)}>전체 개념</button></li>
          {path.slice(0, index + 1).map((item, i) => (
            <li key={`${i}:${item.id}`}>
              {i === index ? <span aria-current="location">{drill.concepts[item.id].name}</span> : (
                <button type="button" onClick={() => navigate(i)}>{drill.concepts[item.id].name}</button>
              )}
            </li>
          ))}
        </ol>
      </nav>
      {siblings.length > 0 && (
        <details className="td-related td-siblings">
          <summary>같은 분류의 개념 ({siblings.length})</summary>
          <ul>{siblings.map((id) => (
            <li key={id}><button type="button" className="td-chip" onClick={() => { pick(index, step.owner)(id); focusSibling(); }}>{drill.concepts[id].name}</button></li>
          ))}</ul>
        </details>
      )}
      {sub && sub.nodes.length > 0 ? (
        <div className="td-sub">
          <p className="td-sub-title">
            <b>{c.name}</b> <span>상세 다이어그램</span>
          </p>
          <Diagram owner={step.id} picked={path[index + 1]?.id} onPick={onPick} />
          <Related owner={step.id} picked={path[index + 1]?.id} onPick={onPick} />
        </div>
      ) : sub ? (
        <div className="td-sub">
          <p className="td-leaf">하위 개념 사이에 흐름이 없어 그림 대신 목록으로 보여 드립니다. 누르면 한 단계 더 열립니다.</p>
          <Related owner={step.id} picked={path[index + 1]?.id} onPick={onPick} title="하위 개념" />
        </div>
      ) : (
        <p className="td-leaf">이 개념이 마지막 단계입니다.</p>
      )}
      <div className="td-tabs" role="tablist" aria-label={`${c.name} 상세 탭`} ref={tabsRef}>
        {TABS.map(([k, label], i) => (
          <button
            key={k}
            type="button"
            role="tab"
            id={`td-tab-${index}-${k}`}
            data-tab={k}
            aria-selected={tab === k}
            aria-controls={`td-panel-${index}`}
            tabIndex={tab === k ? 0 : -1}
            onClick={() => setTab(k)}
            onKeyDown={(e) => move(e, i)}
          >
            {label}
          </button>
        ))}
      </div>
      <div className="td-panel" role="tabpanel" id={`td-panel-${index}`} aria-labelledby={`td-tab-${index}-${tab}`}>
        <TabBody c={c} tab={tab} />
      </div>
    </section>
  );
}

/**
 * `/tech/<domain>` — 분야의 일반 파이프라인 위에 이 서비스의 구현을 얹은 드릴다운.
 * 노드 · 간선 · 상태 · 코드는 전부 온톨로지에서 내보낸 데이터다(ADR-0108). 이 파일은 배치하고 그린다.
 */
export default function TechDrillPage({ page, data }: { page: DrillPage; data: DrillData }) {
  useHeritageSurface();
  useSeo({
    ...PORTAL_PAGES[page.path as keyof typeof PORTAL_PAGES],
    canonical: portalUrl(page.path),
    // 프리렌더와 같은 구성이어야 한다 — 하이드레이션이 정적 HTML 의 것을 갈아끼운다
    jsonLd: [
      techArticleJsonLd(page.path, page.title, data.updated),
      breadcrumbJsonLd('ko', [
        { name: '홈', url: portalUrl('/') },
        { name: 'IT 개념 사전', url: portalUrl('/tech') },
        { name: page.title, url: portalUrl(page.path) },
      ]),
    ],
  });
  const paths = useMemo(() => openPaths(data), [data]);
  const root = data.concepts[data.root];
  const [path, setPath] = useState<Step[]>(() => readHash(paths));
  const scrollTo = useRef<number | null>(null);
  const focusTarget = useRef(false);

  useEffect(() => {
    const last = path.at(-1);
    try {
      window.history.replaceState(null, '', last ? `#${last.id}` : window.location.pathname + window.location.search);
    } catch {
      // 기록을 못 바꿔도 화면은 그대로 쓴다
    }
    if (scrollTo.current == null) return;
    const el = document.getElementById(scrollTo.current < 0 ? 'td-board-title' : `td-level-${scrollTo.current}`);
    if (focusTarget.current) el?.focus({ preventScroll: true });
    focusTarget.current = false;
    scrollTo.current = null;
    const reduce = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    el?.scrollIntoView?.({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
  }, [path]);

  /** 그림 주인(owner)의 그림에서 id 를 골랐다 — 그 단계부터 다시 펼친다. 같은 것을 다시 누르면 접는다 */
  const pick = (level: number, owner: string) => (id: string) => {
    setPath((prev) => {
      const same = prev[level]?.owner === owner && prev[level]?.id === id;
      const next = prev.slice(0, level);
      if (same) return next;
      scrollTo.current = level;
      return [...next, { owner, id }];
    });
  };
  const navigate = (level: number) => {
    scrollTo.current = level;
    focusTarget.current = true;
    setPath((prev) => prev.slice(0, level + 1));
  };
  const selectConcept = (id: string) => {
    const next = paths.get(id);
    if (!next) return;
    scrollTo.current = next.length - 1;
    focusTarget.current = true;
    setPath([...next]);
  };
  const close = (level: number) => setPath((prev) => prev.slice(0, level));

  return (
    <DrillContext.Provider value={data}>
      <div className="td-page" data-source-hash={data.sourceHash}>
        <GNB pageLabel="IT 개념 사전" items={DRILL_NAV} />
        <main className="td-main">
          <p className="td-build">
            빌드 커밋 {buildCommit()} · 갱신 {data.updated}
          </p>
          <header className="td-head">
            <p className="td-eyebrow">IT · {page.area}</p>
            <h1>{page.title}</h1>
            <p className="td-lede">{root.description}</p>
          </header>

          <ConceptFinder data={data} paths={paths} onSelect={selectConcept} />

          <section className="td-board" aria-labelledby="td-board-title">
            <div className="td-board-head">
              <h2 id="td-board-title" tabIndex={-1}>{root.name}</h2>
              <ul className="td-legend" aria-label="상태 범례">
                {(Object.keys(STATUS_LABEL) as AppliedStatus[]).map((s) => (
                  <li key={s}>
                    <span className={`td-chip-dot is-${s.toLowerCase()}`} aria-hidden="true" />
                    {STATUS_LABEL[s]}
                  </li>
                ))}
              </ul>
            </div>
            <Diagram owner={data.root} picked={path[0]?.id} onPick={pick(0, data.root)} />
            <Related owner={data.root} picked={path[0]?.id} onPick={pick(0, data.root)} />
            <p className="td-hint">
              단계를 누르면 아래에 [개념] [현재 적용 상태] [코드] 탭이 열립니다.
              겹친 상자([상세보기])를 누르면 하위 개념을 그림이나 목록으로 볼 수 있습니다.
            </p>
          </section>

          {path.length > 0 && (
            <div className="td-levels">
              {path.map((s, i) => (
                <Level key={`${i}:${s.id}`} index={i} path={path} pick={pick} close={close} navigate={navigate} focusSibling={() => { focusTarget.current = true; }} />
              ))}
            </div>
          )}
        </main>
      </div>
    </DrillContext.Provider>
  );
}
