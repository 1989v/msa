import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import TechGlossaryPage, { type Concept } from './TechGlossaryPage';

const mocks = vi.hoisted(() => ({
  query: { data: undefined as Concept[] | undefined, isError: false },
  seo: vi.fn(),
}));
vi.mock('@tanstack/react-query', () => ({ useQuery: () => mocks.query }));
vi.mock('../seo/useSeo', () => ({ useSeo: (input: unknown) => mocks.seo(input) }));
vi.mock('./NotFoundPage', () => ({ default: () => <p>Not found</p> }));

const concepts: Concept[] = [
  { id: 1, conceptId: 'array', name: 'Array', category: 'DATA_STRUCTURE', level: 'BASIC', description: '연속된 메모리', synonyms: ['배열'] },
  { id: 2, conceptId: 'stack', name: 'Stack', category: 'DATA_STRUCTURE', level: 'BASIC', description: 'Last In First Out', synonyms: ['스택'] },
  { id: 3, conceptId: 'sort', name: 'Sort', category: 'ALGORITHM', level: 'BASIC', description: '정렬', synonyms: [] },
];
const show = (slug = 'data-structure') => render(
  <MemoryRouter initialEntries={[`/tech/${slug}`]}>
    <Routes><Route path="/tech/:category" element={<TechGlossaryPage />} /></Routes>
  </MemoryRouter>,
);

afterEach(cleanup);
beforeEach(() => {
  mocks.query = { data: concepts, isError: false };
  mocks.seo.mockClear();
});

describe('glossary in-category instant find', () => {
  it('matches trimmed case-insensitive names, aliases and definitions in this category only', () => {
    const { container } = show();
    const search = screen.getByRole('searchbox', { name: '이 분야에서 찾기' });
    for (const [query, id] of [['  aRRaY  ', 'array'], ['배열', 'array'], [' FIRST ', 'stack']]) {
      fireEvent.change(search, { target: { value: query } });
      expect(container.querySelectorAll('.glossary-row')).toHaveLength(1);
      expect(container.querySelector(`#${id}`)).toBeInTheDocument();
      expect(screen.getByRole('status')).toHaveTextContent('검색 결과 1개 / 전체 2개');
    }
    fireEvent.change(search, { target: { value: 'Sort' } });
    expect(container.querySelectorAll('.glossary-row')).toHaveLength(0);
    expect(screen.getByText(/검색 결과가 없습니다/)).toBeInTheDocument();
  });

  it('clears no-results searches, restores the complete list and returns focus to search', () => {
    const { container } = show();
    const search = screen.getByRole('searchbox');
    expect(search).toHaveAccessibleDescription('용어명, 동의어, 풀이로 찾을 수 있습니다.');
    fireEvent.change(search, { target: { value: 'missing' } });
    fireEvent.click(screen.getByRole('button', { name: '검색어 지우기' }));
    expect(search).toHaveValue('');
    expect(search).toHaveFocus();
    expect(container.querySelectorAll('.glossary-row')).toHaveLength(2);
    expect(screen.getByRole('status')).toHaveTextContent('전체 2개');
    expect(screen.queryByText(/검색 결과가 없습니다/)).not.toBeInTheDocument();
    fireEvent.change(search, { target: { value: '   ' } });
    expect(container.querySelectorAll('.glossary-row')).toHaveLength(2);
  });

  it('resets search on category navigation and preserves term anchor IDs and category links', () => {
    const { container } = show();
    expect(container.querySelector('#array')).toBeInTheDocument();
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: 'missing' } });
    fireEvent.click(screen.getByRole('link', { name: '알고리즘' }));
    expect(screen.getByRole('searchbox')).toHaveValue('');
    expect(container.querySelector('#sort')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'IT 개념 사전' })).toHaveAttribute('href', '/tech');
  });

  it('keeps the full category SEO and lede while filtering', () => {
    show();
    const originalSeo = mocks.seo.mock.calls.at(-1)?.[0];
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: 'missing' } });
    expect(screen.getByText('자료구조 분야의 개념 2개.')).toBeInTheDocument();
    expect(mocks.seo.mock.calls.at(-1)?.[0]).toEqual(originalSeo);
    const json = JSON.stringify(originalSeo.jsonLd);
    expect(json).toContain('DefinedTermSet');
    expect(json).toContain('BreadcrumbList');
    expect(json).toContain('Array');
    expect(json).toContain('Stack');
  });

  it.each([
    [undefined, false, '개념을 불러오는 중…'],
    [undefined, true, '개념을 불러오지 못했습니다.'],
    [[], false, '이 분류에는 아직 개념이 없습니다.'],
  ] as const)('keeps unavailable category state without search (%s, %s)', (data, isError, message) => {
    mocks.query = { data: data ? [...data] : undefined, isError };
    show();
    expect(screen.getByText(message)).toBeInTheDocument();
    expect(screen.queryByRole('searchbox')).not.toBeInTheDocument();
  });

  it('keeps invalid categories as not found', () => {
    show('unknown');
    expect(screen.getByText('Not found')).toBeInTheDocument();
    expect(screen.queryByRole('searchbox')).not.toBeInTheDocument();
  });
});
