import { fireEvent, render, screen, within } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { Link, MemoryRouter, Route, Routes } from 'react-router-dom';
import CommentThread from './CommentThread';
import type { BlogCommentNode } from '../../api/blogApi';
vi.mock('./PostCard', () => ({ formatDate: () => '2026-12-26' }));
const node = (id: number, body: string, replies: BlogCommentNode[] = []): BlogCommentNode => ({
  id, body, replies, mine: true, status: 'VISIBLE', createdAt: null, updatedAt: null,
  author: { displayName: `사용자${id}`, handle: null, avatarUrl: null, bio: null },
});
const comments = [node(1, '첫 댓글', [node(2, '첫 답글')]), node(3, '다른 댓글')];
const props = () => ({ comments, loggedIn: true, needsDisplayName: false, busy: false, error: null as string | null,
  onSubmit: vi.fn(), onEdit: vi.fn(), onDelete: vi.fn(), onRequireLogin: vi.fn() });
const change = (name: string, value: string) => fireEvent.change(screen.getByRole('textbox', { name }), { target: { value } });
const reply = (index = 0) => fireEvent.click(screen.getAllByRole('button', { name: '답글' })[index]);
describe('reply navigation and draft recovery', () => {
  it('toggles replies, focuses writer, isolates drafts and returns focus', () => {
    render(<CommentThread {...props()} />);
    const toggle = screen.getByRole('button', { name: '답글 1개 접기' });
    expect(toggle).toHaveAttribute('aria-expanded', 'true'); fireEvent.click(toggle);
    expect(screen.getByText('첫 답글')).not.toBeVisible();
    reply(); expect(screen.getByText('첫 답글')).toBeVisible();
    expect(screen.getByRole('textbox', { name: '사용자1의 댓글에 답글' })).toHaveFocus();
    change('사용자1의 댓글에 답글', '초안'); reply(1);
    expect(screen.getByRole('textbox', { name: '사용자3의 댓글에 답글' })).toHaveValue('');
    reply(); expect(screen.getByRole('textbox', { name: '사용자1의 댓글에 답글' })).toHaveValue('초안');
    fireEvent.click(screen.getByRole('button', { name: '댓글로 돌아가기' }));
    expect(screen.getByText('첫 댓글').closest('article')).toHaveFocus();
  });
  it('retains failed root draft, retries manually and preserves newer input on success', () => {
    const p = props(); const view = render(<CommentThread {...p} />);
    change('댓글 내용', '보낸 내용'); fireEvent.click(screen.getByRole('button', { name: '등록' }));
    view.rerender(<CommentThread {...p} busy />); view.rerender(<CommentThread {...p} error="등록 실패" />);
    expect(screen.getByRole('textbox', { name: '댓글 내용' })).toHaveValue('보낸 내용');
    expect(screen.getByRole('alert')).toHaveTextContent('등록 실패'); expect(p.onSubmit).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByRole('button', { name: '등록' })); expect(p.onSubmit).toHaveBeenCalledTimes(2);
    change('댓글 내용', '새 내용');
    view.rerender(<CommentThread {...p} comments={[...comments, node(4, '보낸 내용')]} />);
    expect(screen.getByRole('textbox', { name: '댓글 내용' })).toHaveValue('새 내용');
  });
  it('requires first name for replies, retains failure, clears on confirmed success and logout', () => {
    const p = props(); const view = render(<CommentThread {...p} needsDisplayName />);
    reply(); change('사용자1의 댓글에 답글', ' 답글 초안 ');
    expect(screen.getByRole('button', { name: '답글 남기기' })).toBeDisabled(); change('표시할 이름', '이름');
    fireEvent.click(screen.getByRole('button', { name: '답글 남기기' }));
    expect(p.onSubmit).toHaveBeenCalledWith({ parentId: 1, body: ' 답글 초안 ', displayName: '이름' });
    view.rerender(<CommentThread {...p} needsDisplayName error="답글 실패" />);
    expect(screen.getByRole('textbox', { name: '사용자1의 댓글에 답글' })).toHaveValue(' 답글 초안 ');
    expect(screen.getByRole('alert')).toHaveTextContent('답글 실패');
    view.rerender(<CommentThread {...p} comments={[node(1, '첫 댓글', [node(2, '첫 답글'), node(4, '답글 초안')]), comments[1]]} />);
    expect(screen.getByRole('textbox', { name: '사용자1의 댓글에 답글' })).toHaveValue('');
    change('댓글 내용', '비공개'); view.rerender(<CommentThread {...p} loggedIn={false} />);
    expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
    view.rerender(<CommentThread {...p} needsDisplayName />);
    expect(screen.getByRole('textbox', { name: '댓글 내용' })).toHaveValue('');
    expect(screen.getByRole('textbox', { name: '표시할 이름' })).toHaveValue('');
    expect(p.onSubmit).toHaveBeenCalledTimes(1);
  });
  it('retains edit after failure, closes on reflection and does not show removed edit text', () => {
    const p = props(); const view = render(<CommentThread {...p} />);
    fireEvent.click(within(screen.getByText('첫 댓글').closest('article')!).getByRole('button', { name: '수정' }));
    change('댓글 수정', '수정 내용'); fireEvent.click(screen.getByRole('button', { name: '저장' }));
    view.rerender(<CommentThread {...p} error="수정 실패" />);
    expect(screen.getByRole('textbox', { name: '댓글 수정' })).toHaveValue('수정 내용');
    expect(screen.getByRole('alert')).toHaveTextContent('수정 실패');
    view.rerender(<CommentThread {...p} comments={[node(1, '수정 내용', comments[0].replies), comments[1]]} />);
    expect(screen.queryByRole('textbox', { name: '댓글 수정' })).not.toBeInTheDocument();
    fireEvent.click(within(screen.getByText('수정 내용').closest('article')!).getByRole('button', { name: '수정' }));
    view.rerender(<CommentThread {...p} comments={[{ ...comments[0], status: 'DELETED' }]} />);
    expect(screen.queryByRole('textbox', { name: '댓글 수정' })).not.toBeInTheDocument();
    expect(screen.getByText('첫 답글')).toBeVisible();
  });
  it('isolates all composer state and inherited errors between cached post routes', () => {
    const p = { ...props(), error: '이전 글의 오류' };
    render(<MemoryRouter initialEntries={['/posts/a']}>
      <Link to="/posts/a">A</Link><Link to="/posts/b">B</Link>
      <Routes><Route path="/posts/:slug" element={<CommentThread {...p} needsDisplayName />} /></Routes>
    </MemoryRouter>);
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    change('표시할 이름', 'A 이름'); change('댓글 내용', 'A 초안');
    reply(); change('사용자1의 댓글에 답글', 'A 답글');
    fireEvent.click(within(screen.getByText('첫 댓글').closest('article')!).getByRole('button', { name: '수정' }));
    change('댓글 수정', 'A 수정'); fireEvent.click(screen.getByRole('button', { name: '저장' }));
    fireEvent.click(screen.getByRole('link', { name: 'B' }));
    expect(screen.getByRole('textbox', { name: '댓글 내용' })).toHaveValue('');
    expect(screen.getByRole('textbox', { name: '표시할 이름' })).toHaveValue('');
    expect(screen.queryByRole('textbox', { name: '댓글 수정' })).not.toBeInTheDocument();
    expect(screen.queryByRole('textbox', { name: '사용자1의 댓글에 답글' })).not.toBeInTheDocument();
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    fireEvent.click(within(screen.getByText('첫 댓글').closest('article')!).getByRole('button', { name: '수정' }));
    change('댓글 수정', 'B 수정');
    expect(screen.getByRole('button', { name: '저장' })).toBeEnabled();
    fireEvent.click(screen.getByRole('link', { name: 'A' }));
    expect(screen.getByRole('textbox', { name: '댓글 내용' })).toHaveValue('');
    expect(p.onSubmit).not.toHaveBeenCalled();
  });
  it('blocks duplicate edit saves across cancel/reopen and keeps newer input on delayed success', () => {
    const p = props(); const view = render(<CommentThread {...p} />);
    const open = () => fireEvent.click(within(screen.getByText('첫 댓글').closest('article')!).getByRole('button', { name: '수정' }));
    open(); change('댓글 수정', '보낸 수정'); fireEvent.click(screen.getByRole('button', { name: '저장' }));
    change('댓글 수정', '새 수정');
    expect(screen.getByRole('button', { name: '저장' })).toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: '저장' }));
    fireEvent.click(screen.getByRole('button', { name: '취소' })); open();
    expect(screen.getByRole('textbox', { name: '댓글 수정' })).toHaveValue('새 수정');
    expect(screen.getByRole('button', { name: '저장' })).toBeDisabled();
    expect(p.onEdit).toHaveBeenCalledTimes(1);
    view.rerender(<CommentThread {...p} comments={[node(1, '보낸 수정', comments[0].replies), comments[1]]} />);
    expect(screen.getByRole('textbox', { name: '댓글 수정' })).toHaveValue('새 수정');
    expect(screen.getByRole('button', { name: '저장' })).toBeEnabled();
    fireEvent.click(screen.getByRole('button', { name: '저장' }));
    expect(p.onEdit).toHaveBeenLastCalledWith(1, '새 수정');
    view.rerender(<CommentThread {...p} comments={[node(1, '새 수정', comments[0].replies), comments[1]]} />);
    expect(screen.queryByRole('textbox', { name: '댓글 수정' })).not.toBeInTheDocument();
  });
  it('ignores stale errors while pending, retries fresh errors, and rejects whitespace-only edits', () => {
    const p = props(); const view = render(<CommentThread {...p} error="오래된 실패" />);
    fireEvent.click(within(screen.getByText('첫 댓글').closest('article')!).getByRole('button', { name: '수정' }));
    change('댓글 수정', ' 첫 댓글 ');
    expect(screen.getByRole('button', { name: '저장' })).toBeDisabled();
    change('댓글 수정', '다시 수정'); fireEvent.click(screen.getByRole('button', { name: '저장' }));
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    view.rerender(<CommentThread {...p} error="오래된 실패" />);
    expect(screen.getByRole('button', { name: '저장' })).toBeDisabled();
    view.rerender(<CommentThread {...p} error="새 실패" />);
    expect(screen.getByRole('button', { name: '저장' })).toBeEnabled();
    fireEvent.click(screen.getByRole('button', { name: '저장' }));
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    view.rerender(<CommentThread {...p} error="새 실패" />);
    expect(screen.getByRole('button', { name: '저장' })).toBeDisabled();
    view.rerender(<CommentThread {...p} />);
    view.rerender(<CommentThread {...p} error="새 실패" />);
    expect(screen.getByRole('alert')).toHaveTextContent('새 실패');
    expect(screen.getByRole('button', { name: '저장' })).toBeEnabled();
    expect(p.onEdit).toHaveBeenCalledTimes(2);
  });

  it('recognizes repeated create failures from the busy transition without automatic retries', () => {
    const p = props(); const view = render(<CommentThread {...p} />);
    change('댓글 내용', '남길 댓글'); fireEvent.click(screen.getByRole('button', { name: '등록' }));
    view.rerender(<CommentThread {...p} busy />);
    view.rerender(<CommentThread {...p} error="등록 실패" />);
    fireEvent.click(screen.getByRole('button', { name: '등록' }));
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    view.rerender(<CommentThread {...p} busy error="등록 실패" />);
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    view.rerender(<CommentThread {...p} error="등록 실패" />);
    expect(screen.getByRole('alert')).toHaveTextContent('등록 실패');
    expect(screen.getByRole('textbox', { name: '댓글 내용' })).toHaveValue('남길 댓글');
    expect(p.onSubmit).toHaveBeenCalledTimes(2);
  });
  it('discards an unsent edit on cancel and prevents overlapping create and edit writes', () => {
    const p = props(); const view = render(<CommentThread {...p} />);
    const open = () => fireEvent.click(within(screen.getByText('첫 댓글').closest('article')!).getByRole('button', { name: '수정' }));
    open(); change('댓글 수정', '취소할 수정');
    fireEvent.click(screen.getByRole('button', { name: '취소' })); open();
    expect(screen.getByRole('textbox', { name: '댓글 수정' })).toHaveValue('첫 댓글');
    change('댓글 수정', '보낼 수정'); change('댓글 내용', '등록할 댓글');
    view.rerender(<CommentThread {...p} busy />);
    expect(screen.getByRole('button', { name: '저장' })).toBeDisabled();
    view.rerender(<CommentThread {...p} />);
    fireEvent.click(screen.getByRole('button', { name: '저장' }));
    expect(screen.getByRole('button', { name: '등록' })).toBeDisabled();
    expect(screen.getAllByRole('button', { name: '삭제' }).every((button) => button.hasAttribute('disabled'))).toBe(true);
  });

});
