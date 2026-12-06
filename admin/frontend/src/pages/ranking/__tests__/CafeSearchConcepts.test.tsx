import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { CafeSearchConcepts } from '../CafeSearchConcepts';
import * as ranking from '@/api/ranking';
import * as concepts from '@/api/cafeSearchConcepts';
vi.mock('@/api/ranking', async () => ({ ...await vi.importActual<typeof ranking>('@/api/ranking'), rankingGet: vi.fn() }));
vi.mock('@/api/cafeSearchConcepts', async () => ({ ...await vi.importActual<typeof concepts>('@/api/cafeSearchConcepts'), saveConcepts: vi.fn(), previewConcepts: vi.fn() }));
const snapshot: concepts.ConceptSnapshot = { revision: 4, concepts: [{ id: 'latte', label: '카페라떼', aliases: ['라떼'], relatedAliases: [], assignments: [] }] };
beforeEach(() => {
  vi.clearAllMocks();
  vi.mocked(ranking.rankingGet).mockImplementation(async path => path.endsWith('/menus') ? { content: [{ drinkKey: 'brand:latte:ICE:R', brandName: '브랜드', menuName: '원문 라떼', temperature: 'ICE', sizeLabel: 'R' }], totalElements: 1, page: 0, size: 30 } as never : structuredClone(snapshot) as never);
  vi.mocked(concepts.saveConcepts).mockResolvedValue({ ...snapshot, revision: 5 });
});
const view = () => render(<MemoryRouter><CafeSearchConcepts /></MemoryRouter>);
describe('menu search dictionary admin', () => {
  it('defaults old dictionaries to visible and saves exposure and user priority with revision', async () => {
    view(); await screen.findByRole('option', { name: /카페라떼/ });
    fireEvent.change(screen.getByLabelText('편집할 대표 메뉴'), { target: { value: 'latte' } });
    expect(screen.getByLabelText('검색 사전 노출')).toBeChecked();
    expect(screen.getByLabelText('검색 우선순위')).toHaveValue(0);
    fireEvent.click(screen.getByLabelText('검색 사전 노출'));
    fireEvent.change(screen.getByLabelText('검색 우선순위'), { target: { value: '8' } });
    fireEvent.click(screen.getByRole('button', { name: '사전 전체 저장' }));
    await waitFor(() => expect(concepts.saveConcepts).toHaveBeenCalledWith({ ...snapshot, concepts: [{ ...snapshot.concepts[0], searchVisible: false, searchPriority: 8 }] }));
  });
  it('allows canonical labels as aliases and excludes implicit links when unlinked', async () => {
    expect(concepts.conceptValidation([{ ...snapshot.concepts[0], aliases: ['카페라떼'] }])).toBe('');
    vi.mocked(ranking.rankingGet).mockImplementation(async path => path.endsWith('/menus') ? { content: [{ drinkKey: 'implicit', brandName: '브랜드', menuName: '라떼', conceptId: 'latte', matchType: 'SIMILAR' }], totalElements: 1, page: 0, size: 30 } as never : structuredClone(snapshot) as never);
    view(); await screen.findByText('브랜드 / 라떼');
    fireEvent.click(screen.getByRole('button', { name: '연결 해제' }));
    fireEvent.click(screen.getByRole('button', { name: '사전 전체 저장' }));
    await waitFor(() => expect(concepts.saveConcepts).toHaveBeenCalledWith({ ...snapshot, excludedDrinkKeys: ['implicit'] }));
  });
  it('prevents duplicate aliases, links stable keys and saves a revision guarded snapshot', async () => {
    view(); await screen.findByRole('option', { name: /카페라떼/ });
    fireEvent.change(screen.getByLabelText('편집할 대표 메뉴'), { target: { value: 'latte' } });
    fireEvent.change(screen.getByLabelText('유사 검색 별칭 입력'), { target: { value: '라 떼' } });
    fireEvent.click(screen.getAllByRole('button', { name: '별칭 추가' })[0]);
    expect(screen.getByRole('button', { name: '사전 전체 저장' })).toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: '라 떼 별칭 삭제' }));
    fireEvent.click(screen.getByRole('button', { name: '선택 대표 메뉴에 유사 연결' }));
    fireEvent.click(screen.getByRole('button', { name: '사전 전체 저장' }));
    await waitFor(() => expect(concepts.saveConcepts).toHaveBeenCalledWith({ ...snapshot, excludedDrinkKeys: [], concepts: [{ ...snapshot.concepts[0], assignments: [{ drinkKey: 'brand:latte:ICE:R', matchType: 'SIMILAR' }] }] }));
  });
  it('preserves draft on conflict and previews original menu names by match type', async () => {
    vi.mocked(concepts.saveConcepts).mockRejectedValue({ isAxiosError: true, response: { status: 409 } });
    vi.mocked(concepts.previewConcepts).mockResolvedValue({ content: [{ drinkKey: 'key', menuName: '브랜드 원문', brandName: '브랜드', matchType: 'SIMILAR', matchReason: 'REGISTERED_ALIAS' } as concepts.ConceptMenu], totalElements: 1, page: 0, size: 50 });
    view(); await screen.findByRole('option', { name: /카페라떼/ });
    fireEvent.change(screen.getByLabelText('편집할 대표 메뉴'), { target: { value: 'latte' } });
    fireEvent.change(screen.getByLabelText('대표 메뉴 이름'), { target: { value: '수정된 대표 메뉴' } });
    fireEvent.click(screen.getByRole('button', { name: '사전 전체 저장' }));
    await screen.findByText(/초안은 보존됩니다/);
    expect(screen.getByLabelText('대표 메뉴 이름')).toHaveValue('수정된 대표 메뉴');
    fireEvent.change(screen.getByLabelText('미리보기 검색어'), { target: { value: '라떼' } });
    fireEvent.click(screen.getByRole('button', { name: '검색 미리보기' }));
    await screen.findByText(/브랜드 \/ 브랜드 원문/);
    expect(concepts.previewConcepts).toHaveBeenCalledWith('라떼');
    expect(screen.getByRole('heading', { name: '등록 별칭' })).toBeInTheDocument();
  });
});
