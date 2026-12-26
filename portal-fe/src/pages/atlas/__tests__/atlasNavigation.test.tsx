import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { MemoryRouter, Route, Routes, useLocation, useNavigate } from 'react-router-dom';
import { indexGraph } from '../atlasGraph';
import ConceptAtlasPage from '../ConceptAtlasPage';

vi.mock('../../../components/GNB', () => ({ default: () => null }));
vi.mock('../../../hooks/useHeritageSurface', () => ({ useHeritageSurface: () => {} }));
vi.mock('../../../seo/useSeo', () => ({ useSeo: () => {} }));
vi.mock('../AtlasHome', () => ({ default: () => null }));
vi.mock('../ConceptPanel', () => ({ default: () => null }));
vi.mock('../useAtlasData', () => ({
  useGraph: () => ({ data: graph, isLoading: false, isError: false }),
  useDescriptions: () => ({ data: {} }),
}));
vi.mock('../DomainScreen', () => ({ default: ({ sel, onSelect }: { sel?: string; onSelect: (id: string | null) => void }) => (
  <div><output data-testid="selection">{sel ?? 'none'}</output>
    {['a', 'b', 'foreign'].map((id) => <button key={id} onClick={() => onSelect(id)}>{id}</button>)}
  </div>
) }));
const graph = indexGraph({
  revision: 1, source: 'test', kinds: ['DOMAIN', 'TERM'], edgeKinds: ['CONTAINS'],
  domains: [['one', '첫 분야', '', 'root', 0], ['two', '둘째 분야', '', 'other', 0]],
  concepts: [['root', '분야', 0, 0], ['a', 'A', 1, 0], ['b', 'B', 1, 0], ['other', '다른 분야', 0, 1], ['foreign', 'C', 1, 1]],
  edges: [[0, 1, 0], [0, 2, 0], [3, 4, 0]],
});
function Controls() {
  const navigate = useNavigate();
  const location = useLocation();
  return <><button onClick={() => navigate(-1)}>back</button><button onClick={() => navigate(1)}>forward</button>
    <output data-testid="url">{location.pathname}{location.search}</output></>;
}
function setup(initial = '/tech/d/one') {
  render(<MemoryRouter initialEntries={[initial]}><Controls /><Routes>
    <Route path="/tech/d/:domain" element={<ConceptAtlasPage />} />
  </Routes></MemoryRouter>);
}
afterEach(cleanup);
describe('atlas selection browser history', () => {
  it('restores each same-field selection with back and forward', () => {
    setup();
    fireEvent.click(screen.getByRole('button', { name: 'a' }));
    fireEvent.click(screen.getByRole('button', { name: 'b' }));
    fireEvent.click(screen.getByRole('button', { name: 'back' }));
    expect(screen.getByTestId('selection')).toHaveTextContent('a');
    fireEvent.click(screen.getByRole('button', { name: 'back' }));
    expect(screen.getByTestId('selection')).toHaveTextContent('none');
    fireEvent.click(screen.getByRole('button', { name: 'forward' }));
    expect(screen.getByTestId('selection')).toHaveTextContent('a');
  });

  it('does not add a duplicate history entry for the current selection', () => {
    setup();
    fireEvent.click(screen.getByRole('button', { name: 'a' }));
    fireEvent.click(screen.getByRole('button', { name: 'a' }));
    fireEvent.click(screen.getByRole('button', { name: 'back' }));
    expect(screen.getByTestId('selection')).toHaveTextContent('none');
  });

  it('returns to the prior selection after visiting a different field', () => {
    setup('/tech/d/one?sel=a');
    fireEvent.click(screen.getByRole('button', { name: 'foreign' }));
    expect(screen.getByTestId('url')).toHaveTextContent('/tech/d/two?sel=foreign');
    fireEvent.click(screen.getByRole('button', { name: 'back' }));
    expect(screen.getByTestId('url')).toHaveTextContent('/tech/d/one?sel=a');
    expect(screen.getByTestId('selection')).toHaveTextContent('a');
  });
});
