import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { indexGraph } from '../atlasGraph';
import GraphBoard from '../GraphBoard';
import { useState } from 'react';
const graph = indexGraph({
  revision: 1, source: 'test', kinds: ['DOMAIN', 'TERM'], edgeKinds: ['CONTAINS'],
  domains: [['one', '분야', '', 'root', 0]],
  concepts: [['root', '분야', 0, 0], ['child', '개념', 1, 0]], edges: [[0, 1, 0]],
});
const props = { graph, sel: 'root', depth: 1 as const, hidden: new Set<string>(), full: false, onToggleFull: vi.fn(), onSelect: vi.fn() };
beforeEach(() => {
  props.onSelect.mockClear();
  props.onToggleFull.mockClear();
  vi.stubGlobal('PointerEvent', class extends MouseEvent {
    pointerId: number;
    isPrimary: boolean;
    constructor(type: string, init: PointerEventInit = {}) {
      super(type, init);
      this.pointerId = init.pointerId ?? 1;
      this.isPrimary = init.isPrimary ?? true;
    }
  });
  vi.stubGlobal('matchMedia', () => ({ matches: true }));
});
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
describe('GraphBoard accessible navigation', () => {
  it('zooms and resets through controls without wheel input', () => {
    const { container } = render(<GraphBoard {...props} />);
    const transform = () => container.querySelector('svg > g')?.getAttribute('transform');
    const initial = transform();
    fireEvent.click(screen.getByRole('button', { name: '그래프 확대' }));
    expect(transform()).not.toBe(initial);
    fireEvent.click(screen.getByRole('button', { name: '그래프 위치 초기화' }));
    expect(transform()).toBe(initial);
    fireEvent.click(screen.getByRole('button', { name: '그래프 축소' }));
    expect(transform()).not.toBe(initial);
  });

  it('selects a graph node with the keyboard', () => {
    render(<GraphBoard {...props} />);
    const node = screen.getByRole('button', { name: '개념' });
    expect(node).toHaveAttribute('tabindex', '0');
    fireEvent.keyDown(node, { key: 'Enter' });
    expect(props.onSelect).toHaveBeenCalledWith('child');
  });

  it('does not select a node when the pointer gesture is cancelled', () => {
    render(<GraphBoard {...props} />);
    const node = screen.getByRole('button', { name: '개념' });
    fireEvent.pointerDown(node, { clientX: 10, clientY: 10, pointerId: 1 });
    fireEvent.pointerCancel(node, { pointerId: 1 });
    fireEvent.pointerUp(node, { clientX: 10, clientY: 10, pointerId: 1 });
    expect(props.onSelect).not.toHaveBeenCalled();
  });
});

describe('GraphBoard pointer and expanded view lifecycle', () => {
  it('selects a node on a completed primary pointer tap', () => {
    render(<GraphBoard {...props} />);
    const node = screen.getByRole('button', { name: '개념' });
    fireEvent.pointerDown(node, { button: 0, clientX: 10, clientY: 10, pointerId: 4 });
    fireEvent.pointerUp(node, { button: 0, clientX: 10, clientY: 10, pointerId: 4 });
    expect(props.onSelect).toHaveBeenCalledTimes(1);
    expect(props.onSelect).toHaveBeenCalledWith('child');
  });

  it('ignores release from another pointer while preserving the original gesture', () => {
    render(<GraphBoard {...props} />);
    const node = screen.getByRole('button', { name: '개념' });
    fireEvent.pointerDown(node, { button: 0, clientX: 10, clientY: 10, pointerId: 4 });
    fireEvent.pointerUp(node, { button: 0, clientX: 10, clientY: 10, pointerId: 5 });
    expect(props.onSelect).not.toHaveBeenCalled();
    fireEvent.pointerUp(node, { button: 0, clientX: 10, clientY: 10, pointerId: 4 });
    expect(props.onSelect).toHaveBeenCalledTimes(1);
    expect(props.onSelect).toHaveBeenCalledWith('child');
  });

  function ExpandedGraph() {
    const [full, setFull] = useState(false);
    return <GraphBoard {...props} full={full} onToggleFull={() => setFull((value) => !value)} />;
  }

  it('closes an expanded graph on Escape and restores the opening control focus', () => {
    render(<ExpandedGraph />);
    const opener = screen.getByRole('button', { name: '크게 보기' });
    opener.focus();
    fireEvent.click(opener);
    const dialog = screen.getByRole('dialog');
    expect(dialog).toContainElement(document.activeElement as HTMLElement);
    fireEvent.keyDown(dialog, { key: 'Escape' });
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    expect(opener).toHaveFocus();
  });

  it('closes an expanded graph before keyboard selection opens the next concept', () => {
    render(<ExpandedGraph />);
    fireEvent.click(screen.getByRole('button', { name: '크게 보기' }));
    fireEvent.keyDown(screen.getByRole('button', { name: '개념' }), { key: 'Enter' });
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    expect(props.onSelect).toHaveBeenCalledWith('child');
  });
});
