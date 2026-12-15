import { useEffect, useState, type FormEvent } from 'react';
import { Link, useLocation, useParams } from 'react-router-dom';
import GNB from '../components/GNB';
import Footer from '../components/Footer';
import { useAuthContext } from '../shell/AuthContext';
import { buildLoginHref } from '../auth/auth';
import { useSeo } from '../seo/useSeo';
import { supportApi, type Ticket, type Grants, type Submission } from './api';
import { services, pages, categories, problems, gamePages, replies, statuses, analyses, safeSupportTarget, problemsForCategory } from './targets';
import './support.css';

function message(error: unknown): string {
  const response = (error as { response?: { status?: number; data?: { error?: { code?: string } } } })?.response;
  const status = response?.status;
  if (status === 400 && response?.data?.error?.code === 'SUPPORT_PERSONAL_DATA') return '연락처나 개인정보가 포함되어 있습니다. 해당 내용을 지우고 다시 접수해 주세요';
  if (status === 429) return '요청 한도를 넘었습니다. 잠시 후 다시 시도해 주세요';
  if (status === 401) return '다시 로그인해 주세요';
  if (status === 403) return '이 화면을 볼 권한이 없습니다';
  if (status === 404) return '문의를 찾을 수 없습니다';
  if (status === 400) return '선택한 항목을 확인해 주세요';
  return '요청을 처리하지 못했습니다. 잠시 후 다시 시도해 주세요';
}
function label(values: Record<string, string>, key: string, fallback = '확인 필요') {
  return Object.hasOwn(values, key) ? values[key] : fallback;
}

export default function SupportPage() {
  const auth = useAuthContext();
  const { pathname, search } = useLocation();
  useSeo({ title: '문의 | 1989V', noindex: true });
  return <>
    <GNB />
    <main className="support-page">
      <h1>{pathname === '/support/admin' ? '문의 관리' : '문의'}</h1>
      <p>문의와 답변은 작성자와 운영자만 볼 수 있습니다.</p>
      {auth.isLoggedIn && auth.userId
        ? <SupportWorkspace key={`${auth.userId}:${pathname}:${search}`} />
        : <a className="support-primary" href={buildLoginHref()}>로그인하고 문의하기</a>}
    </main>
    <Footer />
  </>;
}

function SupportWorkspace() {
  const { pathname, search } = useLocation();
  const { id } = useParams();
  const admin = pathname === '/support/admin';
  const composing = pathname === '/support';
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(!composing);
  const [revision, setRevision] = useState(0);
  useEffect(() => {
    if (composing) return;
    let active = true;
    const request = id ? supportApi.detail(id).then(ticket => [ticket]) : supportApi.list(admin);
    request.then(items => { if (active) setTickets(items); })
      .catch(error => { if (active) setError(message(error)); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [id, admin, composing, revision]);

  function retry() {
    setTickets([]);
    setError('');
    setLoading(true);
    setRevision(value => value + 1);
  }
  return <>
    <nav className="support-nav" aria-label="문의 메뉴">
      <Link to="/support" aria-current={composing ? 'page' : undefined}>문의하기</Link>
      <Link to="/support/mine" aria-current={pathname === '/support/mine' ? 'page' : undefined}>내 문의</Link>
    </nav>
    {composing ? <SubmissionForm search={search} /> : <>
      {error && <><p role="alert">{error}</p><button onClick={retry}>다시 불러오기</button></>}
      {loading ? <p role="status">문의 내용을 불러오는 중…</p> : !error && <>
        {tickets.length === 0 ? <p>접수한 문의가 없습니다.</p> : <>
          {admin && <AccountPermissions tickets={tickets} />}
          <section aria-label={admin ? '문의 관리' : '내 문의'}>
            {tickets.map(ticket => <article className="support-ticket" key={ticket.id}>
              {admin && <p>계정 {[...new Set(tickets.map(item => item.ownerKey))].indexOf(ticket.ownerKey) + 1}</p>}
              <h2>{ticket.title || `${label(services, ticket.submission.service)} · ${label(categories, ticket.submission.category)}`}</h2>
              {ticket.title && <p>{label(services, ticket.submission.service)} · {label(categories, ticket.submission.category)}</p>}
              {(admin || id) && ticket.body && <p className="support-body">{ticket.body}</p>}
              <p>{label(pages, ticket.submission.page, gamePages.includes(ticket.submission.page) ? ticket.submission.page.slice(5) : '그 밖의 화면')} · {label(problems, ticket.submission.problem)}</p>
              <p>{label(statuses, ticket.status)} · <time dateTime={ticket.createdAt}>{new Date(ticket.createdAt).toLocaleString('ko-KR')}</time></p>
              {ticket.reply ? <p>답변: {label(replies, ticket.reply)}</p> : <p>아직 답변이 없습니다.</p>}
              {admin && ticket.analysis && <p>운영자 검토: {label(analyses, ticket.analysis)}</p>}
              {!admin && !id && <Link to={`/support/requests/${encodeURIComponent(ticket.id)}`}>문의 상세 보기</Link>}
              {admin && <ReplyControls key={`${ticket.id}:${ticket.reply}:${ticket.status}`} ticket={ticket}
                onChange={updated => setTickets(items => items.map(item => item.id === updated.id ? updated : item))} />}
            </article>)}
          </section>
        </>}
      </>}
    </>}
  </>;
}

function Options({ values }: { values: Record<string, string> }) {
  return Object.entries(values).map(([key, text]) => <option key={key} value={key}>{text}</option>);
}

function SubmissionForm({ search }: { search: string }) {
  const [input, setInput] = useState<Submission>(() => {
    const params = new URLSearchParams(search);
    return { ...safeSupportTarget(params.get('service'), params.get('page')), category: 'BUG', problem: 'NOT_LOADING' };
  });
  const [textEnabled, setTextEnabled] = useState(false);
  const [capabilitiesLoaded, setCapabilitiesLoaded] = useState(false);
  const [title, setTitle] = useState('');
  const [body, setBody] = useState('');
  const [error, setError] = useState('');
  const [submitted, setSubmitted] = useState<Ticket | null>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    let active = true;
    supportApi.capabilities().then(value => { if (active) setTextEnabled(value?.textEnabled === true); })
      .catch(() => { /* Missing or unavailable capability keeps text entry closed. */ })
      .finally(() => { if (active) setCapabilitiesLoaded(true); });
    return () => { active = false; };
  }, []);
  async function submit(event: FormEvent) {
    event.preventDefault();
    if (busy || !capabilitiesLoaded) return;
    const trimmedTitle = title.trim();
    const trimmedBody = body.trim();
    if (textEnabled && (Array.from(trimmedTitle).length < 5 || Array.from(trimmedTitle).length > 100)) {
      setError('제목은 앞뒤 공백을 제외하고 5~100자로 작성해 주세요');
      return;
    }
    if (textEnabled && (Array.from(trimmedBody).length < 10 || Array.from(trimmedBody).length > 5000)) {
      setError('내용은 앞뒤 공백을 제외하고 10~5,000자로 작성해 주세요');
      return;
    }
    setBusy(true);
    setError('');
    try {
      const submitted = await supportApi.submit(textEnabled ? { ...input, title: trimmedTitle, body: trimmedBody } : input);
      setTitle('');
      setBody('');
      setSubmitted(submitted);
    }
    catch (error) { setError(message(error)); }
    finally { setBusy(false); }
  }
  if (submitted) return <div role="status">
    <p>문의를 접수했습니다. 내 문의에서 답변을 확인할 수 있습니다.</p>
    <Link to={`/support/requests/${encodeURIComponent(submitted.id)}`}>접수한 문의 보기</Link>
  </div>;
  return <form onSubmit={submit} className="support-form" noValidate>
    <fieldset disabled={busy}>
      <legend>문의할 내용 선택</legend>
      <label>서비스<select value={input.service} onChange={event => setInput({ ...input, service: event.target.value, page: 'service' })}><Options values={services} /></select></label>
      <label>문의할 화면<select value={input.page} onChange={event => setInput({ ...input, page: event.target.value })}>
        <Options values={pages} />
        {input.service === 'game' && <optgroup label="게임별 문의">{gamePages.map(key => <option key={key} value={key}>{key.slice(5)}</option>)}</optgroup>}
      </select></label>
      <label>문의 종류<select value={input.category} onChange={event => {
        const category = event.target.value;
        setInput({ ...input, category, problem: Object.keys(problemsForCategory(category))[0] });
      }}><Options values={categories} /></select></label>
      <label>문의 내용<select value={input.problem} onChange={event => setInput({ ...input, problem: event.target.value })}><Options values={problemsForCategory(input.category)} /></select></label>
      {textEnabled && <>
        <label>제목<input required value={title} onChange={event => setTitle(event.target.value)} aria-describedby="support-title-help" autoComplete="off" /></label>
        <p id="support-title-help">5~100자로 작성해 주세요.</p>
        <label>내용<textarea required rows={8} value={body} onChange={event => setBody(event.target.value)} aria-describedby="support-body-help" /></label>
        <p id="support-body-help">10~5,000자로 작성해 주세요. 이름, 이메일, 전화번호 등 개인정보는 적지 마세요.</p>
      </>}
    </fieldset>
    {textEnabled ? <p>파일 첨부는 지원하지 않습니다.</p> : <p>현재는 선택한 항목만 접수합니다. 직접 작성한 글이나 파일은 보낼 수 없습니다.</p>}
    <p>같은 내용은 10분 안에 다시 접수할 수 없습니다.</p>
    {error && <p role="alert">{error}</p>}
    <button className="support-primary" disabled={busy || !capabilitiesLoaded}>{!capabilitiesLoaded ? '문의 양식 확인 중…' : busy ? '접수 중…' : '문의 접수하기'}</button>
  </form>;
}

function ReplyControls({ ticket, onChange }: { ticket: Ticket; onChange: (ticket: Ticket) => void }) {
  const [code, setCode] = useState(ticket.reply && Object.hasOwn(replies, ticket.reply) ? ticket.reply : 'RECEIVED');
  const [status, setStatus] = useState(ticket.status);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  async function save(event: FormEvent) {
    event.preventDefault();
    if (busy) return;
    setBusy(true);
    setError('');
    try { onChange(await supportApi.reply(ticket.id, code, status)); }
    catch (error) { setError(message(error)); }
    finally { setBusy(false); }
  }
  return <form className="support-admin" onSubmit={save}>
    <label>회원에게 보일 답변<select disabled={busy} value={code} onChange={event => setCode(event.target.value)}><Options values={replies} /></select></label>
    <label>처리 상태<select disabled={busy} value={status} onChange={event => setStatus(event.target.value)}><Options values={statuses} /></select></label>
    <button disabled={busy}>{busy ? '저장 중…' : '답변 공개하기'}</button>
    {error && <p role="alert">{error}</p>}
  </form>;
}

function AccountPermissions({ tickets }: { tickets: Ticket[] }) {
  const owners = [...new Set(tickets.map(ticket => ticket.ownerKey).filter(Boolean))];
  const [selected, setSelected] = useState('');
  return <section className="support-permissions" aria-label="계정별 권한">
    <h2>계정별 권한</h2>
    <label>문의한 계정<select value={selected} onChange={event => setSelected(event.target.value)}>
      <option value="">권한을 확인할 계정 선택</option>
      {owners.map((owner, index) => <option key={owner} value={owner}>계정 {index + 1} · 문의 {tickets.filter(ticket => ticket.ownerKey === owner).length}건</option>)}
    </select></label>
    {selected && <GrantControls key={selected} ownerKey={selected} />}
  </section>;
}

function GrantControls({ ownerKey }: { ownerKey: string }) {
  const [grants, setGrants] = useState<Grants>({ attachments: false, autoFix: false });
  const [loaded, setLoaded] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  useEffect(() => {
    let active = true;
    supportApi.adminGrants(ownerKey).then(value => { if (active) { setGrants(value); setLoaded(true); } })
      .catch(error => { if (active) setError(message(error)); });
    return () => { active = false; };
  }, [ownerKey]);
  async function save(event: FormEvent) {
    event.preventDefault();
    if (busy || !loaded) return;
    setBusy(true);
    setError('');
    setNotice('');
    try { setGrants(await supportApi.setGrants(ownerKey, { ...grants, attachments: false })); setNotice('계정 권한을 저장했습니다'); }
    catch (error) { setError(message(error)); }
    finally { setBusy(false); }
  }
  return <form className="support-admin" onSubmit={save}>
    {!loaded && !error && <p role="status">계정 권한을 불러오는 중…</p>}
    <fieldset disabled={!loaded || busy}>
      <legend>이 계정의 권한</legend>
      <label className="support-checkbox"><input type="checkbox" checked={false} disabled />파일 첨부 허용 (지원하지 않음)</label>
      <label className="support-checkbox"><input type="checkbox" checked={grants.autoFix} onChange={event => setGrants({ ...grants, autoFix: event.target.checked })} />자동 수정 검토 허용</label>
      <p>파일 첨부는 모든 계정에서 지원하지 않습니다.</p>
      <p>자동 수정 검토를 허용하면 오류와 개선 제안을 수정 후보로 검토합니다. 실제 수정과 배포는 별도 승인이 필요합니다.</p>
      <button>{busy ? '저장 중…' : '계정 권한 저장'}</button>
    </fieldset>
    {error && <p role="alert">{error}</p>}
    {notice && <p role="status">{notice}</p>}
  </form>;
}
