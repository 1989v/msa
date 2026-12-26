import {
  forceCollide, forceLink, forceManyBody, forceSimulation, forceX, forceY, type SimNode, type Simulation,
} from 'd3-force-3d';
import { useEffect, useMemo, useRef, useState, type PointerEvent as ReactPointerEvent, type WheelEvent as ReactWheelEvent } from 'react';
import type { ConceptKind } from '../../types/graph';
import { localGraph, type Graph, type RelationGroup } from './atlasGraph';

interface Props {
  graph: Graph;
  sel: string;
  depth: 1 | 2;
  hidden: Set<string>;
  full: boolean;
  onToggleFull: () => void;
  onSelect: (id: string) => void;
  /** 중심 말고 따로 표시할 노드 — 도메인 그래프에서 아래에 펼친 묶음 */
  picked?: string;
  hint?: string;
}

interface Node extends SimNode {
  name: string;
  kind: ConceptKind;
  depth: number;
}
interface Link {
  source: string | Node;
  target: string | Node;
  group: RelationGroup;
}

const W = 420;
const H = 440;
const radius = (n: Node) => (n.depth === 0 ? 9 : n.depth === 1 ? 6 : 4);
const endId = (e: string | Node) => (typeof e === 'string' ? e : e.id);
const MAX_LABEL = 22;
const labelOf = (name: string) => (name.length > MAX_LABEL ? `${name.slice(0, MAX_LABEL - 1)}…` : name);

/** 이름표 폭 어림 — 한글은 글자 크기만큼, 라틴 · 숫자는 그 절반 남짓 */
function labelWidth(text: string, size: number): number {
  let w = 0;
  for (const ch of text) w += /[\u1100-\u11ff\u3130-\u318f\uac00-\ud7af]/.test(ch) ? size : size * 0.58;
  return w;
}

/**
 * 겹치는 이름표를 숨긴다 — 중심 → 깊이 1(연결이 많은 순) → 깊이 2 순으로 놓고, 이미 놓인 것과 겹치면 뺀다.
 * 숨긴 이름표는 노드에 마우스를 올리면 보인다. 줌은 글자와 좌표를 같이 키우므로 겹침은 줌과 무관하다.
 */
function hiddenLabels(nodes: Node[], degree: Map<string, number>): Set<string> {
  const order = [...nodes].sort((a, b) => a.depth - b.depth || (degree.get(b.id) ?? 0) - (degree.get(a.id) ?? 0));
  const placed: { l: number; r: number; t: number; b: number }[] = [];
  const hidden = new Set<string>();
  for (const n of order) {
    if (n.x == null || n.y == null) continue;
    const size = n.depth === 0 ? 12.5 : n.depth === 2 ? 10 : 11;
    const l = n.x + radius(n) + 5;
    const box = { l, r: l + labelWidth(labelOf(n.name), size), t: n.y - size * 0.8, b: n.y + size * 0.35 };
    const hit = placed.some((p) => box.l < p.r && p.l < box.r && box.t < p.b && p.t < box.b);
    if (hit && n.depth > 0) hidden.add(n.id);
    else placed.push(box);
  }
  return hidden;
}

/**
 * 그래프 판 — 옵시디언 로컬 그래프처럼 고른 개념을 가운데 두고 깊이 1~2 의 이웃을 힘으로 배치한다.
 * 색은 먹빛 하나에 황토(흐름 · 중심 · 강조)만 쓰고, 유형은 모양으로 가른다. 노드를 누르면 중심이 옮겨 간다.
 */
export default function GraphBoard({ graph, sel, depth, hidden, full, onToggleFull, onSelect, picked, hint = '끌어서 이동 · 휠로 확대 · 누르면 가운데로' }: Props) {
  const lg = useMemo(() => localGraph(graph, sel, depth, hidden), [graph, sel, depth, hidden]);
  // 시뮬레이션은 ref 의 노드를 움직이고, 그리기는 틱마다 찍은 스냅숏(state)에서 한다
  const [snap, setSnap] = useState<{ nodes: Node[]; links: { a: string; b: string; group: RelationGroup }[] }>({ nodes: [], links: [] });
  const [focus, setFocus] = useState<string | null>(null);
  const [view, setView] = useState({ k: 1, x: 0, y: 0, of: sel });
  if (view.of !== sel) setView({ k: 1, x: 0, y: 0, of: sel });
  const nodesRef = useRef<Node[]>([]);
  const simRef = useRef<Simulation<Node> | null>(null);
  const svgRef = useRef<SVGSVGElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!full) return;
    const previous = document.activeElement as HTMLElement | null;
    containerRef.current?.querySelector<HTMLButtonElement>('button')?.focus();
    return () => { if (previous?.isConnected) previous.focus(); };
  }, [full]);
  const selectNode = (id: string) => {
    if (full) onToggleFull();
    onSelect(id);
  };
  const zoom = (factor: number) => setView((previous) => ({ ...previous, k: Math.min(3, Math.max(0.4, previous.k * factor)) }));

  useEffect(() => {
    const nodes: Node[] = lg.nodes.map((n) => ({ ...n, ...(n.depth === 0 ? { fx: 0, fy: 0 } : {}) }));
    const links: Link[] = lg.links.map((l) => ({ ...l }));
    nodesRef.current = nodes;
    const sim = forceSimulation(nodes, 2)
      .force('link', forceLink<Node, Link>(links).id((n) => n.id).distance((l) => (endId(l.source) === sel || endId(l.target) === sel ? 90 : 50)).strength(0.7))
      .force('charge', forceManyBody<Node>().strength((n) => (n.depth === 2 ? -60 : -220)))
      .force('collide', forceCollide<Node>().radius((n) => radius(n) + 10))
      .force('x', forceX(0).strength(0.04))
      .force('y', forceY(0).strength(0.05));
    simRef.current = sim;
    const shot = () => setSnap({
      nodes: nodes.map((n) => ({ ...n })),
      links: links.map((l) => ({ a: endId(l.source), b: endId(l.target), group: l.group })),
    });
    if (window.matchMedia?.('(prefers-reduced-motion: reduce)').matches) {
      sim.stop().tick(240);
      shot();
    } else {
      sim.on('tick', shot);
    }
    return () => {
      sim.stop();
    };
  }, [lg, sel]);

  const near = useMemo(() => {
    if (!focus) return null;
    const s = new Set([focus]);
    for (const l of lg.links) {
      if (l.source === focus) s.add(l.target);
      if (l.target === focus) s.add(l.source);
    }
    return s;
  }, [focus, lg]);

  // 끌기 — 빈 곳은 판을 옮기고, 노드는 그 노드를 옮긴다. 거의 안 움직였으면 누른 것으로 친다
  const drag = useRef<{ pointerId: number; kind: 'pan' | 'node'; node?: Node; sx: number; sy: number; ox: number; oy: number; moved: boolean } | null>(null);
  const toGraph = (e: { clientX: number; clientY: number }) => {
    const r = svgRef.current?.getBoundingClientRect();
    if (!r) return { x: 0, y: 0 };
    const sx = ((e.clientX - r.left) / r.width) * W - W / 2;
    const sy = ((e.clientY - r.top) / r.height) * H - H / 2;
    return { x: (sx - view.x) / view.k, y: (sy - view.y) / view.k };
  };
  const onDown = (e: ReactPointerEvent, id?: string) => {
    if (e.button !== 0 || e.isPrimary === false || drag.current) return;
    e.stopPropagation();
    // 끌다가 판 밖으로 나가도 이어서 받는다 — 포인터가 이미 풀렸으면 잡지 않는다
    try {
      (e.currentTarget as Element).setPointerCapture?.(e.pointerId);
    } catch {
      /* 활성 포인터가 없다 */
    }
    const node = id ? nodesRef.current.find((n) => n.id === id) : undefined;
    drag.current = { pointerId: e.pointerId, kind: node ? 'node' : 'pan', node, sx: e.clientX, sy: e.clientY, ox: view.x, oy: view.y, moved: false };
  };
  const onMove = (e: ReactPointerEvent) => {
    const d = drag.current;
    if (!d || d.pointerId !== e.pointerId) return;
    if (Math.abs(e.clientX - d.sx) + Math.abs(e.clientY - d.sy) > 4) d.moved = true;
    if (!d.moved) return;
    if (d.kind === 'pan') {
      const r = svgRef.current?.getBoundingClientRect();
      const scale = r ? W / r.width : 1;
      setView((v) => ({ ...v, x: d.ox + (e.clientX - d.sx) * scale, y: d.oy + (e.clientY - d.sy) * scale }));
    } else if (d.node) {
      const p = toGraph(e);
      d.node.fx = p.x;
      d.node.fy = p.y;
      simRef.current?.alphaTarget(0.2).restart();
    }
  };
  const onUp = (event: ReactPointerEvent) => {
    const d = drag.current;
    if (!d || d.pointerId !== event.pointerId) return;
    drag.current = null;
    if (d.kind === 'node' && d.node) {
      if (!d.moved && d.node.id !== sel) selectNode(d.node.id);
      if (d.node.depth > 0) {
        d.node.fx = null;
        d.node.fy = null;
      }
      simRef.current?.alphaTarget(0);
    }
  };
  const cancelDrag = (event: ReactPointerEvent) => {
    if (drag.current?.pointerId !== event.pointerId) return;
    const node = drag.current?.node;
    drag.current = null;
    if (node && node.depth > 0) {
      node.fx = null;
      node.fy = null;
    }
    simRef.current?.alphaTarget(0);
  };
  const onWheel = (e: ReactWheelEvent) => {
    const k = Math.min(3, Math.max(0.4, view.k * (e.deltaY < 0 ? 1.1 : 1 / 1.1)));
    setView((v) => ({ ...v, k }));
  };

  const nodes = snap.nodes;
  const byId = new Map(nodes.map((n) => [n.id, n]));
  const degree = new Map<string, number>();
  for (const l of snap.links) {
    degree.set(l.a, (degree.get(l.a) ?? 0) + 1);
    degree.set(l.b, (degree.get(l.b) ?? 0) + 1);
  }
  const quiet = hiddenLabels(nodes, degree);

  return (
    <div
      ref={containerRef}
      className={`atlas-graph ${full ? 'is-full' : ''}`}
      role={full ? 'dialog' : undefined}
      aria-modal={full ? true : undefined}
      aria-label={full ? '크게 보는 개념 그래프' : undefined}
      onKeyDown={(event) => {
        if (!full) return;
        if (event.key === 'Escape') {
          event.preventDefault();
          event.stopPropagation();
          onToggleFull();
        } else if (event.key === 'Tab') {
          const targets = containerRef.current?.querySelectorAll<HTMLElement>('button:not([disabled]), [tabindex="0"]');
          if (!targets?.length) return;
          const first = targets[0];
          const last = targets[targets.length - 1];
          if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
          else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
        }
      }}
    >
      <svg
        ref={svgRef}
        viewBox={`${-W / 2} ${-H / 2} ${W} ${H}`}
        role="group"
        aria-label={`${graph.concepts.get(sel)?.name} 중심 그래프 — 개념 ${nodes.length}개`}
        onPointerDown={(e) => onDown(e)}
        onPointerMove={onMove}
        onPointerUp={onUp}
        onPointerCancel={cancelDrag}
        onLostPointerCapture={cancelDrag}
        onWheel={onWheel}
      >
        <defs>
          <marker id="atlas-arrow-cross" className="atlas-graph__marker" viewBox="0 -4 8 8" refX={15} markerWidth={5} markerHeight={5} orient="auto">
            <path d="M0,-3.5L8,0L0,3.5" />
          </marker>
          <marker id="atlas-arrow-flow" className="atlas-graph__marker is-flow" viewBox="0 -4 8 8" refX={15} markerWidth={5} markerHeight={5} orient="auto">
            <path d="M0,-3.5L8,0L0,3.5" />
          </marker>
        </defs>
        <g transform={`translate(${view.x} ${view.y}) scale(${view.k})`}>
          {snap.links.map((l) => {
            const a = byId.get(l.a);
            const b = byId.get(l.b);
            if (!a || !b || a.x == null || b.x == null) return null;
            const hot = focus && (a.id === focus || b.id === focus);
            const dim = near && !hot;
            return (
              <line
                key={`${a.id}>${b.id}`}
                x1={a.x} y1={a.y} x2={b.x} y2={b.y}
                className={`atlas-graph__edge is-${l.group} ${hot ? 'is-hot' : ''} ${dim ? 'is-dim' : ''}`}
                markerEnd={l.group === 'hier' ? undefined : `url(#atlas-arrow-${l.group === 'flow' ? 'flow' : 'cross'})`}
              />
            );
          })}
          {nodes.map((n) => {
            if (n.x == null || n.y == null) return null;
            const r = radius(n);
            const name = labelOf(n.name);
            return (
              <g
                key={n.id}
                transform={`translate(${n.x} ${n.y})`}
                className={`atlas-graph__node is-${n.kind.toLowerCase()} d${n.depth} ${near && !near.has(n.id) ? 'is-dim' : ''} ${quiet.has(n.id) ? 'is-quiet' : ''}`}
                role="button"
                tabIndex={0}
                aria-label={n.name}
                aria-current={n.id === sel ? 'true' : undefined}
                onKeyDown={(event) => {
                  if (event.key === 'Enter' || event.key === ' ') {
                    event.preventDefault();
                    if (n.id !== sel) selectNode(n.id);
                  }
                }}
                onFocus={() => setFocus(n.id)}
                onBlur={() => setFocus(null)}
                onPointerDown={(e) => onDown(e, n.id)}
                onPointerEnter={() => setFocus(n.id)}
                onPointerLeave={() => setFocus(null)}
              >
                <title>{n.name}</title>
                <circle className="atlas-graph__hit" r={22} />
                {n.depth === 0 && (
                  <>
                    <circle className="atlas-graph__halo" r={r + 12} />
                    <circle className="atlas-graph__ring" r={r + 5} />
                  </>
                )}
                {n.id === picked && <circle className="atlas-graph__ring" r={r + 5} />}
                <Shape kind={n.kind} r={r} />
                <text x={r + 5} y={4}>{name}</text>
              </g>
            );
          })}
        </g>
      </svg>
      <div className="atlas-graph__tools" role="group" aria-label="그래프 보기 조절">
        <button type="button" aria-label="그래프 확대" disabled={view.k >= 3} onClick={() => zoom(1.25)}>+</button>
        <button type="button" aria-label="그래프 축소" disabled={view.k <= 0.4} onClick={() => zoom(0.8)}>−</button>
        <button type="button" aria-label="그래프 위치 초기화" onClick={() => setView({ k: 1, x: 0, y: 0, of: sel })}>초기화</button>
        <output aria-label="그래프 배율">{Math.round(view.k * 100)}%</output>
      </div>
      <button type="button" className="kh-mono atlas-graph__full" aria-expanded={full} onClick={onToggleFull}>{full ? '그래프 줄이기' : '크게 보기'}</button>
      <div className="kh-mono atlas-graph__hint" aria-hidden="true">{hint}</div>
      <div className="kh-mono atlas-graph__key" aria-hidden="true">
        <span className="is-flow"><i />흐름</span>
        <span className="is-cross"><i />그 밖의 관계</span>
        <span className="is-hier"><i />포함</span>
      </div>
    </div>
  );
}

/** 모양이 유형이다 — 색만으로 가르지 않는다 */
function Shape({ kind, r }: { kind: ConceptKind; r: number }) {
  switch (kind) {
    case 'MECHANISM':
      return <rect className="atlas-graph__shape" x={-r} y={-r} width={r * 2} height={r * 2} />;
    case 'DOMAIN':
      return <rect className="atlas-graph__shape" x={-r} y={-r} width={r * 2} height={r * 2} transform="rotate(45)" />;
    case 'TECHNOLOGY':
      return <path className="atlas-graph__shape" d={`M0,${-r * 1.2}L${r * 1.1},${r * 0.8}L${-r * 1.1},${r * 0.8}Z`} />;
    case 'PROBLEM':
      return <path className="atlas-graph__shape" d={`M0,${r * 1.2}L${r * 1.1},${-r * 0.8}L${-r * 1.1},${-r * 0.8}Z`} />;
    case 'METRIC':
      return (
        <>
          <circle className="atlas-graph__shape" r={r} />
          <circle className="atlas-graph__dot" r={Math.max(1.5, r * 0.35)} />
        </>
      );
    default:
      return <circle className="atlas-graph__shape" r={r} />;
  }
}
