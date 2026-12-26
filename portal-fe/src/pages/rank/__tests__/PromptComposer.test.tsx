import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, expect, it, vi } from 'vitest';
import PromptComposer from '../PromptComposer';
import { newPeerDraft, PEER_DRAFT_KEY, readPeerDraft } from '../peerPromptDraft';
import { createPeerPrompt } from '../../../api/peerPromptsApi';
import { fetchStudioOverview } from '../../../api/blogApi';
import { useAuth } from '../../../auth/useAuth';
vi.mock('../../../api/peerPromptsApi', async original => ({ ...await original<typeof import('../../../api/peerPromptsApi')>(), createPeerPrompt: vi.fn() }));
vi.mock('../../../api/blogApi', async original => ({ ...await original<typeof import('../../../api/blogApi')>(), fetchStudioOverview: vi.fn() }));
vi.mock('../../../auth/useAuth', () => ({ useAuth: vi.fn() }));
function setup(path = '/prompts/new') {
 return render(<QueryClientProvider client={new QueryClient()}><MemoryRouter initialEntries={[path]}><PromptComposer /></MemoryRouter></QueryClientProvider>);
}
function completeDraft() {
 const draft = newPeerDraft({ domain: 'DATA', title: '검토 제목', purpose: '업무 목적', modelContext: '사용 모델', promptText: '소중한 원문', tags: ['REVIEW'] }); draft.displayName = '작성자'; return draft;
}
beforeEach(() => { vi.restoreAllMocks(); sessionStorage.clear(); vi.mocked(useAuth).mockReturnValue({ isLoggedIn: false, userId: null, login: vi.fn(), logout: vi.fn() }); });
it('prefills valid discovery choices only for fresh drafts', () => {
 const mounted = setup('/prompts/new?domain=DESIGN&tag=PLANNING');
 expect(screen.getByLabelText('분야')).toHaveValue('DESIGN'); expect(screen.getByRole('checkbox', { name: '기획' })).toBeChecked(); mounted.unmount();
 sessionStorage.setItem(PEER_DRAFT_KEY, JSON.stringify(completeDraft())); setup('/prompts/new?domain=DESIGN&tag=PLANNING');
 expect(screen.getByLabelText('분야')).toHaveValue('DATA'); expect(screen.getByRole('checkbox', { name: '검토' })).toBeChecked();
});
it('rejects inherited query values', () => {
 setup('/prompts/new?domain=constructor&tag=toString'); expect(screen.getByLabelText('분야')).toHaveValue('SOFTWARE');
 expect(screen.getAllByRole('checkbox').every(input => !(input as HTMLInputElement).checked)).toBe(true);
});
it('retains current content after confirmed conflict recovery', () => {
 const draft = completeDraft(); sessionStorage.setItem(PEER_DRAFT_KEY, JSON.stringify(draft)); setup();
 sessionStorage.setItem(PEER_DRAFT_KEY, JSON.stringify({ ...draft, revision: 'newer', content: { ...draft.content, title: '저장된 제목' } }));
 fireEvent.change(screen.getByLabelText('제목'), { target: { value: '현재 제목' } });
 expect(screen.getByRole('button', { name: '미리보기' })).toBeDisabled();
 fireEvent.click(screen.getByRole('button', { name: '저장된 초안 불러오기' })); expect(screen.getByLabelText('제목')).toHaveValue('현재 제목');
 fireEvent.click(screen.getByRole('button', { name: '초안 불러오기 확인' })); expect(screen.getByLabelText('제목')).toHaveValue('저장된 제목');
 expect((screen.getByLabelText('불러오기 전 작성 내용') as HTMLTextAreaElement).value).toContain('현재 제목');
});
it('requires confirmation to recover malformed storage', () => {
 sessionStorage.setItem(PEER_DRAFT_KEY, '{broken'); setup();
 fireEvent.change(screen.getByLabelText('제목'), { target: { value: '복구한 제목' } }); expect(sessionStorage.getItem(PEER_DRAFT_KEY)).toBe('{broken');
 fireEvent.click(screen.getByRole('button', { name: '현재 내용으로 초안 교체' })); expect(sessionStorage.getItem(PEER_DRAFT_KEY)).toBe('{broken');
 fireEvent.click(screen.getByRole('button', { name: '초안 교체 확인' })); expect(readPeerDraft()?.content.title).toBe('복구한 제목');
});
it('protects storage changed while replacement confirmation is open', () => {
 sessionStorage.setItem(PEER_DRAFT_KEY, '{broken'); setup(); fireEvent.change(screen.getByLabelText('제목'), { target: { value: '내 내용' } });
 fireEvent.click(screen.getByRole('button', { name: '현재 내용으로 초안 교체' })); const other = completeDraft(); sessionStorage.setItem(PEER_DRAFT_KEY, JSON.stringify(other));
 fireEvent.click(screen.getByRole('button', { name: '초안 교체 확인' })); expect(readPeerDraft()?.revision).toBe(other.revision); expect(screen.getByLabelText('제목')).toHaveValue('내 내용');
});
it('retains content through storage failure and retry', () => {
 setup(); const storage = vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => { throw new Error('full'); });
 fireEvent.change(screen.getByLabelText('프롬프트 원문'), { target: { value: '저장되지 않은 원문' } }); fireEvent.click(screen.getByRole('button', { name: '복사용 내용 보기' }));
 expect((screen.getByLabelText('복사해 보관할 작성 내용') as HTMLTextAreaElement).value).toContain('저장되지 않은 원문');
 const event = new Event('beforeunload', { cancelable: true }); window.dispatchEvent(event); expect(event.defaultPrevented).toBe(true);
 storage.mockRestore(); fireEvent.click(screen.getByRole('button', { name: '초안 저장 다시 시도' })); expect(readPeerDraft()?.content.promptText).toBe('저장되지 않은 원문');
});
it('returns from preview directly to the original prompt with focus', async () => {
 sessionStorage.setItem(PEER_DRAFT_KEY, JSON.stringify(completeDraft())); setup(); fireEvent.click(screen.getByRole('button', { name: '미리보기' }));
 fireEvent.click(screen.getByRole('button', { name: '원문 수정' })); await waitFor(() => expect(screen.getByLabelText('프롬프트 원문')).toHaveFocus()); expect(screen.getByLabelText('프롬프트 원문')).toHaveValue('소중한 원문');
});

it('blocks posting until the account name settles and retains failed posts without duplicates', async () => {
 vi.mocked(useAuth).mockReturnValue({ isLoggedIn: true, userId: '1', login: vi.fn(), logout: vi.fn() });
 let resolveAccount!: (value: Awaited<ReturnType<typeof fetchStudioOverview>>) => void;
 vi.mocked(fetchStudioOverview).mockImplementation(() => new Promise(resolve => { resolveAccount = resolve; }));
 let rejectPost!: (error: Error) => void;
 vi.mocked(createPeerPrompt).mockImplementation(() => new Promise((_, reject) => { rejectPost = reject; }));
 sessionStorage.setItem(PEER_DRAFT_KEY, JSON.stringify(completeDraft())); setup();
 fireEvent.click(screen.getByRole('button', { name: '미리보기' }));
 expect(screen.getByRole('button', { name: '게시 이름 확인 중…' })).toBeDisabled(); expect(createPeerPrompt).not.toHaveBeenCalled();
 resolveAccount({ profile: null, canWrite: false, draftCount: 0, publishedCount: 0, totalViews: 0 });
 const publish = await screen.findByRole('button', { name: '공개 게시하기' }); fireEvent.click(publish); fireEvent.click(publish);
 expect(createPeerPrompt).toHaveBeenCalledTimes(1); rejectPost(new Error('공개 요청 실패'));
 await screen.findByText('공개 요청 실패'); expect(readPeerDraft()?.content.promptText).toBe('소중한 원문'); expect(readPeerDraft()?.step).toBe('preview');
});

function recoverConflict() {
 const draft = completeDraft(); sessionStorage.setItem(PEER_DRAFT_KEY, JSON.stringify(draft)); setup();
 sessionStorage.setItem(PEER_DRAFT_KEY, JSON.stringify({ ...draft, revision: 'newer', content: { ...draft.content, title: '저장된 제목' } }));
 fireEvent.change(screen.getByLabelText('제목'), { target: { value: '현재 제목' } });
 fireEvent.click(screen.getByRole('button', { name: '저장된 초안 불러오기' }));
 fireEvent.click(screen.getByRole('button', { name: '초안 불러오기 확인' }));
}
it('preserves the pre-load copy across folding and live edits', () => {
 recoverConflict();
 fireEvent.click(screen.getByRole('button', { name: '보관 내용 접기' }));
 fireEvent.click(screen.getByRole('button', { name: '복사용 내용 보기' }));
 expect((screen.getByLabelText('불러오기 전 작성 내용') as HTMLTextAreaElement).value).toContain('현재 제목');
 expect((screen.getByLabelText('복사해 보관할 작성 내용') as HTMLTextAreaElement).value).toContain('저장된 제목');
 fireEvent.change(screen.getByLabelText('제목'), { target: { value: '수정한 제목' } });
 expect((screen.getByLabelText('복사해 보관할 작성 내용') as HTMLTextAreaElement).value).toContain('수정한 제목');
 expect((screen.getByLabelText('불러오기 전 작성 내용') as HTMLTextAreaElement).value).toContain('현재 제목');
});
it.each(['{broken', null])('preserves the original copy when subsequent loading fails: %s', raw => {
 recoverConflict();
 if (raw === null) sessionStorage.removeItem(PEER_DRAFT_KEY); else sessionStorage.setItem(PEER_DRAFT_KEY, raw);
 fireEvent.change(screen.getByLabelText('제목'), { target: { value: '다음 작성 내용' } });
 fireEvent.click(screen.getByRole('button', { name: '저장된 초안 불러오기' }));
 fireEvent.click(screen.getByRole('button', { name: '초안 불러오기 확인' }));
 expect((screen.getByLabelText('불러오기 전 작성 내용') as HTMLTextAreaElement).value).toContain('현재 제목');
 expect(screen.getByLabelText('제목')).toHaveValue('다음 작성 내용');
});
it.each(['저장된 초안 불러오기', '현재 내용으로 초안 교체'])('clears pending %s confirmation on edits', action => {
 sessionStorage.setItem(PEER_DRAFT_KEY, '{broken'); setup();
 fireEvent.change(screen.getByLabelText('제목'), { target: { value: '내 내용' } });
 fireEvent.click(screen.getByRole('button', { name: action }));
 fireEvent.change(screen.getByLabelText('제목'), { target: { value: '새 내용' } });
 expect(screen.queryByRole('button', { name: /초안 (불러오기|교체) 확인/ })).not.toBeInTheDocument();
});
it('requires renewed confirmation if stored draft changes before loading', () => {
 const draft = completeDraft(); sessionStorage.setItem(PEER_DRAFT_KEY, JSON.stringify(draft)); setup();
 sessionStorage.setItem(PEER_DRAFT_KEY, JSON.stringify({ ...draft, revision: 'newer' }));
 fireEvent.change(screen.getByLabelText('제목'), { target: { value: '현재 제목' } });
 fireEvent.click(screen.getByRole('button', { name: '저장된 초안 불러오기' }));
 sessionStorage.setItem(PEER_DRAFT_KEY, JSON.stringify({ ...draft, revision: 'latest', content: { ...draft.content, title: '더 새로운 제목' } }));
 fireEvent.click(screen.getByRole('button', { name: '초안 불러오기 확인' }));
 expect(screen.getByLabelText('제목')).toHaveValue('현재 제목');
 expect(screen.queryByRole('button', { name: '초안 불러오기 확인' })).not.toBeInTheDocument();
 fireEvent.click(screen.getByRole('button', { name: '저장된 초안 불러오기' }));
 fireEvent.click(screen.getByRole('button', { name: '초안 불러오기 확인' }));
 expect(screen.getByLabelText('제목')).toHaveValue('더 새로운 제목');
});
