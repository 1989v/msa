import { createContext, useCallback, useContext, useEffect, useRef, useState, type FormEvent } from 'react';
import { supportError as message } from './errors';
import { supportGameLabel } from './gameLabels';
import { screenshotBlob } from './attachment';
import { supportApi, type Ticket, type Grants } from './api';
import { services, pages, categories, problems, gamePages, replies, statuses, analyses } from './targets';
import './support.css';
function label(values: Record<string, string>, key: string, fallback = '확인 필요') {
  return Object.hasOwn(values, key) ? values[key] : fallback;
}
const FailureContext = createContext<(error: unknown) => string>(message);
export default function SupportPage() {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [revision, setRevision] = useState(0);
  const [permissionTarget, setPermissionTarget] = useState('');
  const [permissionRevision, setPermissionRevision] = useState(0);
  const failure = useCallback((cause: unknown) => {
    const text = message(cause);
    const status = (cause as { response?: { status?: number } })?.response?.status;
    if (status === 401 || status === 403) { setTickets([]); setPermissionTarget(''); setError(text); }
    return text;
  }, []);
  useEffect(() => {
    let active = true;
    const request = supportApi.list();
    request.then(items => { if (active) setTickets(items); })
      .catch(error => { if (active) setError(message(error)); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [revision]);

  function retry() {
    setTickets([]);
    setError('');
    setLoading(true);
    setRevision(value => value + 1);
  }
  return <FailureContext.Provider value={failure}><div className="support-management"><header><h1>문의 관리</h1><p>접수한 문의와 답변, 계정별 권한을 관리합니다.</p></header>
      {error && <><p role="alert">{error}</p><button onClick={retry}>다시 불러오기</button></>}
      {!loading && !error && <AccountPermissions tickets={tickets} target={permissionTarget} selectionRevision={permissionRevision} onTarget={setPermissionTarget} />}
      {loading ? <p role="status">문의 내용을 불러오는 중…</p> : !error && <>
        {tickets.length === 0 ? <section className="support-empty"><h2>접수한 문의가 없습니다.</h2></section> : <>
          <section aria-label="문의 목록">
            {tickets.map(ticket => <article className="support-ticket" key={ticket.id}>
              {<p>작성자 {shortOwner(ticket.ownerKey)} <button type="button" onClick={() => { setPermissionTarget(ticket.ownerKey); setPermissionRevision(value => value + 1); document.getElementById('support-account-permissions')?.focus(); }}>이 작성자의 권한 관리</button></p>}
              <h2>{ticket.title || `${label(services, ticket.submission.service)} · ${label(categories, ticket.submission.category)}`}</h2>
              {ticket.title && <p>{label(services, ticket.submission.service)} · {label(categories, ticket.submission.category)}</p>}
              {ticket.body && <p className="support-body">{ticket.body}</p>}
              {ticket.hasScreenshot && <TicketScreenshot id={ticket.id} />}
              <p>{label(pages, ticket.submission.page, gamePages.includes(ticket.submission.page) ? supportGameLabel(ticket.submission.page) : '그 밖의 화면')} · {label(problems, ticket.submission.problem)}</p>
              <p className="support-ticket-meta"><span className="support-status">{label(statuses, ticket.status)}</span><time dateTime={ticket.createdAt}>{new Date(ticket.createdAt).toLocaleString('ko-KR')}</time></p>
              {ticket.reply ? <p className="support-reply">답변: {label(replies, ticket.reply)}</p> : <p className="support-awaiting">아직 답변이 없습니다.</p>}
              {ticket.status === 'CLOSED' && <p className="support-retention">종료된 문의는 종료일로부터 90일 뒤 삭제됩니다.</p>}
              {ticket.analysis && <p>운영자 검토: {label(analyses, ticket.analysis)}</p>}
              {<ReplyControls key={`${ticket.id}:${ticket.reply}:${ticket.status}`} ticket={ticket}
                onChange={updated => setTickets(items => items.map(item => item.id === updated.id ? updated : item))} />}
            </article>)}
          </section>
        </>}
      </>}
  </div></FailureContext.Provider>;
}

function Options({ values }: { values: Record<string, string> }) {
  return Object.entries(values).map(([key, text]) => <option key={key} value={key}>{text}</option>);
}

function ReplyControls({ ticket, onChange }: { ticket: Ticket; onChange: (ticket: Ticket) => void }) {
  const failure = useContext(FailureContext);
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
    catch (error) { setError(failure(error)); }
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

function TicketScreenshot({ id }: { id: string }) {
  const failure = useContext(FailureContext);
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
      const result = await supportApi.screenshot(id);
      if (current.current) {
        objectUrl.current = URL.createObjectURL(screenshotBlob(result.screenshotBase64));
        setUrl(objectUrl.current);
      }
    } catch (error) { if (current.current) setError(failure(error)); }
    finally { if (current.current) setBusy(false); }
  }
  return <section aria-label="첨부 이미지">
    {url ? <><img className="support-screenshot" src={url} alt="문의에 첨부한 이미지" /><a href={url} download="support-screenshot.jpg">이미지 내려받기</a></> : <button type="button" disabled={busy} onClick={load}>{busy ? '이미지 불러오는 중…' : '첨부 이미지 보기'}</button>}
    {error && <p role="alert">{error}</p>}
  </section>;
}

function AccountPermissions({ tickets, target, selectionRevision, onTarget }: { tickets: Ticket[]; target: string; selectionRevision: number; onTarget: (key: string) => void }) {
  const failure = useContext(FailureContext);
  const [active, setActive] = useState<(Grants & { ownerKey: string })[]>([]);
  const [revision, setRevision] = useState(0);
  const [error, setError] = useState('');
  const [memberId, setMemberId] = useState('');
  const [resolving, setResolving] = useState(false);
  const lookup = useRef(0);
  useEffect(() => {
    let current = true;
    setError('');
    supportApi.activeGrants().then(value => { if (current) setActive(value); }).catch(error => { if (current) setError(failure(error)); });
    return () => { current = false; };
  }, [revision, failure]);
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
    } catch (error) { if (request === lookup.current) setError(failure(error)); }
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
  const failure = useContext(FailureContext);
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
      .catch(error => { if (active) setError(failure(error)); });
    return () => { active = false; };
  }, [ownerKey, failure]);
  async function save(event: FormEvent) {
    event.preventDefault();
    if (busy || !loaded) return;
    setBusy(true);
    setError('');
    setNotice('');
    try { const saved = await supportApi.setGrants(ownerKey, grants); if (mounted.current) { setGrants(saved); setNotice('계정 권한을 저장했습니다'); onSaved(); } }
    catch (error) { if (mounted.current) setError(failure(error)); }
    finally { if (mounted.current) setBusy(false); }
  }
  return <form className="support-admin" onSubmit={save}>
    {!loaded && !error && <p role="status">계정 권한을 불러오는 중…</p>}
    <fieldset disabled={!loaded || busy}>
      <legend>이 계정의 권한</legend>
      <label className="support-checkbox"><input type="checkbox" checked={grants.attachments} onChange={event => setGrants({ ...grants, attachments: event.target.checked })} />이미지 첨부 허용</label>
      <label className="support-checkbox"><input type="checkbox" checked={grants.autoFix} onChange={event => setGrants({ ...grants, autoFix: event.target.checked })} />자동 수정 검토 허용</label>
      <p>관리자는 1분 5건, 1시간 20건, 하루 50건까지 접수할 수 있습니다. 일반 계정은 1분 1건, 1시간 3건, 하루 5건입니다.</p><p>이미지 첨부는 자동 수정 검토와 별도로 허용하거나 해제할 수 있습니다. JPEG와 PNG만 지원합니다.</p><p>자동 수정 검토를 허용하면 일반 계정의 글자 수와 접수 한도가 늘어납니다. 접수 한도는 1분 3건, 1시간 10건, 하루 30건입니다.</p>
      <p>자동 수정 검토를 허용하면 오류와 개선 제안을 수정 후보로 검토합니다. 실제 수정과 배포는 별도 승인이 필요합니다.</p>
      <button>{busy ? '저장 중…' : '계정 권한 저장'}</button>
    </fieldset>
    {error && <p role="alert">{error}</p>}
    {notice && <p role="status">{notice}</p>}
  </form>;
}
