import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { PeerReview, PromptDetail } from '../../api/peerPromptsApi';
import { useAuth } from '../../auth/useAuth';
import PeerPromptView from './PeerPromptView';

vi.mock('../../auth/useAuth', () => ({ useAuth: vi.fn() }));
vi.mock('./PeerPromptForms', () => ({ PeerReviewForm: () => <div>리뷰 작성 양식</div> }));

const review: PeerReview = {
  id: 11, reviewerName: 'Alice', mine: false, createdAt: '2026-12-20T12:00:00',
  content: { reviewerDomain: 'Data', reviewerRole: 'Analyst', score: 4, worked: 'Clarity', limitations: 'Privacy', context: 'Sandbox' },
};
const ownReview: PeerReview = {
  ...review, id: 12, mine: true, reviewerName: '내 이름',
  content: { ...review.content, worked: '이전 작업에 유용했습니다', limitations: '오래된 버전', context: '모델 B' },
};
function detail(promptText = '  첫 줄\n\t<script>예시</script>\n마지막 줄  '): PromptDetail {
  return {
    summary: { id: 7, domain: 'SOFTWARE', title: '코드 검토', purpose: '목적', authorName: '작성자', createdAt: '2026-12-20T12:00:00', reviewCount: 101, ratingAverage: 4, ranked: true, mine: false },
    content: { domain: 'SOFTWARE', title: '코드 검토', purpose: '목적', modelContext: '모델 A', promptText },
    reviews: [review], myReview: ownReview,
  };
}
function setup(value = detail()) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  const view = (next: PromptDetail) => <QueryClientProvider client={client}><MemoryRouter><PeerPromptView key={next.summary.id} detail={next} /></MemoryRouter></QueryClientProvider>;
  const mounted = render(view(value));
  return { ...mounted, changeDetail: (next: PromptDetail) => mounted.rerender(view(next)) };
}
function clipboard(writeText?: (text: string) => Promise<void>) {
  Object.defineProperty(navigator, 'clipboard', { configurable: true, value: writeText ? { writeText } : undefined });
}
beforeEach(() => {
  vi.mocked(useAuth).mockReturnValue({ isLoggedIn: false, userId: null, login: vi.fn(), logout: vi.fn() });
  clipboard();
});
afterEach(() => { cleanup(); vi.restoreAllMocks(); });

describe('prompt reader', () => {
  it('expands and collapses a long prompt while copying the untouched full text', async () => {
    const text = `  ${'긴본문'.repeat(600)}\n\t<script>예시</script>\n마지막 줄  `;
    const writeText = vi.fn().mockResolvedValue(undefined);
    clipboard(writeText);
    const { container } = setup(detail(text));
    const toggle = screen.getByRole('button', { name: '원문 전체 보기' });
    const pre = container.querySelector('pre')!;
    expect(toggle).toHaveAttribute('aria-expanded', 'false');
    expect(toggle).toHaveAttribute('aria-controls', pre.id);
    expect(pre.textContent).not.toBe(text);
    fireEvent.click(screen.getByRole('button', { name: '원문 복사' }));
    await screen.findByText('원문 복사를 완료했습니다.');
    expect(writeText).toHaveBeenCalledWith(text);
    fireEvent.click(toggle);
    expect(pre.textContent).toBe(text);
    expect(screen.getByRole('button', { name: '원문 접기' })).toHaveAttribute('aria-expanded', 'true');
    expect(container.querySelector('script')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: '원문 접기' }));
    expect(pre.textContent).not.toContain('마지막 줄');
  });

  it('keeps short prompts complete and links directly to reviews near the top', () => {
    const value = detail();
    const { container } = setup(value);
    expect(container.querySelector('pre')?.textContent).toBe(value.content.promptText);
    expect(screen.queryByRole('button', { name: '원문 전체 보기' })).toBeNull();
    const link = screen.getByRole('link', { name: '동료 리뷰로 이동' });
    const target = document.getElementById(link.getAttribute('href')!.slice(1));
    expect(target).toBe(screen.getByRole('region', { name: '동료 리뷰 101개' }));
    expect(target).toHaveAttribute('tabindex', '-1');
    expect(link.compareDocumentPosition(container.querySelector('pre')!) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  });

  it('preserves a whole emoji at the preview boundary', () => {
    const { container } = setup(detail(`${'a'.repeat(1199)}😀마지막`));
    expect(container.querySelector('pre')?.textContent).toBe(`${'a'.repeat(1199)}😀\n…`);
  });

  it('shows an exact selectable manual copy target when clipboard is unavailable', async () => {
    const value = detail();
    setup(value);
    fireEvent.click(screen.getByRole('button', { name: '원문 복사' }));
    const target = await screen.findByRole('textbox', { name: '직접 복사할 원문' });
    expect(target).toHaveValue(value.content.promptText);
    expect(target).toHaveAttribute('readonly');
    expect(screen.getByText(/Ctrl\+C, Command\+C/)).toBeTruthy();
    fireEvent.focus(target);
    expect((target as HTMLTextAreaElement).selectionStart).toBe(0);
    expect((target as HTMLTextAreaElement).selectionEnd).toBe(value.content.promptText.length);
  });

  it('offers the stable URL after rejected link copying and clears failure after success', async () => {
    const writeText = vi.fn().mockRejectedValueOnce(new Error('denied')).mockResolvedValue(undefined);
    clipboard(writeText);
    setup();
    fireEvent.click(screen.getByRole('button', { name: '링크 복사' }));
    expect(await screen.findByRole('textbox', { name: '직접 복사할 링크' })).toHaveValue('https://rank.1989v.com/prompts/7');
    expect(writeText).toHaveBeenCalledWith('https://rank.1989v.com/prompts/7');
    fireEvent.click(screen.getByRole('button', { name: '원문 복사' }));
    await screen.findByText('원문 복사를 완료했습니다.');
    expect(screen.queryByRole('textbox', { name: /직접 복사할/ })).toBeNull();
  });

  it('clears feedback on content change and ignores the previous pending copy completion', async () => {
    let finish!: () => void;
    const writeText = vi.fn().mockRejectedValueOnce(new Error('denied')).mockImplementationOnce(() => new Promise<void>((resolve) => { finish = resolve; }));
    clipboard(writeText);
    const mounted = setup();
    fireEvent.click(screen.getByRole('button', { name: '원문 복사' }));
    await screen.findByRole('textbox', { name: '직접 복사할 원문' });
    fireEvent.click(screen.getByRole('button', { name: '원문 복사' }));
    mounted.changeDetail(detail('새 원문'));
    expect(screen.queryByRole('textbox', { name: /직접 복사할/ })).toBeNull();
    await act(async () => finish());
    expect(screen.queryByText('원문 복사를 완료했습니다.')).toBeNull();
  });
});

describe('loaded review search', () => {
  it.each(['alice', 'DATA', 'analyst', 'clarity', 'privacy', 'sandbox'])('finds %s across review fields without changing total-review caveats', (query) => {
    const value = detail();
    value.myReview = null;
    setup(value);
    const input = screen.getByRole('searchbox', { name: '리뷰에서 검색' });
    expect(input).toHaveAccessibleDescription(/불러온 리뷰에만 적용됩니다/);
    expect(input).toHaveAttribute('autocomplete', 'off');
    fireEvent.change(input, { target: { value: ` ${query} ` } });
    expect(screen.getByRole('heading', { name: 'Alice · 4 / 5' })).toBeTruthy();
    expect(screen.getByText('불러온 리뷰 1개 중 1개 표시')).toBeTruthy();
    expect(screen.getByText('최근 리뷰 1개를 불러왔습니다. 평점은 전체 101개를 반영합니다.')).toBeTruthy();
    expect(screen.getByText(/검증된 전문가 자격이 아닙니다/)).toBeTruthy();
  });

  it('searches the separate older own review, clears the query and explains no matches', () => {
    setup();
    const input = screen.getByRole('searchbox', { name: '리뷰에서 검색' });
    fireEvent.change(input, { target: { value: '오래된' } });
    expect(screen.getByText('이전에 작성한 내 리뷰')).toBeTruthy();
    expect(screen.getByRole('button', { name: '내 리뷰 삭제' })).toBeTruthy();
    expect(screen.queryByRole('heading', { name: 'Alice · 4 / 5' })).toBeNull();
    expect(screen.getByText('불러온 리뷰 2개 중 1개 표시')).toBeTruthy();
    fireEvent.change(input, { target: { value: '없는 검색어' } });
    expect(screen.getByText('검색어와 일치하는 리뷰가 없습니다.')).toBeTruthy();
    expect(screen.getByText('불러온 리뷰 2개 중 0개 표시')).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: '검색어 지우기' }));
    expect(input).toHaveValue('');
    expect(screen.getByText('불러온 리뷰 2개 중 2개 표시')).toBeTruthy();
    expect(screen.getByRole('button', { name: '검색어 지우기' })).toBeDisabled();
  });

  it('does not duplicate an already loaded own review and preserves author permissions', () => {
    const value = detail();
    value.reviews = [ownReview];
    value.summary.mine = true;
    setup(value);
    expect(screen.getByText('불러온 리뷰 1개 중 1개 표시')).toBeTruthy();
    expect(screen.queryByText('이전에 작성한 내 리뷰')).toBeNull();
    expect(screen.getAllByRole('button', { name: '내 리뷰 삭제' })).toHaveLength(1);
    expect(screen.getByRole('button', { name: '내 프롬프트 삭제' })).toBeTruthy();
    expect(screen.getByText('작성자는 자신의 프롬프트를 평가할 수 없습니다.')).toBeTruthy();
    expect(screen.queryByText('리뷰 작성 양식')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: '내 프롬프트 삭제' }));
    expect(within(screen.getByRole('alert')).getByRole('button', { name: '삭제 확인' })).toBeTruthy();
  });

  it('does not show an empty search form when no reviews were loaded', () => {
    const value = detail();
    value.reviews = [];
    value.myReview = null;
    value.summary.reviewCount = 0;
    setup(value);
    expect(screen.queryByRole('searchbox')).toBeNull();
    expect(screen.getByText(/아직 리뷰가 없습니다/)).toBeTruthy();
  });

  it('keeps query and contents in memory and resets them for a different prompt', async () => {
    const storage = vi.spyOn(Storage.prototype, 'setItem');
    const href = window.location.href;
    const mounted = setup();
    fireEvent.change(screen.getByRole('searchbox'), { target: { value: 'Privacy' } });
    fireEvent.click(screen.getByRole('button', { name: '원문 복사' }));
    await screen.findByRole('textbox', { name: '직접 복사할 원문' });
    expect(storage).not.toHaveBeenCalled();
    expect(window.location.href).toBe(href);
    const next = detail('다음 원문');
    next.summary.id = 8;
    mounted.changeDetail(next);
    expect(screen.getByRole('searchbox')).toHaveValue('');
    expect(screen.queryByRole('textbox', { name: /직접 복사할/ })).toBeNull();
  });
});
