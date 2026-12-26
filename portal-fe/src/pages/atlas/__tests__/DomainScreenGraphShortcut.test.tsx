import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import DomainScreen from '../DomainScreen';
import { indexGraph } from '../atlasGraph';

const graph = indexGraph({
  revision: 1, source: 'test', kinds: ['DOMAIN', 'TERM'], edgeKinds: ['CONTAINS'],
  domains: [['one', '분야', '', 'root', 0]],
  concepts: [['root', '분야', 0, 0], ['child', '개념', 1, 0]], edges: [[0, 1, 0]],
});

beforeEach(() => {
  vi.stubGlobal('IntersectionObserver', class { observe() {} disconnect() {} });
  vi.stubGlobal('matchMedia', () => ({ matches: true }));
});
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

it('keeps slash focus inside the expanded graph and restores search after Escape on repeated opens', () => {
  render(<MemoryRouter><DomainScreen graph={graph} domain={graph.domains[0]} descriptions={{}} onSelect={vi.fn()} /></MemoryRouter>);
  const input = screen.getByRole('combobox');
  const opener = screen.getByRole('button', { name: '크게 보기' });

  for (let cycle = 0; cycle < 2; cycle += 1) {
    act(() => opener.focus());
    fireEvent.keyDown(opener, { key: '/' });
    expect(input).toHaveFocus();
    act(() => opener.focus());
    fireEvent.click(opener);
    const dialog = screen.getByRole('dialog', { name: '크게 보는 개념 그래프' });
    const zoom = within(dialog).getByRole('button', { name: '그래프 확대' });
    act(() => zoom.focus());
    fireEvent.keyDown(zoom, { key: '/' });
    expect(zoom).toHaveFocus();
    expect(input).not.toHaveAttribute('aria-keyshortcuts');
    fireEvent.keyDown(document.activeElement!, { key: 'Escape' });
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    expect(opener).toHaveFocus();
    expect(input).toHaveAttribute('aria-keyshortcuts', '/');
    fireEvent.keyDown(opener, { key: '/' });
    expect(input).toHaveFocus();
  }
});
