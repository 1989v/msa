import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import SupportPage from '../SupportPage';
import { normalLimits, normalWriteLimits } from '../writePolicy';
import { supportApi, type Ticket, type Grants } from '../api';

const imageReader = vi.hoisted(() => vi.fn());
vi.mock('../attachment', async importOriginal => ({ ...await importOriginal<typeof import('../attachment')>(), readAttachment: imageReader }));
const auth = vi.hoisted(() => ({ isLoggedIn: true, userId: '1' }));
vi.mock('../../shell/AuthContext', () => ({ useAuthContext: () => auth }));
vi.mock('../../components/GNB', () => ({ default: () => null }));
vi.mock('../../components/Footer', () => ({ default: () => null }));
vi.mock('../../seo/useSeo', () => ({ useSeo: () => {} }));
vi.mock('../api', () => ({ supportApi: { list: vi.fn(), detail: vi.fn(), submit: vi.fn(), reply: vi.fn(), adminGrants: vi.fn(), setGrants: vi.fn(), capabilities: vi.fn(), activeGrants: vi.fn(), resolveAccount: vi.fn(), screenshot: vi.fn() } }));
const api = vi.mocked(supportApi);
const policy = (textEnabled = true) => ({ textEnabled, limits: normalLimits, writeLimits: normalWriteLimits });
const ticket = (id = 'a', ownerKey = 'owner-a'): Ticket => ({ id, ownerKey, submission: { service: 'portal', page: 'home', category: 'BUG', problem: 'NOT_LOADING' }, status: 'OPEN', createdAt: '2026-12-15T00:00:00Z', reply: null, analysis: 'LOW_RISK_SUGGESTION' });
function view(entry: string) {
  return <MemoryRouter initialEntries={[entry]}><Routes><Route path="/support/*" element={<SupportPage />} /><Route path="/support/requests/:id" element={<SupportPage />} /></Routes></MemoryRouter>;
}
beforeEach(() => {
  vi.clearAllMocks();
  auth.isLoggedIn = true;
  auth.userId = '1';
  api.capabilities.mockResolvedValue(policy(false));
  imageReader.mockResolvedValue({ base64: '/9j/AA==', extension: 'jpg', blob: new Blob(['image'], { type: 'image/jpeg' }) });
  URL.createObjectURL = vi.fn(() => 'blob:private-image');
  URL.revokeObjectURL = vi.fn();
  api.list.mockResolvedValue([ticket()]);
  api.detail.mockResolvedValue(ticket());
  api.activeGrants.mockResolvedValue([]);
  api.adminGrants.mockResolvedValue({ attachments: false, autoFix: false });
  api.setGrants.mockResolvedValue({ attachments: false, autoFix: false });
  api.submit.mockResolvedValue(ticket());
});
afterEach(cleanup);

describe('private support', () => {
  it('requires login before fetching or displaying request data', () => {
    auth.isLoggedIn = false;
    render(view('/support/mine'));
    expect(screen.getByRole('link', { name: '로그인하고 문의 확인하기' })).toBeInTheDocument();
    expect(api.list).not.toHaveBeenCalled();
  });
  it('accepts registered choices only, with no free text or attachments and no background reads', async () => {
    render(view('/support?service=constructor&page=https://secret.example'));
    expect(screen.getByLabelText('서비스')).toHaveValue('portal');
    expect(screen.getByLabelText('문의할 화면')).toHaveValue('service');
    await waitFor(() => expect(screen.queryByLabelText('제목')).not.toBeInTheDocument());
    expect(document.querySelector('input[type=file],textarea')).toBeNull();
    expect(api.list).not.toHaveBeenCalled();
    expect(api.adminGrants).not.toHaveBeenCalled();
    fireEvent.change(screen.getByLabelText('서비스'), { target: { value: 'game' } });
    expect(screen.queryByRole('option', { name: 'deep-night' })).not.toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('문의할 화면'), { target: { value: 'game:landslide' } });
    fireEvent.change(screen.getByLabelText('서비스'), { target: { value: 'place' } });
    expect(screen.getByLabelText('문의할 화면')).toHaveValue('service');
    await waitFor(() => expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeEnabled());
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    await screen.findByRole('heading', { name: '문의를 접수했습니다' });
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
  it('permits selection-only submission only after an explicit false capability', async () => {
    render(view('/support'));
    await waitFor(() => expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeEnabled());
    expect(screen.queryByLabelText('제목')).not.toBeInTheDocument();
    expect(screen.queryByLabelText('내용')).not.toBeInTheDocument();
    expect(document.querySelector('input[type=file]')).toBeNull();
  });
  it.each(['failure', 'missing'] as const)('keeps writing available and blocks submission on capability %s', async kind => {
    if (kind === 'failure') api.capabilities.mockRejectedValueOnce(new Error('unavailable'));
    else api.capabilities.mockResolvedValueOnce({});
    api.capabilities.mockResolvedValueOnce(policy());
    render(view('/support'));
    fireEvent.change(screen.getByLabelText('제목'), { target: { value: '계속 작성할 문의 제목' } });
    await screen.findByRole('alert');
    expect(screen.getByLabelText('제목')).toHaveValue('계속 작성할 문의 제목');
    expect(screen.getByLabelText('내용')).toBeEnabled();
    expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeDisabled();
    expect(api.submit).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole('button', { name: '다시 확인하기' }));
    await waitFor(() => expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeEnabled());
    expect(screen.getByLabelText('제목')).toHaveValue('계속 작성할 문의 제목');
  });
  it('submits trimmed Unicode text without persisting a draft or enabling files', async () => {
    api.capabilities.mockResolvedValue(policy());
    const persist = vi.spyOn(Storage.prototype, 'setItem');
    render(view('/support'));
    const title = await screen.findByLabelText('제목');
    const body = screen.getByLabelText('내용');
    expect(title).toBeRequired();
    expect(body).toBeRequired();
    fireEvent.change(title, { target: { value: '  😀😀😀😀😀  ' } });
    fireEvent.change(body, { target: { value: '\n😀😀😀😀😀😀😀😀😀😀  ' } });
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    await screen.findByRole('heading', { name: '문의를 접수했습니다' });
    expect(api.submit).toHaveBeenCalledWith({ service: 'portal', page: 'service', category: 'BUG', problem: 'NOT_LOADING', title: '😀😀😀😀😀', body: '😀😀😀😀😀😀😀😀😀😀' });
    expect(persist).not.toHaveBeenCalled();
    expect(document.querySelector('input[type=file]')).toBeNull();
    persist.mockRestore();
  });
  it.each([
    ['😀'.repeat(4), '내용이 충분히 긴 문의입니다', '제목은'],

    ['제목 다섯 글자', '😀'.repeat(9), '내용은'],

    ['     ', '내용이 충분히 긴 문의입니다', '제목은'],
  ])('validates trimmed code point bounds before sending', async (title, body, error) => {
    api.capabilities.mockResolvedValue(policy());
    render(view('/support'));
    fireEvent.change(await screen.findByLabelText('제목'), { target: { value: title } });
    fireEvent.change(screen.getByLabelText('내용'), { target: { value: body } });
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    expect(await screen.findByRole('alert')).toHaveTextContent(error);
    expect(api.submit).not.toHaveBeenCalled();
  });
  it('accepts exact upper bounds and keeps rejected text editable for correction', async () => {
    api.capabilities.mockResolvedValue(policy());
    api.submit.mockRejectedValueOnce({ response: { status: 400, data: { error: { code: 'SUPPORT_PERSONAL_DATA' } } } });
    render(view('/support'));
    const title = await screen.findByLabelText('제목');
    const body = screen.getByLabelText('내용');
    fireEvent.change(title, { target: { value: '😀'.repeat(80) } });
    fireEvent.change(body, { target: { value: '😀'.repeat(2000) } });
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('연락처나 개인정보');
    expect(body).toHaveValue('😀'.repeat(2000));
    fireEvent.change(body, { target: { value: '개인정보를 지운 문의 내용입니다' } });
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    await screen.findByRole('heading', { name: '문의를 접수했습니다' });
    expect(api.submit).toHaveBeenCalledTimes(2);
  });
  it('clears the previous account draft', async () => {
    api.capabilities.mockResolvedValueOnce(policy()).mockResolvedValueOnce(policy());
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
    const problem = screen.getByLabelText('세부 유형');
    fireEvent.click(screen.getByRole('radio', { name: '광고 문의' }));
    expect(problem).toHaveValue('AD_PLACEMENT');
    expect(screen.queryByRole('option', { name: '화면이 열리지 않음' })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('radio', { name: '제휴 문의' }));
    expect(problem).toHaveValue('OTHER');
    expect(screen.getByRole('option', { name: '협업·제휴 제안' })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('radio', { name: '이용 문의' }));
    expect(problem).toHaveValue('HARD_TO_USE');
    fireEvent.click(screen.getByRole('radio', { name: '개선 제안' }));
    expect(problem).toHaveValue('MISSING_FEATURE');
    fireEvent.click(screen.getByRole('radio', { name: '오류 신고' }));
    expect(problem).toHaveValue('NOT_LOADING');
    await waitFor(() => expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeEnabled());
  });
  it('saves attachment grants independently of autoFix', async () => {
    api.adminGrants.mockResolvedValue({ attachments: true, autoFix: true });
    render(view('/support/admin'));
    await screen.findByText('계정별 권한');
    fireEvent.change(screen.getByLabelText('문의한 계정'), { target: { value: 'owner-a' } });
    await waitFor(() => expect(screen.getByLabelText('자동 수정 검토 허용')).toBeEnabled());
    const attachment = screen.getByLabelText('이미지 첨부 허용');
    expect(attachment).toBeEnabled();
    expect(attachment).toBeChecked();
    fireEvent.click(attachment);
    fireEvent.click(screen.getByRole('button', { name: '계정 권한 저장' }));
    await screen.findByText('계정 권한을 저장했습니다');
    expect(api.setGrants).toHaveBeenCalledWith('owner-a', { attachments: false, autoFix: true });
  });
});

describe('guest drafts and session boundaries', () => {
  it('lets guests write immediately without API calls or draft persistence, and opens a separate login tab', () => {
    auth.isLoggedIn = false;
    const persist = vi.spyOn(Storage.prototype, 'setItem');
    render(view('/support?service=game&page=game:landslide'));
    expect(screen.getAllByRole('radio')).toHaveLength(5);
    fireEvent.change(screen.getByLabelText('제목'), { target: { value: '  😀😀😀😀😀  ' } });
    fireEvent.change(screen.getByLabelText('내용'), { target: { value: '\n😀😀😀😀😀😀😀😀😀😀  ' } });
    expect(screen.getByText('5자 이상 · 5 / 80자')).toBeInTheDocument();
    expect(screen.getByText('10자 이상 · 10 / 2,000자')).toBeInTheDocument();
    expect(screen.getByLabelText('서비스')).toHaveValue('game');
    const login = screen.getByRole('link', { name: '로그인하기' });
    expect(login).toHaveAttribute('target', '_blank');
    expect(login).toHaveAttribute('rel', 'noopener noreferrer');
    expect(login.getAttribute('href')).toContain(encodeURIComponent('/support?login=complete'));
    expect(login.getAttribute('href')).not.toContain('😀');
    expect(screen.getByText(/새 탭에서 로그인한 뒤 이 탭으로/)).toBeInTheDocument();
    fireEvent.submit(document.querySelector('form')!);
    expect(api.submit).not.toHaveBeenCalled();
    expect(api.capabilities).not.toHaveBeenCalled();
    expect(api.list).not.toHaveBeenCalled();
    expect(persist).not.toHaveBeenCalled();
    persist.mockRestore();
  });
  it('keeps a guest draft through the first login and submits only after capability confirmation', async () => {
    auth.isLoggedIn = false;
    let resolve!: (value: { textEnabled: boolean }) => void;
    api.capabilities.mockImplementationOnce(() => new Promise(done => { resolve = done; }));
    const rendered = render(view('/support'));
    fireEvent.change(screen.getByLabelText('제목'), { target: { value: '손님이 작성한 제목' } });
    fireEvent.change(screen.getByLabelText('내용'), { target: { value: '손님이 작성한 문의 내용입니다' } });
    auth.isLoggedIn = true;
    auth.userId = '2';
    rendered.rerender(view('/support'));
    expect(screen.getByLabelText('제목')).toHaveValue('손님이 작성한 제목');
    expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeDisabled();
    expect(api.submit).not.toHaveBeenCalled();
    await act(async () => resolve(policy()));
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    await screen.findByRole('heading', { name: '문의를 접수했습니다' });
    expect(api.submit).toHaveBeenCalledWith(expect.objectContaining({ title: '손님이 작성한 제목', body: '손님이 작성한 문의 내용입니다' }));
  });
  it('clears a signed-in draft on logout and never restores it for another account', async () => {
    api.capabilities.mockResolvedValue(policy());
    const rendered = render(view('/support'));
    fireEvent.change(screen.getByLabelText('제목'), { target: { value: '계정 하나의 비공개 초안' } });
    fireEvent.change(screen.getByLabelText('내용'), { target: { value: '다른 계정에 보이면 안 되는 내용' } });
    auth.isLoggedIn = false;
    rendered.rerender(view('/support'));
    expect(screen.getByLabelText('제목')).toHaveValue('');
    expect(screen.getByLabelText('내용')).toHaveValue('');
    auth.isLoggedIn = true;
    auth.userId = '2';
    rendered.rerender(view('/support'));
    await waitFor(() => expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeEnabled());
    expect(screen.getByLabelText('제목')).toHaveValue('');
  });
  it('clears drafts when leaving the composer for ticket views', async () => {
    api.capabilities.mockResolvedValue(policy());
    render(view('/support'));
    fireEvent.change(screen.getByLabelText('제목'), { target: { value: '이 화면에만 남는 초안' } });
    fireEvent.click(screen.getByRole('link', { name: '내 문의' }));
    await screen.findByRole('link', { name: '문의 상세 보기' });
    fireEvent.click(screen.getByRole('link', { name: '문의하기' }));
    expect(await screen.findByLabelText('제목')).toHaveValue('');
  });
  it('retains in-progress text through capability loading and an explicit selection-only response', async () => {
    let resolve!: (value: { textEnabled: boolean }) => void;
    api.capabilities.mockImplementationOnce(() => new Promise(done => { resolve = done; }));
    render(view('/support'));
    fireEvent.change(screen.getByLabelText('제목'), { target: { value: '접수 확인 중 작성한 제목' } });
    expect(screen.getByLabelText('내용')).toBeEnabled();
    await act(async () => resolve(policy(false)));
    expect(screen.getByLabelText('제목')).toHaveValue('접수 확인 중 작성한 제목');
    expect(screen.getByLabelText('제목')).toHaveAttribute('readonly');
    expect(screen.getByText(/작성한 글은 전송되지 않습니다/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    await screen.findByRole('heading', { name: '문의를 접수했습니다' });
    expect(api.submit).toHaveBeenCalledWith({ service: 'portal', page: 'service', category: 'BUG', problem: 'NOT_LOADING' });
  });
  it('focuses invalid fields and announces live Unicode upper bounds', async () => {
    api.capabilities.mockResolvedValue(policy());
    render(view('/support'));
    await waitFor(() => expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeEnabled());
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    expect(screen.getByLabelText('제목')).toHaveFocus();
    expect(screen.getByLabelText('제목')).toHaveAttribute('aria-invalid', 'true');
    fireEvent.change(screen.getByLabelText('제목'), { target: { value: '다섯 글자 이상 제목' } });
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    expect(screen.getByLabelText('내용')).toHaveFocus();
    fireEvent.change(screen.getByLabelText('내용'), { target: { value: '😀'.repeat(5001) } });
    expect(screen.getByText('10자 이상 · 2,000 / 2,000자')).toBeInTheDocument();
    expect(screen.getByLabelText('내용')).toHaveValue('😀'.repeat(2000));
    expect(api.submit).not.toHaveBeenCalled();
  });
  it('updates writing hints with category radios without losing typed text', () => {
    auth.isLoggedIn = false;
    render(view('/support'));
    fireEvent.change(screen.getByLabelText('제목'), { target: { value: '작성한 제목 유지' } });
    fireEvent.click(screen.getByRole('radio', { name: '광고 문의' }));
    expect(screen.getByRole('radio', { name: '광고 문의' })).toBeChecked();
    expect(screen.getByLabelText('제목')).toHaveValue('작성한 제목 유지');
    expect(screen.getByLabelText('제목')).toHaveAttribute('placeholder', '어떤 광고를 생각하고 계신가요?');
    expect(screen.getByLabelText('세부 유형')).toHaveValue('AD_PLACEMENT');
  });
  it('uses known game titles while retaining registered game keys', () => {
    auth.isLoggedIn = false;
    render(view('/support?service=game&page=game:bankshot-poc'));
    expect(screen.getByRole('option', { name: '뱅크샷' })).toHaveValue('game:bankshot-poc');
  });
  it('tells the newly logged-in tab to return to the tab containing the draft', async () => {
    api.capabilities.mockResolvedValue(policy());
    render(view('/support?login=complete'));
    expect(screen.getByText('로그인했습니다. 문의를 쓰던 탭으로 돌아가 접수해 주세요.')).toBeInTheDocument();
    await waitFor(() => expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeEnabled());
  });
});

describe('category and account writing policy', () => {
  const elevated = (writeLimits = { minute: 3, hour: 10, day: 30 }) => ({
    textEnabled: true,
    limits: {
      BUG: { titleMax: 80, bodyMax: 5000 }, IMPROVEMENT: { titleMax: 80, bodyMax: 5000 },
      USAGE: { titleMax: 80, bodyMax: 3000 }, ADVERTISING: { titleMax: 100, bodyMax: 3000 }, PARTNERSHIP: { titleMax: 100, bodyMax: 3000 },
    }, writeLimits,
  });
  it('uses conservative normal limits for guests and never asks the API for elevated rights', () => {
    auth.isLoggedIn = false;
    render(view('/support'));
    fireEvent.change(screen.getByLabelText('제목'), { target: { value: '😀'.repeat(100) } });
    expect(screen.getByLabelText('제목')).toHaveValue('😀'.repeat(80));
    fireEvent.change(screen.getByLabelText('내용'), { target: { value: '가'.repeat(2001) } });
    expect(screen.getByLabelText('내용')).toHaveValue('가'.repeat(2000));
    expect(screen.getByText(/접수 한도: 1분 1건 · 1시간 3건 · 하루 5건/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('radio', { name: '광고 문의' }));
    fireEvent.change(screen.getByLabelText('제목'), { target: { value: '😀'.repeat(101) } });
    expect(screen.getByLabelText('제목')).toHaveValue('😀'.repeat(100));
    expect(api.capabilities).not.toHaveBeenCalled();
  });
  it('preserves excessive text on category switch and permits only shrinking edits until valid', async () => {
    api.capabilities.mockResolvedValue(policy());
    render(view('/support'));
    await waitFor(() => expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeEnabled());
    fireEvent.change(screen.getByLabelText('제목'), { target: { value: '문의 제목 다섯 글자' } });
    fireEvent.change(screen.getByLabelText('내용'), { target: { value: '가'.repeat(1500) } });
    fireEvent.click(screen.getByRole('radio', { name: '이용 문의' }));
    expect(screen.getByLabelText('내용')).toHaveValue('가'.repeat(1500));
    expect(screen.getByText('10자 이상 · 1,500 / 1,000자')).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('내용'), { target: { value: '가'.repeat(1501) } });
    expect(screen.getByLabelText('내용')).toHaveValue('가'.repeat(1500));
    fireEvent.change(screen.getByLabelText('내용'), { target: { value: '가'.repeat(1200) } });
    expect(screen.getByLabelText('내용')).toHaveValue('가'.repeat(1200));
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    expect(api.submit).not.toHaveBeenCalled();
    expect(screen.getByLabelText('내용')).toHaveFocus();
    fireEvent.change(screen.getByLabelText('내용'), { target: { value: '가'.repeat(1000) } });
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    await screen.findByRole('heading', { name: '문의를 접수했습니다' });
    expect(api.submit).toHaveBeenCalledWith(expect.objectContaining({ category: 'USAGE', problem: 'HARD_TO_USE', body: '가'.repeat(1000) }));
  });
  it('takes elevated/admin limits only from the server and retains text if focus refresh lowers them', async () => {
    api.capabilities.mockResolvedValueOnce(elevated({ minute: 5, hour: 20, day: 50 })).mockResolvedValueOnce(policy());
    render(view('/support'));
    await screen.findByText('접수 한도: 1분 5건 · 1시간 20건 · 하루 50건');
    fireEvent.change(screen.getByLabelText('내용'), { target: { value: '가'.repeat(4000) } });
    fireEvent.change(screen.getByLabelText('제목'), { target: { value: '문의 제목입니다' } });
    fireEvent.click(screen.getByRole('radio', { name: '제휴 문의' }));
    expect(screen.getByText('10자 이상 · 4,000 / 3,000자')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('radio', { name: '오류 신고' }));
    fireEvent.focus(window);
    await screen.findByText('접수 한도: 1분 1건 · 1시간 3건 · 하루 5건');
    expect(screen.getByLabelText('내용')).toHaveValue('가'.repeat(4000));
    expect(screen.getByText('10자 이상 · 4,000 / 2,000자')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    expect(api.submit).not.toHaveBeenCalled();
  });
  it('does not split emoji pasted into either field or interrupt Korean IME before composition ends', () => {
    auth.isLoggedIn = false;
    render(view('/support'));
    const title = screen.getByLabelText('제목');
    fireEvent.change(title, { target: { value: '가'.repeat(79) } });
    fireEvent.change(title, { target: { value: '가'.repeat(79) + '👍🏽' } });
    expect(title).toHaveValue('가'.repeat(79));
    fireEvent.compositionStart(title);
    fireEvent.change(title, { target: { value: '가'.repeat(79) + '한글' } });
    fireEvent.compositionEnd(title);
    expect(title).toHaveValue('가'.repeat(79) + '한');
    const body = screen.getByLabelText('내용');
    fireEvent.change(body, { target: { value: '가'.repeat(1999) + '🇰🇷' } });
    expect(body).toHaveValue('가'.repeat(1999));
  });
  it('keeps the draft and disables resubmission until Retry-After expires for spam suspension', async () => {
    api.capabilities.mockResolvedValue(policy());
    api.submit.mockRejectedValueOnce({ response: { status: 429, headers: { 'retry-after': '1' }, data: { error: { code: 'SUPPORT_WRITE_SUSPENDED', message: 'private diagnostic' } } } });
    render(view('/support'));
    await waitFor(() => expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeEnabled());
    fireEvent.change(screen.getByLabelText('제목'), { target: { value: '보존할 문의 제목' } });
    fireEvent.change(screen.getByLabelText('내용'), { target: { value: '보존할 문의의 본문 내용입니다' } });
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('반복된 접수로 문의 작성이 잠시 제한');
    expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeDisabled();
    expect(screen.getByLabelText('내용')).toHaveValue('보존할 문의의 본문 내용입니다');
    expect(screen.queryByText('private diagnostic')).not.toBeInTheDocument();
    await waitFor(() => expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeEnabled(), { timeout: 2200 });
  });
  it('announces 90-day deletion for closed cases and before an admin saves closure', async () => {
    api.reply.mockResolvedValue({ ...ticket(), status: 'CLOSED' });
    render(view('/support/admin'));
    await screen.findByLabelText('처리 상태');
    fireEvent.change(screen.getByLabelText('처리 상태'), { target: { value: 'CLOSED' } });
    expect(screen.getByText('종료된 문의와 답변은 종료일로부터 90일 뒤 삭제됩니다.')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: '답변 공개하기' }));
    await screen.findByText('종료된 문의는 종료일로부터 90일 뒤 삭제됩니다.');
  });
});


describe('image attachments and account management', () => {
  async function compose() {
    api.capabilities.mockResolvedValue({ ...policy(), attachments: true });
    render(view('/support'));
    await screen.findByLabelText('이미지 첨부');
    fireEvent.change(screen.getByLabelText('제목'), { target: { value: '이미지 첨부 문의 제목' } });
    fireEvent.change(screen.getByLabelText('내용'), { target: { value: '이미지 첨부 문의의 본문 내용입니다' } });
  }
  function choose(name = 'private.jpg') {
    fireEvent.change(screen.getByLabelText('이미지 첨부'), { target: { files: [new File(['image'], name, { type: 'image/jpeg' })] } });
  }
  it('requires acknowledgment and sends original bytes without names or persistence', async () => {
    const persist = vi.spyOn(Storage.prototype, 'setItem');
    await compose(); choose();
    await screen.findByAltText('첨부할 이미지 미리보기');
    expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeDisabled();
    fireEvent.click(screen.getByLabelText('이미지에 보이는 이름, 연락처 등 개인정보를 지웠습니다'));
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    await screen.findByRole('heading', { name: '문의를 접수했습니다' });
    expect(api.submit).toHaveBeenCalledWith(expect.objectContaining({ screenshotBase64: '/9j/AA==', screenshotExtension: 'jpg' }));
    expect(JSON.stringify(api.submit.mock.calls)).not.toContain('private.jpg');
    expect(persist).not.toHaveBeenCalled(); persist.mockRestore();
    expect(URL.revokeObjectURL).toHaveBeenCalledWith('blob:private-image');
  });
  it('ignores stale file reads, keeps the draft on rejection and permits removal', async () => {
    await compose();
    let old!: (value: unknown) => void;
    imageReader.mockImplementationOnce(() => new Promise(resolve => { old = resolve; }));
    choose('old.jpg'); choose('new.jpg');
    await screen.findByAltText('첨부할 이미지 미리보기');
    fireEvent.click(screen.getByRole('button', { name: '첨부 삭제' }));
    await act(async () => old({ base64: 'old', extension: 'jpg', blob: new Blob(['old']) }));
    expect(screen.queryByAltText('첨부할 이미지 미리보기')).not.toBeInTheDocument();
    imageReader.mockRejectedValueOnce(new Error('invalid'));
    choose('disguised.jpg');
    expect(await screen.findByRole('alert')).toHaveTextContent('JPEG');
    expect(screen.getByLabelText('내용')).toHaveValue('이미지 첨부 문의의 본문 내용입니다');
  });
  it('blocks a revoked attachment and keeps it removable while preserving text', async () => {
    await compose(); choose();
    await screen.findByAltText('첨부할 이미지 미리보기');
    fireEvent.click(screen.getByLabelText('이미지에 보이는 이름, 연락처 등 개인정보를 지웠습니다'));
    api.capabilities.mockResolvedValue({ ...policy(), attachments: false });
    fireEvent.focus(window);
    await screen.findByText(/현재 첨부할 수 없습니다/);
    expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: '첨부 삭제' }));
    expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeEnabled();
    expect(screen.getByLabelText('내용')).toHaveValue('이미지 첨부 문의의 본문 내용입니다');
  });
  it('retains drafts and refreshes settings after a submission 403', async () => {
    await compose();
    api.submit.mockRejectedValueOnce({ response: { status: 403 } });
    fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('접수 권한이 바뀌었습니다');
    await waitFor(() => expect(api.capabilities).toHaveBeenCalledTimes(2));
    expect(screen.getByLabelText('내용')).toHaveValue('이미지 첨부 문의의 본문 내용입니다');
  });
  it.each(['/support/requests/a', '/support/admin'])('loads a screenshot only on demand at %s', async route => {
    api.list.mockResolvedValue([{ ...ticket(), hasScreenshot: true }]);
    api.detail.mockResolvedValue({ ...ticket(), hasScreenshot: true });
    api.screenshot.mockResolvedValue({ screenshotBase64: '/9j/AA==' });
    render(view(route));
    const button = await screen.findByRole('button', { name: '첨부 이미지 보기' });
    expect(api.screenshot).not.toHaveBeenCalled();
    fireEvent.click(button);
    await screen.findByAltText('문의에 첨부한 이미지');
    expect(api.screenshot).toHaveBeenCalledWith('a', route.endsWith('admin'));
    expect(screen.getByRole('link', { name: '이미지 내려받기' })).toHaveAttribute('download', 'support-screenshot.jpg');
  });
  it('lists grants without a ticket and resolves numeric member IDs without persisting them', async () => {
    api.list.mockResolvedValue([]);
    api.activeGrants.mockResolvedValue([{ ownerKey: 'aged-out', attachments: true, autoFix: false }]);
    api.resolveAccount.mockResolvedValue({ ownerKey: 'resolved' });
    render(view('/support/admin'));
    fireEvent.click(await screen.findByRole('button', { name: '작성자 aged-out 권한 관리' }));
    await waitFor(() => expect(api.adminGrants).toHaveBeenCalledWith('aged-out'));
    fireEvent.change(screen.getByLabelText('회원 번호'), { target: { value: '12345' } });
    fireEvent.click(screen.getByRole('button', { name: '회원 번호로 찾기' }));
    await waitFor(() => expect(api.adminGrants).toHaveBeenCalledWith('resolved'));
    expect(api.resolveAccount).toHaveBeenCalledWith('12345');
    expect(screen.getByLabelText('회원 번호')).toHaveValue('');
  });
});


it('a late numeric lookup cannot replace the author selected from a ticket', async () => {
  let resolve!: (value: { ownerKey: string }) => void;
  api.resolveAccount.mockImplementationOnce(() => new Promise(done => { resolve = done; }));
  api.list.mockResolvedValue([{ ...ticket(), title: '선택할 문의 제목' }]);
  render(view('/support/admin'));
  fireEvent.change(await screen.findByLabelText('회원 번호'), { target: { value: '12345' } });
  fireEvent.click(screen.getByRole('button', { name: '회원 번호로 찾기' }));
  fireEvent.click(screen.getByRole('button', { name: '이 작성자의 권한 관리' }));
  await waitFor(() => expect(api.adminGrants).toHaveBeenCalledWith('owner-a'));
  await act(async () => resolve({ ownerKey: 'stale-owner' }));
  expect(api.adminGrants).not.toHaveBeenCalledWith('stale-owner');
  expect(screen.getByLabelText('문의한 계정')).toHaveValue('owner-a');
  expect(screen.getByRole('region', { name: '계정별 권한' })).toHaveFocus();
});

it('does not accept a pending image after access is revoked', async () => {
  let resolve!: (value: unknown) => void;
  imageReader.mockImplementationOnce(() => new Promise(done => { resolve = done; }));
  api.capabilities.mockResolvedValue({ ...policy(), attachments: true });
  render(view('/support'));
  fireEvent.change(await screen.findByLabelText('이미지 첨부'), { target: { files: [new File(['image'], 'test.jpg')] } });
  api.capabilities.mockResolvedValue({ ...policy(), attachments: false });
  fireEvent.focus(window);
  await screen.findByText(/이미지 첨부는 허용된 계정만/);
  await act(async () => resolve({ base64: '/9j/AA==', extension: 'jpg', blob: new Blob(['image']) }));
  expect(screen.queryByAltText('첨부할 이미지 미리보기')).not.toBeInTheDocument();
});


it('clears the previous image when a replacement is rejected', async () => {
  api.capabilities.mockResolvedValue({ ...policy(), attachments: true });
  render(view('/support'));
  const input = await screen.findByLabelText('이미지 첨부');
  fireEvent.change(input, { target: { files: [new File(['image'], 'first.jpg')] } });
  await screen.findByAltText('첨부할 이미지 미리보기');
  fireEvent.click(screen.getByLabelText('이미지에 보이는 이름, 연락처 등 개인정보를 지웠습니다'));
  imageReader.mockRejectedValueOnce(new Error('invalid'));
  fireEvent.change(input, { target: { files: [new File(['bad'], 'invalid.txt')] } });
  await screen.findByRole('alert');
  expect(screen.queryByAltText('첨부할 이미지 미리보기')).not.toBeInTheDocument();
  expect(screen.queryByLabelText('이미지에 보이는 이름, 연락처 등 개인정보를 지웠습니다')).not.toBeInTheDocument();
});

it('gives removable image retry guidance on SUPPORT_INVALID and preserves the draft', async () => {
  api.capabilities.mockResolvedValue({ ...policy(), attachments: true });
  api.submit.mockRejectedValueOnce({ response: { status: 400, data: { error: { code: 'SUPPORT_INVALID' } } } });
  render(view('/support'));
  fireEvent.change(await screen.findByLabelText('이미지 첨부'), { target: { files: [new File(['image'], 'first.jpg')] } });
  await screen.findByAltText('첨부할 이미지 미리보기');
  fireEvent.change(screen.getByLabelText('제목'), { target: { value: '보존할 문의 제목입니다' } });
  fireEvent.change(screen.getByLabelText('내용'), { target: { value: '보존할 문의 본문 내용입니다' } });
  fireEvent.click(screen.getByLabelText('이미지에 보이는 이름, 연락처 등 개인정보를 지웠습니다'));
  fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
  expect(await screen.findByRole('alert')).toHaveTextContent('이미지의 형식과 첨부 권한');
  expect(screen.getByLabelText('내용')).toHaveValue('보존할 문의 본문 내용입니다');
  fireEvent.click(screen.getByRole('button', { name: '첨부 삭제' }));
  await waitFor(() => expect(screen.getByRole('button', { name: '문의 접수하기' })).toBeEnabled());
  fireEvent.click(screen.getByRole('button', { name: '문의 접수하기' }));
  await screen.findByRole('heading', { name: '문의를 접수했습니다' });
  expect(api.submit.mock.calls[1][0]).not.toHaveProperty('screenshotBase64');
});
