import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import SupportPage from '../SupportPage';
import { AppLayout } from '@/components/layout/AppLayout';
import { supportApi, type Ticket, type Grants } from '../api';
const auth = vi.hoisted(() => ({ status: 'admin' }));
vi.mock('@/hooks/useAuth', () => ({ useAuth: () => auth }));
vi.mock('@/components/layout/Header', () => ({ Header: () => null }));
vi.mock('@/components/layout/Sidebar', () => ({ Sidebar: () => null }));
vi.mock('../api', () => ({ supportApi: { list: vi.fn(), reply: vi.fn(), adminGrants: vi.fn(), setGrants: vi.fn(), activeGrants: vi.fn(), resolveAccount: vi.fn(), screenshot: vi.fn() } }));
const api = vi.mocked(supportApi);
const ticket = (id = 'a', ownerKey = 'owner-a-private-identifier'): Ticket => ({ id, ownerKey, title: '접수한 문의 제목', body: '문의 본문 내용입니다', submission: { service: 'portal', page: 'home', category: 'BUG', problem: 'NOT_LOADING' }, status: 'OPEN', createdAt: '2026-12-15T00:00:00Z', reply: null, analysis: 'LOW_RISK_SUGGESTION' });
function view() {
  return <MemoryRouter initialEntries={['/support']}><Routes><Route element={<AppLayout />}><Route path="/support" element={<SupportPage />} /></Route><Route path="/login" element={<p>login gate</p>} /><Route path="/unauthorized" element={<p>role gate</p>} /></Routes></MemoryRouter>;
}
beforeEach(() => {
  vi.resetAllMocks(); auth.status = 'admin';
  URL.createObjectURL = vi.fn(() => 'blob:private-image'); URL.revokeObjectURL = vi.fn();
  api.list.mockResolvedValue([ticket()]); api.activeGrants.mockResolvedValue([]);
  api.adminGrants.mockResolvedValue({ attachments: false, autoFix: false });
  api.setGrants.mockResolvedValue({ attachments: false, autoFix: false });
});
afterEach(cleanup);
describe('authenticated admin support', () => {
  it.each(['anonymous', 'forbidden', 'checking', 'error'])('never requests private data while auth is %s', status => {
    auth.status = status; render(view()); expect(api.list).not.toHaveBeenCalled(); expect(api.activeGrants).not.toHaveBeenCalled();
  });
  it('reads tickets with text and registered labels, only short writer labels and no persistence', async () => {
    const persist = vi.spyOn(Storage.prototype, 'setItem'); render(view()); await screen.findByText('문의 본문 내용입니다');
    expect(api.list).toHaveBeenCalledWith(); expect(screen.getByText('메인 · 오류 신고')).toBeInTheDocument();
    expect(document.body.textContent).not.toContain('owner-a-private-identifier'); expect(persist).not.toHaveBeenCalled(); persist.mockRestore();
  });
  it('retries sanitized list errors', async () => {
    api.list.mockRejectedValueOnce(new Error('sensitive diagnostic')); render(view());
    expect(await screen.findByRole('alert')).toHaveTextContent('요청을 처리하지 못했습니다');
    expect(document.body.textContent).not.toContain('sensitive diagnostic');
    fireEvent.click(screen.getByRole('button', { name: '다시 불러오기' })); await screen.findByText('문의 본문 내용입니다');
  });
  it('publishes reply and status and warns before closure', async () => {
    api.reply.mockResolvedValue({ ...ticket(), reply: 'RESOLVED', status: 'CLOSED' }); render(view());
    fireEvent.change(await screen.findByLabelText('처리 상태'), { target: { value: 'CLOSED' } });
    fireEvent.change(screen.getByLabelText('회원에게 보일 답변'), { target: { value: 'RESOLVED' } });
    expect(screen.getByText('종료된 문의와 답변은 종료일로부터 90일 뒤 삭제됩니다.')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: '답변 공개하기' }));
    await screen.findByText('종료된 문의는 종료일로부터 90일 뒤 삭제됩니다.');
    expect(api.reply).toHaveBeenCalledWith('a', 'RESOLVED', 'CLOSED'); expect(screen.getByText('답변: 수정했습니다')).toBeInTheDocument();
  });
  it('loads a protected screenshot only on demand and revokes it on exit', async () => {
    api.list.mockResolvedValue([{ ...ticket(), hasScreenshot: true }]); api.screenshot.mockResolvedValue({ screenshotBase64: '/9j/AA==' });
    const page = render(view()); const button = await screen.findByRole('button', { name: '첨부 이미지 보기' });
    expect(api.screenshot).not.toHaveBeenCalled(); fireEvent.click(button); await screen.findByAltText('문의에 첨부한 이미지');
    expect(api.screenshot).toHaveBeenCalledWith('a'); expect(screen.getByRole('link', { name: '이미지 내려받기' })).toHaveAttribute('download', 'support-screenshot.jpg');
    page.unmount(); expect(URL.revokeObjectURL).toHaveBeenCalledWith('blob:private-image');
  });
  it('rejects malformed attachments and ignores image reads resolving after exit', async () => {
    api.list.mockResolvedValue([{ ...ticket(), hasScreenshot: true }]); api.screenshot.mockResolvedValueOnce({ screenshotBase64: 'PHN2Zz4=' });
    const page = render(view()); fireEvent.click(await screen.findByRole('button', { name: '첨부 이미지 보기' }));
    await screen.findByRole('alert'); expect(URL.createObjectURL).not.toHaveBeenCalled();
    let done!: (value: { screenshotBase64: string }) => void;
    api.screenshot.mockImplementationOnce(() => new Promise(resolve => { done = resolve; }));
    fireEvent.click(screen.getByRole('button', { name: '첨부 이미지 보기' })); page.unmount();
    await act(async () => done({ screenshotBase64: '/9j/AA==' })); expect(URL.createObjectURL).not.toHaveBeenCalled();
  });
  it('lists aged-out grants, resolves a member number, and independently revokes rights', async () => {
    api.list.mockResolvedValue([]); api.activeGrants.mockResolvedValue([{ ownerKey: 'aged-out-private', attachments: true, autoFix: true }]);
    api.adminGrants.mockResolvedValue({ attachments: true, autoFix: true }); api.resolveAccount.mockResolvedValue({ ownerKey: 'resolved-private' });
    render(view()); fireEvent.click(await screen.findByRole('button', { name: '작성자 aged-out 권한 관리' }));
    await waitFor(() => expect(screen.getByLabelText('이미지 첨부 허용')).toBeChecked()); fireEvent.click(screen.getByLabelText('이미지 첨부 허용'));
    fireEvent.click(screen.getByRole('button', { name: '계정 권한 저장' })); await screen.findByText('계정 권한을 저장했습니다');
    expect(api.setGrants).toHaveBeenCalledWith('aged-out-private', { attachments: false, autoFix: true });
    fireEvent.change(screen.getByLabelText('회원 번호'), { target: { value: '12345' } }); fireEvent.click(screen.getByRole('button', { name: '회원 번호로 찾기' }));
    await waitFor(() => expect(api.adminGrants).toHaveBeenCalledWith('resolved-private')); expect(api.resolveAccount).toHaveBeenCalledWith('12345'); expect(screen.getByLabelText('회원 번호')).toHaveValue('');
  });
  it('cannot replace a writer selection with a late numeric lookup', async () => {
    let done!: (value: { ownerKey: string }) => void; api.resolveAccount.mockImplementationOnce(() => new Promise(resolve => { done = resolve; })); render(view());
    fireEvent.change(await screen.findByLabelText('회원 번호'), { target: { value: '12345' } }); fireEvent.click(screen.getByRole('button', { name: '회원 번호로 찾기' }));
    fireEvent.click(screen.getByRole('button', { name: '이 작성자의 권한 관리' })); await waitFor(() => expect(api.adminGrants).toHaveBeenCalledWith('owner-a-private-identifier'));
    await act(async () => done({ ownerKey: 'stale-owner' })); expect(api.adminGrants).not.toHaveBeenCalledWith('stale-owner'); expect(screen.getByRole('region', { name: '계정별 권한' })).toHaveFocus();
  });
  it('ignores previous grant reads and writes after selecting a different writer', async () => {
    let read!: (value: Grants) => void; let write!: (value: Grants) => void;
    api.list.mockResolvedValue([ticket(), ticket('b', 'owner-b')]); api.adminGrants.mockImplementationOnce(() => new Promise(resolve => { read = resolve; }));
    render(view()); await screen.findAllByLabelText('처리 상태');
    fireEvent.click(screen.getAllByRole('button', { name: '이 작성자의 권한 관리' })[0]); fireEvent.click(screen.getAllByRole('button', { name: '이 작성자의 권한 관리' })[1]);
    await waitFor(() => expect(screen.getByLabelText('이미지 첨부 허용')).toBeEnabled()); await act(async () => read({ attachments: true, autoFix: true }));
    expect(screen.getByLabelText('이미지 첨부 허용')).not.toBeChecked(); api.setGrants.mockImplementationOnce(() => new Promise(resolve => { write = resolve; }));
    fireEvent.click(screen.getByRole('button', { name: '계정 권한 저장' })); fireEvent.click(screen.getAllByRole('button', { name: '이 작성자의 권한 관리' })[0]);
    await waitFor(() => expect(screen.getByLabelText('이미지 첨부 허용')).toBeEnabled()); await act(async () => write({ attachments: true, autoFix: true }));
    expect(screen.getByLabelText('이미지 첨부 허용')).not.toBeChecked(); expect(screen.queryByText('계정 권한을 저장했습니다')).not.toBeInTheDocument();
  });
  it('clears private tickets, forms and images when access is revoked during a write', async () => {
    api.list.mockResolvedValue([{ ...ticket(), hasScreenshot: true }]); api.screenshot.mockResolvedValue({ screenshotBase64: '/9j/AA==' });
    api.reply.mockRejectedValue({ response: { status: 403, data: { message: 'secret' } } }); render(view());
    fireEvent.click(await screen.findByRole('button', { name: '첨부 이미지 보기' })); await screen.findByAltText('문의에 첨부한 이미지');
    fireEvent.click(screen.getByRole('button', { name: '답변 공개하기' })); await waitFor(() => expect(screen.queryByText('문의 본문 내용입니다')).not.toBeInTheDocument());
    expect(screen.queryByAltText('문의에 첨부한 이미지')).not.toBeInTheDocument(); expect(screen.queryByLabelText('회원 번호')).not.toBeInTheDocument();
    expect(URL.revokeObjectURL).toHaveBeenCalledWith('blob:private-image'); expect(screen.getByRole('alert')).toHaveTextContent('문의 관리 권한이 없습니다');
  });
  it('clears tickets when the active grants read reports revoked access', async () => {
    api.activeGrants.mockRejectedValue({ response: { status: 403 } }); render(view());
    expect(await screen.findByRole('alert')).toHaveTextContent('문의 관리 권한이 없습니다'); expect(screen.queryByText('문의 본문 내용입니다')).not.toBeInTheDocument();
  });
});
