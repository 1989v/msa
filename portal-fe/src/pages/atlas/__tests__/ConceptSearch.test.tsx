import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { MemoryRouter, useLocation } from 'react-router-dom';
import { ConceptSearch } from '../AtlasParts';

const suggest = vi.hoisted(() => vi.fn());
vi.mock('../../../api/searchApi', () => ({ suggestConcepts: suggest }));
function Location() { return <output data-testid="location">{useLocation().pathname}</output>; }
async function setup() {
  render(<MemoryRouter initialEntries={['/tech']}><ConceptSearch /><Location /></MemoryRouter>);
  const input = screen.getByRole('combobox', { name: '개념 찾기' });
  fireEvent.change(input, { target: { value: '검색' } });
  await screen.findByRole('option', { name: /ANN 검색/ });
  return input;
}
afterEach(cleanup);
beforeEach(() => { suggest.mockReset(); suggest.mockResolvedValue([
  { conceptId: 'search', name: '검색' }, { conceptId: 'ann/search', name: 'ANN 검색' },
]); });

describe('ConceptSearch keyboard navigation', () => {
  it('exposes the active option and selects the next result with ArrowDown and Enter', async () => {
    const input = await setup();
    expect(input).toHaveAttribute('aria-expanded', 'true');
    fireEvent.keyDown(input, { key: 'ArrowDown' });
    fireEvent.keyDown(input, { key: 'ArrowDown' });
    const active = screen.getByRole('option', { selected: true });
    expect(input).toHaveAttribute('aria-activedescendant', active.id);
    fireEvent.keyDown(input, { key: 'Enter' });
    expect(screen.getByTestId('location')).toHaveTextContent('/tech/c/ann%2Fsearch');
  });

  it('does not navigate on IME confirmation or Enter after Escape', async () => {
    const input = await setup();
    fireEvent.compositionStart(input);
    fireEvent.keyDown(input, { key: 'Enter', isComposing: true, keyCode: 229 });
    expect(screen.getByTestId('location').textContent).toBe('/tech');
    fireEvent.compositionEnd(input);
    fireEvent.keyDown(input, { key: 'Escape' });
    expect(input).toHaveAttribute('aria-expanded', 'false');
    fireEvent.keyDown(input, { key: 'Enter' });
    expect(screen.getByTestId('location').textContent).toBe('/tech');
  });

  it('supports normal click activation for touch and assistive input', async () => {
    await setup();
    fireEvent.click(screen.getByRole('option', { name: /ANN 검색/ }));
    expect(screen.getByTestId('location')).toHaveTextContent('/tech/c/ann%2Fsearch');
  });
});


describe('ConceptSearch asynchronous results', () => {
  it('does not show a late response for an earlier query', async () => {
    let resolveOld!: (value: { conceptId: string; name: string }[]) => void;
    suggest.mockReturnValueOnce(new Promise((resolve) => { resolveOld = resolve; }));
    suggest.mockResolvedValueOnce([{ conceptId: 'new', name: 'New result' }]);
    render(<MemoryRouter><ConceptSearch /></MemoryRouter>);
    const input = screen.getByRole('combobox');
    fireEvent.change(input, { target: { value: 'old' } });
    await waitFor(() => expect(suggest).toHaveBeenCalledWith('old'));
    fireEvent.change(input, { target: { value: 'new' } });
    await screen.findByRole('option', { name: /New result/ });
    await act(async () => { resolveOld([{ conceptId: 'old', name: 'Old result' }]); });
    expect(screen.queryByRole('option', { name: /Old result/ })).not.toBeInTheDocument();
    expect(screen.getByRole('option', { name: /New result/ })).toBeInTheDocument();
  });
});
