import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import SupportPage from '../SupportPage';
import { supportApi, type Ticket, type Grants } from '../api';

const auth = vi.hoisted(() => ({ isLoggedIn: true, userId: '1' }));
vi.mock('../../shell/AuthContext', () => ({ useAuthContext: () => auth }));
vi.mock('../../components/GNB', () => ({ default: () => null }));
vi.mock('../../components/Footer', () => ({ default: () => null }));
vi.mock('../../seo/useSeo', () => ({ useSeo: () => {} }));
vi.mock('../api', () => ({ supportApi: { list: vi.fn(), detail: vi.fn(), submit: vi.fn(), reply: vi.fn(), adminGrants: vi.fn(), setGrants: vi.fn(), capabilities: vi.fn() } }));
const api = vi.mocked(supportApi);
const ticket = (id = 'a', ownerKey = 'owner-a'): Ticket => ({ id, ownerKey, submission: { service: 'portal', page: 'home', category: 'BUG', problem: 'NOT_LOADING' }, status: 'OPEN', createdAt: '2026-12-15T00:00:00Z', reply: null, analysis: 'LOW_RISK_SUGGESTION' });
function view(entry: string) {
  return <MemoryRouter initialEntries={[entry]}><Routes><Route path="/support/*" element={<SupportPage />} /><Route path="/support/requests/:id" element={<SupportPage />} /></Routes></MemoryRouter>;
}
beforeEach(() => {
  vi.clearAllMocks();
  auth.isLoggedIn = true;
  auth.userId = '1';
  api.capabilities.mockResolvedValue({ textEnabled: false });
  api.list.mockResolvedValue([ticket()]);
  api.detail.mockResolvedValue(ticket());
  api.adminGrants.mockResolvedValue({ attachments: false, autoFix: false });
  api.setGrants.mockResolvedValue({ attachments: false, autoFix: false });
  api.submit.mockResolvedValue(ticket());
});
afterEach(cleanup);

describe('private support', () => {
  it('requires login before fetching or displaying request data', () => {
    auth.isLoggedIn = false;
    render(view('/support/mine'));
    expect(screen.getByRole('link', { name: '로그인하고 문의하기' })).toBeInTheDocument();
    expect(api.list).not.toHaveBeenCalled();
  });
  it('accepts registered choices only, with no free text or attachments and no background reads', async () => {
    render(view('/support?service=constructor&page=https://secret.example'));
    expect(screen.getByLabelText('서비스')).toHaveValue('portal');
    expect(screen.getByLabelText('문의할 화면')).toHaveValue('service');
    expect(document.querySelector('input,textarea')).toBeNull();
    expect(api.list).not.toHaveBeenCalled();
    expect(api.adminGrants).not.toHaveBeenCalled();
    fireEvent.change(screen.getByLabelText('서비스'), { target: { value: 'game' } });
    expect(screen.queryByRole('option', { name: 'deep-night' })).not.toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('문의할 화면'), { target: { value: 'game:landslide' } });
    fireEvent.change(screen.getByLabelText('서비스'), { target: { value: 'place' } });
    expect(screen.getByLabelText('문의할 화면')).toHaveValue('service');
    await waitFor(() => expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeEnabled());
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    await screen.findByText('문의를 접수했습니다. 내 문의에서 답변을 확인할 수 있습니다.');
    expect(api.submit).toHaveBeenCalledWith({ service: 'place', page: 'service', category: 'BUG', problem: 'NOT_LOADING' });
    expect(api.submit).toHaveBeenCalledTimes(1);
  });
  it('never renders internal analysis on the owner route even if a server response includes it', async () => {
    render(view('/support/mine'));
    await screen.findByRole('link', { name: '문의 상세 보기' });
    expect(screen.queryByText(/운영자 검토|개선 제안 검토 필요/)).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: '답변 공개하기' })).not.toBeInTheDocument();
  });
  it('clears the old account immediately and ignores its late response', async () => {
    let resolveOld!: (tickets: Ticket[]) => void;
    api.list.mockImplementationOnce(() => new Promise(resolve => { resolveOld = resolve; })).mockResolvedValueOnce([{ ...ticket('new'), reply: 'PLANNED' }]);
    const rendered = render(view('/support/mine'));
    auth.userId = '2';
    rendered.rerender(view('/support/mine'));
    await screen.findByText('답변: 개선할 예정입니다');
    await act(async () => resolveOld([{ ...ticket('old'), reply: 'RESOLVED' }]));
    expect(screen.queryByText('답변: 수정했습니다')).not.toBeInTheDocument();
    expect(screen.getByRole('link', { name: '문의 상세 보기' })).toHaveAttribute('href', '/support/requests/new');
  });
  it('loads grants only for the selected account and resets state while switching', async () => {
    api.list.mockResolvedValue([ticket(), ticket('b'), ticket('c', 'owner-c')]);
    render(view('/support/admin'));
    await screen.findByText('계정별 권한');
    expect(api.adminGrants).not.toHaveBeenCalled();
    api.adminGrants.mockResolvedValueOnce({ attachments: true, autoFix: true });
    fireEvent.change(screen.getByLabelText('문의한 계정'), { target: { value: 'owner-a' } });
    await waitFor(() => expect(screen.getByLabelText('자동 수정 검토 허용')).toBeChecked());
    expect(api.adminGrants).toHaveBeenCalledTimes(1);
    let resolveNext!: (grants: Grants) => void;
    api.adminGrants.mockImplementationOnce(() => new Promise(resolve => { resolveNext = resolve; }));
    fireEvent.change(screen.getByLabelText('문의한 계정'), { target: { value: 'owner-c' } });
    expect(screen.getByLabelText('자동 수정 검토 허용')).not.toBeChecked();
    expect(screen.getByLabelText('자동 수정 검토 허용')).toBeDisabled();
    await act(async () => resolveNext({ attachments: false, autoFix: false }));
    expect(screen.getByLabelText('자동 수정 검토 허용')).toBeEnabled();
    expect(api.adminGrants).toHaveBeenCalledTimes(2);
    expect(document.querySelector('textarea,input[type=file]')).toBeNull();
  });
  it('clears admin analysis and grant forms immediately when the account changes and access is denied', async () => {
    const rendered = render(view('/support/admin'));
    await screen.findByText('운영자 검토: 개선 제안 검토 필요');
    auth.userId = '2';
    api.list.mockRejectedValueOnce({ response: { status: 403 } });
    rendered.rerender(view('/support/admin'));
    expect(screen.queryByText('운영자 검토: 개선 제안 검토 필요')).not.toBeInTheDocument();
    await screen.findByRole('alert');
    expect(screen.queryByLabelText('문의한 계정')).not.toBeInTheDocument();
  });
  it('uses the existing reply as the editing default and shows only the saved server result', async () => {
    api.list.mockResolvedValue([{ ...ticket(), reply: 'PLANNED', status: 'REVIEWED' }]);
    api.reply.mockResolvedValue({ ...ticket(), reply: 'INVESTIGATING', status: 'ANSWERED' });
    render(view('/support/admin'));
    await screen.findByText('답변: 개선할 예정입니다');
    expect(screen.getByLabelText('회원에게 보일 답변')).toHaveValue('PLANNED');
    fireEvent.click(screen.getByRole('button', { name: '답변 공개하기' }));
    await screen.findByText('답변: 원인을 확인하고 있습니다');
    expect(api.reply).toHaveBeenCalledWith('a', 'PLANNED', 'REVIEWED');
    expect(screen.getByLabelText('회원에게 보일 답변')).toHaveValue('INVESTIGATING');
  });
  it('shows generic missing-detail errors and permits an explicit retry', async () => {
    api.detail.mockRejectedValueOnce({ response: { status: 404 } });
    render(view('/support/requests/unknown'));
    await screen.findByText('문의를 찾을 수 없습니다');
    expect(screen.queryByText(/운영자 검토/)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: '다시 불러오기' }));
    await screen.findByText('아직 답변이 없습니다.');
    expect(api.detail).toHaveBeenCalledTimes(2);
  });
});


describe('checked text capability', () => {
  it.each([{}, { textEnabled: false }])('keeps text unavailable unless explicitly enabled: %j', async capability => {
    api.capabilities.mockResolvedValue(capability);
    render(view('/support'));
    await waitFor(() => expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeEnabled());
    expect(screen.queryByLabelText('제목')).not.toBeInTheDocument();
    expect(screen.queryByLabelText('내용')).not.toBeInTheDocument();
    expect(document.querySelector('input[type=file]')).toBeNull();
  });
  it('keeps text unavailable when the capability endpoint fails', async () => {
    api.capabilities.mockRejectedValue(new Error('unavailable'));
    render(view('/support'));
    await waitFor(() => expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeEnabled());
    expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
  });
  it('submits trimmed Unicode text without persisting a draft or enabling files', async () => {
    api.capabilities.mockResolvedValue({ textEnabled: true });
    const persist = vi.spyOn(Storage.prototype, 'setItem');
    render(view('/support'));
    const title = await screen.findByLabelText('제목');
    const body = screen.getByLabelText('내용');
    expect(title).toBeRequired();
    expect(body).toBeRequired();
    fireEvent.change(title, { target: { value: '  😀😀😀😀😀  ' } });
    fireEvent.change(body, { target: { value: '\n😀😀😀😀😀😀😀😀😀😀  ' } });
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    await screen.findByText('문의를 접수했습니다. 내 문의에서 답변을 확인할 수 있습니다.');
    expect(api.submit).toHaveBeenCalledWith({ service: 'portal', page: 'service', category: 'BUG', problem: 'NOT_LOADING', title: '😀😀😀😀😀', body: '😀😀😀😀😀😀😀😀😀😀' });
    expect(persist).not.toHaveBeenCalled();
    expect(document.querySelector('input[type=file]')).toBeNull();
    persist.mockRestore();
  });
  it.each([
    ['😀'.repeat(4), '내용이 충분히 긴 문의입니다', '제목은'],
    ['가'.repeat(101), '내용이 충분히 긴 문의입니다', '제목은'],
    ['제목 다섯 글자', '😀'.repeat(9), '내용은'],
    ['제목 다섯 글자', '가'.repeat(5001), '내용은'],
    ['     ', '내용이 충분히 긴 문의입니다', '제목은'],
  ])('validates trimmed code point bounds before sending', async (title, body, error) => {
    api.capabilities.mockResolvedValue({ textEnabled: true });
    render(view('/support'));
    fireEvent.change(await screen.findByLabelText('제목'), { target: { value: title } });
    fireEvent.change(screen.getByLabelText('내용'), { target: { value: body } });
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    expect(await screen.findByRole('alert')).toHaveTextContent(error);
    expect(api.submit).not.toHaveBeenCalled();
  });
  it('accepts exact upper bounds and keeps rejected text editable for correction', async () => {
    api.capabilities.mockResolvedValue({ textEnabled: true });
    api.submit.mockRejectedValueOnce({ response: { status: 400, data: { error: { code: 'SUPPORT_PERSONAL_DATA' } } } });
    render(view('/support'));
    const title = await screen.findByLabelText('제목');
    const body = screen.getByLabelText('내용');
    fireEvent.change(title, { target: { value: '😀'.repeat(100) } });
    fireEvent.change(body, { target: { value: '😀'.repeat(5000) } });
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('연락처나 개인정보');
    expect(body).toHaveValue('😀'.repeat(5000));
    fireEvent.change(body, { target: { value: '개인정보를 지운 문의 내용입니다' } });
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    await screen.findByText('문의를 접수했습니다. 내 문의에서 답변을 확인할 수 있습니다.');
    expect(api.submit).toHaveBeenCalledTimes(2);
  });
  it('clears the previous account draft', async () => {
    api.capabilities.mockResolvedValueOnce({ textEnabled: true }).mockResolvedValueOnce({ textEnabled: true });
    const rendered = render(view('/support'));
    fireEvent.change(await screen.findByLabelText('제목'), { target: { value: '이전 계정 문의 제목' } });
    auth.userId = '2';
    rendered.rerender(view('/support'));
    expect(await screen.findByLabelText('제목')).toHaveValue('');
    expect(screen.getByLabelText('내용')).toHaveValue('');
  });
  it('shows titles on lists and renders text safely on detail and admin routes', async () => {
    const title = '<img src=x onerror=alert(1)>';
    const body = '<script>alert(2)</script> 문의 내용';
    api.list.mockResolvedValue([{ ...ticket(), title, body }]);
    const list = render(view('/support/mine'));
    await screen.findByRole('heading', { name: title });
    expect(screen.queryByText(body)).not.toBeInTheDocument();
    expect(document.querySelector('img,script')).toBeNull();
    list.unmount();
    api.detail.mockResolvedValue({ ...ticket(), title, body });
    const detail = render(view('/support/requests/a'));
    await screen.findByText(body);
    expect(document.querySelector('img,script')).toBeNull();
    detail.unmount();
    render(view('/support/admin'));
    await screen.findByText(body);
    expect(document.querySelector('img,script')).toBeNull();
  });
  it('offers relevant topic defaults for advertising, partnership and other categories', async () => {
    render(view('/support'));
    const category = screen.getByLabelText('문의 종류');
    const problem = screen.getByLabelText('문의 내용');
    fireEvent.change(category, { target: { value: 'ADVERTISING' } });
    expect(problem).toHaveValue('AD_PLACEMENT');
    expect(screen.queryByRole('option', { name: '화면이 열리지 않음' })).not.toBeInTheDocument();
    fireEvent.change(category, { target: { value: 'PARTNERSHIP' } });
    expect(problem).toHaveValue('OTHER');
    expect(screen.getByRole('option', { name: '협업·제휴 제안' })).toBeInTheDocument();
    fireEvent.change(category, { target: { value: 'USAGE' } });
    expect(problem).toHaveValue('HARD_TO_USE');
    fireEvent.change(category, { target: { value: 'IMPROVEMENT' } });
    expect(problem).toHaveValue('MISSING_FEATURE');
    fireEvent.change(category, { target: { value: 'BUG' } });
    expect(problem).toHaveValue('NOT_LOADING');
    await waitFor(() => expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeEnabled());
  });
  it('never enables attachment grants and always writes attachments false', async () => {
    api.adminGrants.mockResolvedValue({ attachments: true, autoFix: true });
    render(view('/support/admin'));
    await screen.findByText('계정별 권한');
    fireEvent.change(screen.getByLabelText('문의한 계정'), { target: { value: 'owner-a' } });
    await waitFor(() => expect(screen.getByLabelText('자동 수정 검토 허용')).toBeEnabled());
    const attachment = screen.getByLabelText('파일 첨부 허용 (지원하지 않음)');
    expect(attachment).toBeDisabled();
    expect(attachment).not.toBeChecked();
    fireEvent.click(screen.getByRole('button', { name: '계정 권한 저장' }));
    await screen.findByText('계정 권한을 저장했습니다');
    expect(api.setGrants).toHaveBeenCalledWith('owner-a', { attachments: false, autoFix: true });
  });
});
