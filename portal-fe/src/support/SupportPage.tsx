import { useEffect, useRef, useState, type FormEvent } from 'react';
import { Link, useLocation, useParams } from 'react-router-dom';
import GNB from '../components/GNB';
import Footer from '../components/Footer';
import { useAuthContext } from '../shell/AuthContext';
import { useHeritageSurface } from '../hooks/useHeritageSurface';
import SupportCompose, { LockIcon, SupportLogin } from './SupportCompose';
import { useSeo } from '../seo/useSeo';
import { supportError as message } from './errors';
import { supportGameLabel } from './gameLabels';
import { screenshotBlob } from './attachment';
import { supportApi, type Ticket, type Grants } from './api';
import { services, pages, categories, problems, gamePages, replies, statuses, analyses } from './targets';
import './support.css';

function label(values: Record<string, string>, key: string, fallback = '확인 필요') {
  return Object.hasOwn(values, key) ? values[key] : fallback;
}

export default function SupportPage() {
  useHeritageSurface();
  const auth = useAuthContext();
  const { pathname, search } = useLocation();
  const owner = auth.isLoggedIn && auth.userId ? auth.userId : null;
  const [session, setSession] = useState({ owner, revision: 0 });
  if (session.owner !== owner) {
    setSession({ owner, revision: session.revision + (session.owner === null ? 0 : 1) });
  }
  const composing = pathname === '/support';
  const admin = pathname === '/support/admin';
  const heading = composing ? '문의하기' : admin ? '문의 관리' : pathname === '/support/mine' ? '내 문의' : '문의 내용';
  useSeo({ title: '문의 | 1989V', noindex: true });
  return <>
    <GNB />
    <main className="support-page">
      <aside className="support-rail">
        <header className="support-heading"><span className="support-eyebrow">1989v · SUPPORT</span><h1>{heading}</h1>
          <nav aria-label="문의 메뉴"><Link to={composing ? '/support/mine' : '/support'}>{composing ? '내 문의' : '문의하기'} <span aria-hidden="true">↗</span></Link></nav>
        </header>
        <Envelope />
        <div className="support-rail-note"><LockIcon /><p>문의와 답변은<br />작성자와 운영자만 볼 수 있습니다.</p></div>
        <a className="support-policy" href="/privacy">개인정보처리방침 <span aria-hidden="true">↗</span></a>
      </aside>
      <div className="support-sheet">
        {composing ? <SupportCompose key={`${session.revision}:${pathname}:${search}`} search={search} owner={owner} />
          : owner ? <SupportWorkspace key={`${owner}:${pathname}:${search}`} />
          : <section className="support-gated"><LockIcon /><h2>내 문의를 확인하려면 로그인해 주세요</h2><p>접수한 문의와 답변은 로그인 후 확인할 수 있습니다.</p><SupportLogin /></section>}
      </div>
    </main>
    <Footer />
  </>;
}

function Envelope() {
  return <svg className="support-envelope" viewBox="0 0 240 200" fill="none" aria-hidden="true">
    <path className="support-envelope-shadow" d="M28 179h180" />
    <path className="support-envelope-flap" d="m33 89 81-56a10 10 0 0 1 12 0l81 56v72H33Z" />
    <path className="support-envelope-paper" d="M63 35h95l20 21v95H63Z" />
    <path className="support-envelope-fold" d="M158 35v21h20" />
    <path className="support-envelope-rule" d="M82 72h57M82 86h77M82 100h65M82 114h30" />
    <path className="support-envelope-front" d="M33 89 120 143l87-54v72a10 10 0 0 1-10 10H43a10 10 0 0 1-10-10Z" />
    <path className="support-envelope-seam" d="m35 165 61-48m109 48-61-48" />
    <path className="support-envelope-stamp" d="M173 140h17v17h-17zM177 145h9m-9 5h9" />
  </svg>;
}

function SupportWorkspace() {
  const { pathname } = useLocation();
  const { id } = useParams();
  const admin = pathname === '/support/admin';
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [revision, setRevision] = useState(0);
  const [permissionTarget, setPermissionTarget] = useState('');
  const [permissionRevision, setPermissionRevision] = useState(0);
  useEffect(() => {
    let active = true;
    const request = id ? supportApi.detail(id).then(ticket => [ticket]) : supportApi.list(admin);
    request.then(items => { if (active) setTickets(items); })
      .catch(error => { if (active) setError(message(error)); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [id, admin, revision]);

  function retry() {
    setTickets([]);
    setError('');
    setLoading(true);
    setRevision(value => value + 1);
  }
  return <>
      {error && <><p role="alert">{error}</p><button onClick={retry}>다시 불러오기</button></>}
      {admin && !loading && !error && <AccountPermissions tickets={tickets} target={permissionTarget} selectionRevision={permissionRevision} onTarget={setPermissionTarget} />}
      {loading ? <p role="status">문의 내용을 불러오는 중…</p> : !error && <>
        {tickets.length === 0 ? <section className="support-empty"><h2>접수한 문의가 없습니다.</h2><p>궁금한 점이나 불편했던 점을 알려 주세요.</p><Link to="/support">문의하기 <span aria-hidden="true">→</span></Link></section> : <>
          <section aria-label={admin ? '문의 관리' : '내 문의'}>
            {tickets.map(ticket => <article className="support-ticket" key={ticket.id}>
              {admin && <p>작성자 {shortOwner(ticket.ownerKey)} <button type="button" onClick={() => { setPermissionTarget(ticket.ownerKey); setPermissionRevision(value => value + 1); document.getElementById('support-account-permissions')?.focus(); }}>이 작성자의 권한 관리</button></p>}
              <h2>{ticket.title || `${label(services, ticket.submission.service)} · ${label(categories, ticket.submission.category)}`}</h2>
              {ticket.title && <p>{label(services, ticket.submission.service)} · {label(categories, ticket.submission.category)}</p>}
              {(admin || id) && ticket.body && <p className="support-body">{ticket.body}</p>}
              {(admin || id) && ticket.hasScreenshot && <TicketScreenshot id={ticket.id} admin={admin} />}
              <p>{label(pages, ticket.submission.page, gamePages.includes(ticket.submission.page) ? supportGameLabel(ticket.submission.page) : '그 밖의 화면')} · {label(problems, ticket.submission.problem)}</p>
              <p className="support-ticket-meta"><span className="support-status">{label(statuses, ticket.status)}</span><time dateTime={ticket.createdAt}>{new Date(ticket.createdAt).toLocaleString('ko-KR')}</time></p>
              {ticket.reply ? <p className="support-reply">답변: {label(replies, ticket.reply)}</p> : <p className="support-awaiting">아직 답변이 없습니다.</p>}
              {ticket.status === 'CLOSED' && <p className="support-retention">종료된 문의는 종료일로부터 90일 뒤 삭제됩니다.</p>}
              {admin && ticket.analysis && <p>운영자 검토: {label(analyses, ticket.analysis)}</p>}
              {!admin && !id && <Link to={`/support/requests/${encodeURIComponent(ticket.id)}`}>문의 상세 보기</Link>}
              {admin && <ReplyControls key={`${ticket.id}:${ticket.reply}:${ticket.status}`} ticket={ticket}
                onChange={updated => setTickets(items => items.map(item => item.id === updated.id ? updated : item))} />}
            </article>)}
          </section>
        </>}
      </>}
  </>;
}

function Options({ values }: { values: Record<string, string> }) {
  return Object.entries(values).map(([key, text]) => <option key={key} value={key}>{text}</option>);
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
    {status === 'CLOSED' && ticket.status !== 'CLOSED' && <p className="support-retention">종료된 문의와 답변은 종료일로부터 90일 뒤 삭제됩니다.</p>}
    <button disabled={busy}>{busy ? '저장 중…' : '답변 공개하기'}</button>
    {error && <p role="alert">{error}</p>}
  </form>;
}

function shortOwner(key: string) { return key.slice(0, 8); }

function TicketScreenshot({ id, admin }: { id: string; admin: boolean }) {
  const [url, setUrl] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const current = useRef(true);
  const objectUrl = useRef('');
  useEffect(() => {
    current.current = true;
    return () => { current.current = false; if (objectUrl.current) URL.revokeObjectURL(objectUrl.current); };
  }, []);
  async function load() {
    if (busy) return;
    setBusy(true); setError('');
    try {
      const result = await supportApi.screenshot(id, admin);
      if (current.current) {
        objectUrl.current = URL.createObjectURL(screenshotBlob(result.screenshotBase64));
        setUrl(objectUrl.current);
      }
    } catch { if (current.current) setError('첨부 이미지를 불러오지 못했습니다. 다시 시도해 주세요.'); }
    finally { if (current.current) setBusy(false); }
  }
  return <section aria-label="첨부 이미지">
    {url ? <><img className="support-screenshot" src={url} alt="문의에 첨부한 이미지" /><a href={url} download="support-screenshot.jpg">이미지 내려받기</a></> : <button type="button" disabled={busy} onClick={load}>{busy ? '이미지 불러오는 중…' : '첨부 이미지 보기'}</button>}
    {error && <p role="alert">{error}</p>}
  </section>;
}

function AccountPermissions({ tickets, target, selectionRevision, onTarget }: { tickets: Ticket[]; target: string; selectionRevision: number; onTarget: (key: string) => void }) {
  const [active, setActive] = useState<(Grants & { ownerKey: string })[]>([]);
  const [revision, setRevision] = useState(0);
  const [error, setError] = useState('');
  const [memberId, setMemberId] = useState('');
  const [resolving, setResolving] = useState(false);
  const lookup = useRef(0);
  useEffect(() => {
    let current = true;
    setError('');
    supportApi.activeGrants().then(value => { if (current) setActive(value); }).catch(error => { if (current) setError(message(error)); });
    return () => { current = false; };
  }, [revision]);
  useEffect(() => { lookup.current++; setResolving(false); }, [selectionRevision]);
  useEffect(() => () => { lookup.current++; }, []);
  function select(key: string) { lookup.current++; setResolving(false); onTarget(key); }
  async function resolve(event: FormEvent) {
    event.preventDefault();
    if (!/^[0-9]+$/.test(memberId) || resolving) return;
    const request = ++lookup.current;
    setResolving(true); setError(''); onTarget('');
    try {
      const value = await supportApi.resolveAccount(memberId);
      if (request === lookup.current) { setMemberId(''); onTarget(value.ownerKey); }
    } catch (error) { if (request === lookup.current) setError(message(error)); }
    finally { if (request === lookup.current) setResolving(false); }
  }
  const owners = [...new Set([...tickets.map(ticket => ticket.ownerKey), ...active.map(item => item.ownerKey), target].filter(Boolean))];
  const title = (key: string) => tickets.find(ticket => ticket.ownerKey === key)?.title;
  return <section id="support-account-permissions" tabIndex={-1} className="support-permissions" aria-label="계정별 권한">
    <h2>계정별 권한</h2>
    <label>문의한 계정<select value={target} onChange={event => select(event.target.value)}>
      <option value="">권한을 확인할 계정 선택</option>
      {owners.map(owner => <option key={owner} value={owner}>작성자 {shortOwner(owner)}{title(owner) ? ` · ${title(owner)}` : ' · 문의 제목 없음'}</option>)}
    </select></label>
    <form className="support-admin" onSubmit={resolve}>
      <label>회원 번호<input inputMode="numeric" autoComplete="off" value={memberId} onChange={event => { lookup.current++; setResolving(false); onTarget(''); setMemberId(event.target.value); }} /></label>
      <button disabled={resolving || !/^[0-9]+$/.test(memberId)}>{resolving ? '회원 확인 중…' : '회원 번호로 찾기'}</button>
    </form>
    <h3>권한이 허용된 계정</h3>
    <p>문의가 삭제된 계정도 표시합니다.</p>
    {active.length ? <ul>{active.map(item => <li key={item.ownerKey}><button type="button" onClick={() => select(item.ownerKey)}>작성자 {shortOwner(item.ownerKey)} 권한 관리</button> · 첨부 {item.attachments ? '허용' : '차단'} · 자동 수정 검토 {item.autoFix ? '허용' : '차단'}</li>)}</ul> : <p>허용된 계정이 없습니다.</p>}
    {error && <><p role="alert">{error}</p><button type="button" onClick={() => setRevision(value => value + 1)}>권한 목록 다시 불러오기</button></>}
    {target && <div><h3>작성자 {shortOwner(target)}{title(target) ? ` · ${title(target)}` : ''}</h3><GrantControls key={target} ownerKey={target} onSaved={() => setRevision(value => value + 1)} /></div>}
  </section>;
}

function GrantControls({ ownerKey, onSaved }: { ownerKey: string; onSaved: () => void }) {
  const [grants, setGrants] = useState<Grants>({ attachments: false, autoFix: false });
  const [loaded, setLoaded] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const mounted = useRef(true);
  useEffect(() => { mounted.current = true; return () => { mounted.current = false; }; }, []);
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
    try { const saved = await supportApi.setGrants(ownerKey, grants); if (mounted.current) { setGrants(saved); setNotice('계정 권한을 저장했습니다'); onSaved(); } }
    catch (error) { setError(message(error)); }
    finally { setBusy(false); }
  }
  return <form className="support-admin" onSubmit={save}>
    {!loaded && !error && <p role="status">계정 권한을 불러오는 중…</p>}
    <fieldset disabled={!loaded || busy}>
      <legend>이 계정의 권한</legend>
      <label className="support-checkbox"><input type="checkbox" checked={grants.attachments} onChange={event => setGrants({ ...grants, attachments: event.target.checked })} />이미지 첨부 허용</label>
      <label className="support-checkbox"><input type="checkbox" checked={grants.autoFix} onChange={event => setGrants({ ...grants, autoFix: event.target.checked })} />자동 수정 검토 허용</label>
      <p>이미지 첨부는 자동 수정 검토와 별도로 허용하거나 해제할 수 있습니다. JPEG와 PNG만 지원합니다.</p><p>자동 수정 검토를 허용하면 일반 계정의 글자 수와 접수 한도가 늘어납니다. 접수 한도는 1분 3건, 1시간 10건, 하루 30건입니다.</p>
      <p>자동 수정 검토를 허용하면 오류와 개선 제안을 수정 후보로 검토합니다. 실제 수정과 배포는 별도 승인이 필요합니다.</p>
      <button>{busy ? '저장 중…' : '계정 권한 저장'}</button>
    </fieldset>
    {error && <p role="alert">{error}</p>}
    {notice && <p role="status">{notice}</p>}
  </form>;
}
