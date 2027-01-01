import { useEffect, useId, useRef, useState } from 'react';
import { Maximize2, Minimize2, Minus, Plus, X } from 'lucide-react';
import * as THREE from 'three';
import { Stage } from './diorama/stage';
import { dioramaUrls } from './diorama/urls';
import terms from './diorama/parts.json';
import { pointTitle } from './heading';
import { insideMap, localMeters, type LocationFix } from './location';
import type { Site } from './types';

type Term = [name: string, hanja: string, nameEn: string, text: string, textEn: string];
const TERMS = terms as unknown as Record<string, Term>;
/** Two part markers closer than a fingertip would be hard to tell apart; the earlier one stays. */
const PART_GAP = 40;

export default function DioramaCanvas({ site, selected, recommended, onSelect, fix, reset, season, hour, english, onBuildingGuides }: {
  site: Site;
  selected: string;
  recommended?: string;
  onSelect: (id: string) => void;
  fix: LocationFix | null;
  reset: number;
  season: number;
  hour: number;
  english: boolean;
  onBuildingGuides?: (available: boolean) => void;
}) {
  const host = useRef<HTMLDivElement>(null), stage = useRef<Stage | null>(null), card = useRef<HTMLDivElement>(null), cardId = useId();
  const labels = useRef(new Map<string, HTMLButtonElement>()), dots = useRef(new Map<number, HTMLButtonElement>()), mine = useRef<HTMLDivElement>(null), tools = useRef<HTMLDivElement>(null), sizing = useRef<HTMLDivElement>(null);
  const [state, setState] = useState<'loading' | 'ready' | 'failed'>('loading');
  const [attempt, setAttempt] = useState(0);
  const [naming, setNaming] = useState(true);
  const [nameable, setNameable] = useState(false);
  const [subject, setSubject] = useState(-1);
  const [open, setOpen] = useState(-1);
  const [wide, setWide] = useState(false);
  const live = useRef({ selected, recommended, fix, season, hour, naming, subject, open, english });
  const close = useRef(() => setOpen(-1));

  useEffect(() => {
    live.current = { selected, recommended, fix, season, hour, naming, subject, open, english };
    stage.current?.changed();
  });

  useEffect(() => {
    const element = host.current!, abort = new AbortController();
    let anchors: { id: string; at: THREE.Vector3; node: number }[] = [];
    const show = (node: HTMLElement, visible: boolean, x = 0, y = 0) => {
      node.style.visibility = visible ? 'visible' : 'hidden';
      node.style.pointerEvents = visible ? 'auto' : 'none';
      if (visible) node.style.transform = `translate(${Math.round(x)}px, ${Math.round(y)}px)`;
      if (node instanceof HTMLButtonElement) { node.tabIndex = visible ? 0 : -1; node.setAttribute('aria-hidden', String(!visible)); }
    };
    const onFrame = (view: Stage) => {
      const now = live.current, close = view.subject();
      if (close !== now.subject) { setSubject(close); setOpen(-1); }
      const taken: { x: number; y: number; w: number; h: number }[] = [];
      const free = (x: number, y: number, w: number, h: number) => !taken.some((box) => x < box.x + box.w + 4 && x + w + 4 > box.x && y < box.y + box.h + 4 && y + h + 4 > box.y);
      const parts = now.naming && close >= 0 && close === now.subject ? view.diorama.parts[close] : [];
      const placed: { x: number; y: number }[] = [];
      dots.current.forEach((dot, i) => {
        const part = parts[i];
        if (!part) { show(dot, false); return; }
        const facing = part.out.dot(view.camera.position.clone().sub(part.at).normalize()) > 0.12, p = view.project(part.at.clone().addScaledVector(part.out, 0.12), 0.35);
        const clear = i === now.open || !placed.some((q) => Math.hypot(q.x - p.x, q.y - p.y) < PART_GAP);
        const visible = facing && p.shown && clear && p.x > 14 && p.y > 14 && p.x < view.width - 14 && p.y < view.height - 14;
        if (visible) placed.push(p);
        show(dot, visible, p.x - 22, p.y - 22);
        if (i === now.open && card.current) {
          const w = card.current.offsetWidth, h = card.current.offsetHeight, left = Math.max(8, Math.min(view.width - w - 8, p.x - w / 2));
          const box = tools.current, floor = box && left < box.offsetLeft + box.offsetWidth + 8 ? box.offsetTop - 8 : view.height - 8;
          show(card.current, p.shown, left, Math.min(floor - h, p.y - h - 18 > 6 ? p.y - h - 18 : p.y + 18));
        }
      });
      // Labels give way to the part markers and to the button in the corner.
      placed.forEach((p) => taken.push({ x: p.x - 14, y: p.y - 14, w: 28, h: 28 }));
      for (const box of [tools.current, sizing.current]) if (box) taken.push({ x: box.offsetLeft, y: box.offsetTop, w: box.offsetWidth, h: box.offsetHeight });
      const rank = (id: string) => (id === now.selected ? 2 : id === now.recommended ? 1 : 0);
      for (const { id, at, node } of [...anchors].sort((a, b) => rank(b.id) - rank(a.id))) {
        const label = labels.current.get(id);
        if (!label) continue;
        const p = view.project(at, 3), w = label.offsetWidth, h = label.offsetHeight, x = p.x - w / 2, y = p.y - h - 6;
        const visible = p.shown && !(close >= 0 && (node === close || (parts.length > 0 && !rank(id)))) && x >= 4 && y >= 4 && x + w <= view.width - 4 && y + h <= view.height - 4 && free(x, y, w, h);
        show(label, visible, x, y);
        if (visible) taken.push({ x, y, w, h });
      }
      if (mine.current) {
        const local = now.fix && insideMap(now.fix, site) ? localMeters(now.fix, site) : null;
        const p = local && view.project(new THREE.Vector3(local.x, view.diorama.heightAt(local.x, local.z) + 1.5, local.z), 1e6);
        show(mine.current, Boolean(p?.shown), p ? p.x - 9 : 0, p ? p.y - 9 : 0);
      }
    };
    const onTap = (view: Stage, x: number, y: number) => {
      if (live.current.open >= 0) { setOpen(-1); return; }
      // A guide point under the finger wins; otherwise the guide of the building that was tapped.
      const near = anchors.map((anchor) => ({ anchor, p: view.project(anchor.at, 6) })).filter(({ p }) => p.shown).map(({ anchor, p }) => ({ id: anchor.id, far: Math.hypot(p.x - x, p.y - y) })).sort((a, b) => a.far - b.far)[0];
      const tapped = near && near.far < 36 ? near.id : anchors.find((anchor) => anchor.node >= 0 && anchor.node === view.at(x, y))?.id;
      if (tapped) onSelect(tapped);
    };
    const small = window.matchMedia?.('(max-width: 640px), (pointer: coarse)').matches ?? false;
    Stage.open(element, { urls: dioramaUrls(site.id), small, signal: abort.signal, onFrame, onTap, onLost: () => setState('failed') }).then((view) => {
      if (abort.signal.aborted) { view.dispose(); return; }
      stage.current = view;
      const { nodes, heightAt } = view.diorama;
      anchors = site.points.map((point) => {
        const p = localMeters(point, site), node = nodeOf(view, point.id, p.x, p.z);
        return { id: point.id, node, at: node < 0 ? new THREE.Vector3(p.x, heightAt(p.x, p.z) + 5, p.z) : new THREE.Vector3(nodes[node].c[0], nodes[node].c[2] + nodes[node].h + 1, -nodes[node].c[1]) };
      });
      view.setTime(live.current.season, live.current.hour);
      onBuildingGuides?.(anchors.some((anchor) => anchor.node >= 0));
      setNameable(nodes.some((node) => node.parts.length > 0));
      setState('ready');
      if (live.current.selected) go(view, site, live.current.selected);
    }).catch((error: unknown) => {
      if (error instanceof DOMException && error.name === 'AbortError') return;
      // A page opened before a release names model files that are gone. It reloads once, as for a missing script (staleChunkReload.ts).
      const gone = error instanceof Error && error.cause === 404;
      if (gone && !window.dispatchEvent(new Event('vite:preloadError', { cancelable: true }))) return;
      setState('failed');
    });
    return () => { abort.abort(); stage.current?.dispose(); stage.current = null; };
    // Later values reach the stage through `live` and the effects below.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [site, onSelect, attempt]);

  useEffect(() => { if (stage.current) go(stage.current, site, selected); }, [site, selected]);
  useEffect(() => { if (reset) stage.current?.home(); }, [reset]);
  useEffect(() => stage.current?.setTime(season, hour), [season, hour]);
  useEffect(() => { host.current?.querySelector('canvas')?.setAttribute('aria-label', english ? '3D map: arrow keys rotate, plus and minus zoom' : '3D 지도: 방향키로 회전, 더하기와 빼기로 확대 축소'); }, [english, state]);
  useEffect(() => {
    if (open < 0) return;
    const key = (event: KeyboardEvent) => { if (event.key === 'Escape') { event.stopPropagation(); close.current(); dots.current.get(open)?.focus(); } };
    window.addEventListener('keydown', key, true);
    return () => window.removeEventListener('keydown', key, true);
  }, [open]);

  // The large view is a popover: it leaves the scrolling sheet and covers the screen, on phones without a full-screen mode too.
  useEffect(() => {
    if (!wide) return;
    const element = host.current!;
    element.popover = 'manual';
    element.showPopover?.();
    const key = (event: KeyboardEvent) => { if (event.key === 'Escape') { event.stopPropagation(); setWide(false); } };
    window.addEventListener('keydown', key, true);
    return () => { window.removeEventListener('keydown', key, true); element.removeAttribute('popover'); };
  }, [wide]);

  const parts = state === 'ready' && subject >= 0 ? stage.current?.diorama.parts[subject] ?? [] : [];
  const term = open >= 0 && parts[open] ? TERMS[parts[open].term] : undefined;
  const name = (value: Term) => (english ? value[2] : value[0]);
  return (
    <div className="tour3d-canvas" data-wide={wide || undefined} ref={host}>
      <div className="tour3d-labels" aria-label={english ? 'Places on the map' : '지도 위 장소'}>
        {state === 'ready' && site.points.map((point) => <button
          key={point.id}
          type="button"
          className="tour3d-label"
          style={{ visibility: 'hidden' }}
          tabIndex={-1}
          ref={(node) => { if (node) labels.current.set(point.id, node); else labels.current.delete(point.id); }}
          aria-pressed={selected === point.id}
          data-recommended={recommended === point.id || undefined}
          onClick={() => onSelect(point.id)}
        >{pointTitle(point, english)}</button>)}
      </div>
      {parts.length > 0 && <div className="tour3d-parts" role="group" aria-label={english ? 'Names of building parts' : '건물 부분 이름'}>
        {parts.map((part, i) => TERMS[part.term] && <button
          key={`${subject}-${i}`}
          type="button"
          className="tour3d-part"
          style={{ visibility: 'hidden' }}
          tabIndex={-1}
          ref={(node) => { if (node) dots.current.set(i, node); else dots.current.delete(i); }}
          aria-label={name(TERMS[part.term])}
          aria-expanded={open === i}
          aria-controls={open === i ? cardId : undefined}
          onClick={() => setOpen(open === i ? -1 : i)}
        ><span aria-hidden="true" /></button>)}
        {term && <div className="tour3d-part-card" id={cardId} ref={card} role="status" style={{ visibility: 'hidden' }}>
          <p className="tour3d-part-name"><strong>{name(term)}</strong>{term[1] && <span lang="zh-Hant">{term[1]}</span>}</p>
          <p>{english ? term[4] : term[3]}</p>
          <button type="button" aria-label={english ? 'Close' : '닫기'} onClick={() => setOpen(-1)}><X size={16} aria-hidden="true" /></button>
        </div>}
      </div>}
      <div className="tour3d-mine" ref={mine} style={{ visibility: 'hidden' }} role="img" aria-label={english ? 'My location' : '내 위치'} />
      {nameable && state === 'ready' && <div className="tour3d-part-tools" ref={tools}>
        <button type="button" aria-pressed={naming} onClick={() => { setNaming(!naming); setOpen(-1); }}>{english ? 'Part names' : '부분 이름'}</button>
        {naming && subject < 0 && <span>{english ? 'Zoom in on a building to see the names of its parts.' : '건물을 확대하면 부분 이름을 볼 수 있습니다.'}</span>}
      </div>}
      {state === 'ready' && <div className="tour3d-sizing" ref={sizing} role="group" aria-label={english ? 'Map size' : '지도 크기 조절'}>
        <button type="button" onClick={() => setWide(!wide)}>{wide ? <Minimize2 size={16} aria-hidden="true" /> : <Maximize2 size={16} aria-hidden="true" />}{wide ? (english ? 'Small view' : '작게 보기') : (english ? 'Large view' : '크게 보기')}</button>
        <button type="button" aria-label={english ? 'Zoom in' : '확대'} onClick={() => stage.current?.zoom(0.6)}><Plus size={18} aria-hidden="true" /></button>
        <button type="button" aria-label={english ? 'Zoom out' : '축소'} onClick={() => stage.current?.zoom(1 / 0.6)}><Minus size={18} aria-hidden="true" /></button>
      </div>}
      {state === 'loading' && <p className="tour3d-state" role="status">{english ? 'Loading the 3D model…' : '3D 모형을 불러오는 중입니다.'}</p>}
      {state === 'failed' && <div className="tour3d-state" role="status">
        <p>{english ? 'The 3D model could not be loaded.' : '3D 모형을 불러오지 못했습니다.'}</p>
        <button type="button" onClick={() => { setState('loading'); setAttempt(attempt + 1); }}>{english ? 'Load again' : '다시 불러오기'}</button>
      </div>}
    </div>
  );
}
/** The modelled building a guide point belongs to: same map id, otherwise the one it stands in. */
function nodeOf(view: Stage, id: string, x: number, z: number): number {
  const { nodes } = view.diorama, same = nodes.findIndex((node) => node.id === id);
  if (same >= 0) return same;
  let best = -1, range = Infinity;
  nodes.forEach((node, i) => { const far = Math.hypot(node.c[0] - x, -node.c[1] - z); if (far < Math.min(range, node.r * 0.6)) { best = i; range = far; } });
  return best;
}
function go(view: Stage, site: Site, id: string) {
  const point = site.points.find((item) => item.id === id);
  if (!point) { view.home(); return; }
  const p = localMeters(point, site), node = nodeOf(view, id, p.x, p.z);
  if (node >= 0) view.visit(node); else view.approach(p.x, p.z);
}
