import { useEffect, useRef, useState } from 'react';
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
import { supportApi, type Ticket } from './api';
import { services, pages, categories, problems, gamePages, replies, statuses } from './targets';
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
  const heading = composing ? '문의하기' : pathname === '/support/mine' ? '내 문의' : '문의 내용';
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
  const { id } = useParams();
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [revision, setRevision] = useState(0);
  useEffect(() => {
    let active = true;
    const request = id ? supportApi.detail(id).then(ticket => [ticket]) : supportApi.list();
    request.then(items => { if (active) setTickets(items); })
      .catch(error => { if (active) setError(message(error)); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [id, revision]);

  function retry() {
    setTickets([]);
    setError('');
    setLoading(true);
    setRevision(value => value + 1);
  }
  return <>
      {error && <><p role="alert">{error}</p><button onClick={retry}>다시 불러오기</button></>}
      {loading ? <p role="status">문의 내용을 불러오는 중…</p> : !error && <>
        {tickets.length === 0 ? <section className="support-empty"><h2>접수한 문의가 없습니다.</h2><p>궁금한 점이나 불편했던 점을 알려 주세요.</p><Link to="/support">문의하기 <span aria-hidden="true">→</span></Link></section> : <>
          <section aria-label="내 문의">
            {tickets.map(ticket => <article className="support-ticket" key={ticket.id}>
              <h2>{ticket.title || `${label(services, ticket.submission.service)} · ${label(categories, ticket.submission.category)}`}</h2>
              {ticket.title && <p>{label(services, ticket.submission.service)} · {label(categories, ticket.submission.category)}</p>}
              {id && ticket.body && <p className="support-body">{ticket.body}</p>}
              {id && ticket.hasScreenshot && <TicketScreenshot id={ticket.id} />}
              <p>{label(pages, ticket.submission.page, gamePages.includes(ticket.submission.page) ? supportGameLabel(ticket.submission.page) : '그 밖의 화면')} · {label(problems, ticket.submission.problem)}</p>
              <p className="support-ticket-meta"><span className="support-status">{label(statuses, ticket.status)}</span><time dateTime={ticket.createdAt}>{new Date(ticket.createdAt).toLocaleString('ko-KR')}</time></p>
              {ticket.reply ? <p className="support-reply">답변: {label(replies, ticket.reply)}</p> : <p className="support-awaiting">아직 답변이 없습니다.</p>}
              {ticket.status === 'CLOSED' && <p className="support-retention">종료된 문의는 종료일로부터 90일 뒤 삭제됩니다.</p>}
              {!id && <Link to={`/support/requests/${encodeURIComponent(ticket.id)}`}>문의 상세 보기</Link>}
            </article>)}
          </section>
        </>}
      </>}
  </>;
}

function TicketScreenshot({ id }: { id: string }) {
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
    } catch { if (current.current) setError('첨부 이미지를 불러오지 못했습니다. 다시 시도해 주세요.'); }
    finally { if (current.current) setBusy(false); }
  }
  return <section aria-label="첨부 이미지">
    {url ? <><img className="support-screenshot" src={url} alt="문의에 첨부한 이미지" /><a href={url} download="support-screenshot.jpg">이미지 내려받기</a></> : <button type="button" disabled={busy} onClick={load}>{busy ? '이미지 불러오는 중…' : '첨부 이미지 보기'}</button>}
    {error && <p role="alert">{error}</p>}
  </section>;
}
