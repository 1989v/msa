import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { indexGraph } from '../atlasGraph';
import DomainScreen from '../DomainScreen';
import { MemoryRouter } from 'react-router-dom';

vi.mock('../GraphBoard', () => ({ default: () => null }));
vi.mock('../ConceptBoard', () => ({ default: () => null }));
const graph = indexGraph({
  revision: 1, source: 'test', kinds: ['DOMAIN', 'TERM'], edgeKinds: ['CONTAINS'],
  domains: [['one', '분야', '', 'root', 0]],
  concepts: [['root', '분야', 0, 0], ['group', '묶음', 1, 0], ['branch', '검색 가지', 1, 0], ['leaf', '검색 개념', 1, 0]],
  edges: [[0, 1, 0], [1, 2, 0], [2, 3, 0]],
});
const props = { graph, domain: graph.domains[0], descriptions: {}, onSelect: vi.fn() };
beforeEach(() => {
  props.onSelect.mockClear();
  vi.stubGlobal('IntersectionObserver', class { observe() {} disconnect() {} });
  vi.stubGlobal('CSS', { escape: (value: string) => value });
  Element.prototype.scrollIntoView = vi.fn();
});
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

describe('DomainScreen search and restored selection', () => {
  it('selects a result through a click event used by keyboard and touch', () => {
    render(<MemoryRouter><DomainScreen {...props} /></MemoryRouter>);
    fireEvent.change(screen.getByRole('combobox'), { target: { value: '검색' } });
    fireEvent.click(screen.getByRole('option', { name: /검색 개념/ }));
    expect(props.onSelect).toHaveBeenCalledWith('leaf');
  });

  it('supports Home/End and keeps composition confirmation from selecting a result', () => {
    render(<MemoryRouter><DomainScreen {...props} /></MemoryRouter>);
    const input = screen.getByRole('combobox');
    fireEvent.change(input, { target: { value: '검색' } });
    fireEvent.keyDown(input, { key: 'End' });
    const options = screen.getAllByRole('option');
    expect(options.at(-1)).toHaveAttribute('aria-selected', 'true');
    expect(input).toHaveAttribute('aria-activedescendant', options.at(-1)?.id);
    fireEvent.compositionStart(input);
    fireEvent.keyDown(input, { key: 'Enter', isComposing: true, keyCode: 229 });
    expect(props.onSelect).not.toHaveBeenCalled();
    fireEvent.compositionEnd(input);
    fireEvent.keyDown(input, { key: 'Home' });
    expect(options[0]).toHaveAttribute('aria-selected', 'true');
    fireEvent.keyDown(input, { key: 'Enter' });
    expect(props.onSelect).toHaveBeenCalledWith('branch');
  });

  it('dismisses results with Escape without selecting a hidden option', () => {
    render(<MemoryRouter><DomainScreen {...props} /></MemoryRouter>);
    const input = screen.getByRole('combobox');
    fireEvent.change(input, { target: { value: '검색' } });
    fireEvent.keyDown(input, { key: 'Escape' });
    expect(input).toHaveAttribute('aria-expanded', 'false');
    fireEvent.keyDown(input, { key: 'Enter' });
    expect(props.onSelect).not.toHaveBeenCalled();
  });

  it('expands restored ancestors when route selection changes without a remount', () => {
    const view = render(<MemoryRouter><DomainScreen {...props} sel="group" /></MemoryRouter>);
    expect(screen.queryByRole('button', { name: '검색 개념' })).not.toBeInTheDocument();
    view.rerender(<MemoryRouter><DomainScreen {...props} sel="leaf" /></MemoryRouter>);
    expect(screen.getByRole('button', { name: '검색 개념' })).toHaveAttribute('aria-current', 'true');
    expect(screen.getByRole('button', { name: /검색 가지/ })).toHaveAttribute('aria-expanded', 'true');
  });
});
