import { useEffect, useRef, useState, type FormEvent } from 'react';
import { Link } from 'react-router-dom';
import { buildLoginHref } from '../auth/auth';
import { supportApi, type Submission, type Ticket } from './api';
import { supportError } from './errors';
import { supportGameLabel } from './gameLabels';
import { services, pages, categories, gamePages, safeSupportTarget, problemsForCategory } from './targets';

type Capability = 'guest' | 'loading' | 'enabled' | 'disabled' | 'error';
const hints: Record<string, { title: string; body: string }> = {
  BUG: { title: '어떤 문제가 생겼나요?', body: '어느 화면에서 무엇을 했을 때 문제가 생겼나요?' },
  IMPROVEMENT: { title: '어떤 점이 더 좋아지면 좋을까요?', body: '불편했던 점과 바라는 기능을 알려 주세요.' },
  USAGE: { title: '무엇이 궁금하신가요?', body: '이용 중 궁금했던 점이나 어려웠던 부분을 알려 주세요.' },
  PARTNERSHIP: { title: '어떤 협업을 제안하시나요?', body: '제안하시는 협업 내용과 함께할 방법을 알려 주세요.' },
  ADVERTISING: { title: '어떤 광고를 생각하고 계신가요?', body: '광고를 원하시는 서비스, 내용과 희망 기간을 알려 주세요.' },
};
const count = (value: string) => Array.from(value.trim()).length;
function Options({ values }: { values: Record<string, string> }) {
  return Object.entries(values).map(([key, text]) => <option key={key} value={key}>{text}</option>);
}


export function SupportLogin({ draft = false }: { draft?: boolean }) {
  return <div className="support-login">
    <a className="support-primary" href={buildLoginHref(draft ? '/support?login=complete' : undefined)} target={draft ? '_blank' : undefined} rel={draft ? 'noopener noreferrer' : undefined}>
      {draft ? '로그인하기' : '로그인하고 문의 확인하기'}<span aria-hidden="true">{draft ? '↗' : '→'}</span>
    </a>
    {draft && <p>새 탭에서 로그인한 뒤 이 탭으로 돌아와 주세요.<br />작성한 글은 이 탭을 닫거나 새로고침하면 사라집니다.</p>}
  </div>;
}

export default function SupportCompose({ search, owner }: { search: string; owner: string | null }) {
  const [input, setInput] = useState<Submission>(() => {
    const params = new URLSearchParams(search);
    return { ...safeSupportTarget(params.get('service'), params.get('page')), category: 'BUG', problem: 'NOT_LOADING' };
  });
  const [capability, setCapability] = useState<Capability>(owner ? 'loading' : 'guest');
  const [revision, setRevision] = useState(0);
  const [title, setTitle] = useState('');
  const [body, setBody] = useState('');
  const [error, setError] = useState('');
  const [invalid, setInvalid] = useState<'title' | 'body' | null>(null);
  const [submitted, setSubmitted] = useState<Ticket | null>(null);
  const [busy, setBusy] = useState(false);
  const titleRef = useRef<HTMLInputElement>(null);
  const bodyRef = useRef<HTMLTextAreaElement>(null);
  // A guest draft stays in this component through its first login. Parent remounts on logout/account switches.
  useEffect(() => {
    if (!owner) { setCapability('guest'); return; }
    let active = true;
    setCapability('loading');
    supportApi.capabilities().then(value => {
      if (active) setCapability(value?.textEnabled === true ? 'enabled' : value?.textEnabled === false ? 'disabled' : 'error');
    }).catch(() => { if (active) setCapability('error'); });
    return () => { active = false; };
  }, [owner, revision]);
  const titleCount = count(title);
  const bodyCount = count(body);
  const enabled = capability === 'enabled';
  const ready = capability === 'enabled' || capability === 'disabled';
  const showText = capability !== 'disabled' || !!title || !!body;
  const hint = hints[input.category] ?? hints.BUG;
  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!owner || busy || !ready) return;
    if (enabled && (titleCount < 5 || titleCount > 100)) {
      setError('제목은 앞뒤 공백을 제외하고 5~100자로 작성해 주세요');
      setInvalid('title');
      titleRef.current?.focus();
      return;
    }
    if (enabled && (bodyCount < 10 || bodyCount > 5000)) {
      setError('내용은 앞뒤 공백을 제외하고 10~5,000자로 작성해 주세요');
      setInvalid('body');
      bodyRef.current?.focus();
      return;
    }
    setBusy(true);
    setError('');
    setInvalid(null);
    try {
      const result = await supportApi.submit(enabled ? { ...input, title: title.trim(), body: body.trim() } : input);
      setTitle('');
      setBody('');
      setSubmitted(result);
    } catch (error) { setError(supportError(error)); }
    finally { setBusy(false); }
  }
  if (submitted) return <section className="support-confirmation" role="status">
    <span className="support-confirmation-mark" aria-hidden="true">✓</span>
    <h2>문의를 접수했습니다</h2>
    <p>내 문의에서 답변을 확인할 수 있습니다.</p>
    <Link className="support-primary" to={`/support/requests/${encodeURIComponent(submitted.id)}`}>접수한 문의 보기 <span aria-hidden="true">→</span></Link>
  </section>;
  return <form onSubmit={submit} className="support-form" noValidate>
    {new URLSearchParams(search).get('login') === 'complete' && owner && <p className="support-notice" role="status">로그인했습니다. 문의를 쓰던 탭으로 돌아가 접수해 주세요.</p>}
    <fieldset className="support-categories" disabled={busy}>
      <legend>문의 종류</legend>
      <div className="support-category-options">
        {Object.entries(categories).map(([key, text]) => <label key={key} className={input.category === key ? 'is-selected' : ''}>
          <input type="radio" name="category" value={key} checked={input.category === key} onChange={() => setInput({ ...input, category: key, problem: Object.keys(problemsForCategory(key))[0] })} />
          <span>{text}</span>
        </label>)}
      </div>
    </fieldset>
    {showText && <div className="support-writing">
      <div className="support-field">
        <div className="support-field-heading"><label htmlFor="support-title">제목</label><span id="support-title-count" className={titleCount > 100 ? 'is-over' : ''} aria-live="polite">5자 이상 · {titleCount} / 100자</span></div>
        <input id="support-title" ref={titleRef} required value={title} onChange={event => { setTitle(event.target.value); if (invalid === 'title') { setInvalid(null); setError(''); } }} placeholder={hint.title} autoComplete="off" disabled={busy} readOnly={capability === 'disabled'} aria-invalid={invalid === 'title' || titleCount > 100} aria-describedby={`support-title-count${invalid === 'title' ? ' support-validation' : ''}`} />
      </div>
      <div className="support-field support-body-field">
        <div className="support-field-heading"><label htmlFor="support-body">내용</label><span id="support-body-count" className={bodyCount > 5000 ? 'is-over' : ''} aria-live="polite">10자 이상 · {bodyCount.toLocaleString('ko-KR')} / 5,000자</span></div>
        <textarea id="support-body" ref={bodyRef} required rows={7} value={body} onChange={event => { setBody(event.target.value); if (invalid === 'body') { setInvalid(null); setError(''); } }} placeholder={hint.body} disabled={busy} readOnly={capability === 'disabled'} aria-invalid={invalid === 'body' || bodyCount > 5000} aria-describedby={`support-body-count support-privacy${invalid === 'body' ? ' support-validation' : ''}`} />
      </div>
    </div>}
    {error && <p className="support-error" id="support-validation" role="alert">{error}</p>}
    {capability === 'disabled' && <p className="support-notice">현재는 선택한 항목만 접수합니다. 직접 작성한 글이나 파일은 보낼 수 없습니다.{(title || body) && ' 작성한 글은 전송되지 않습니다.'}</p>}
    <p className="support-privacy" id="support-privacy"><LockIcon />문의와 답변은 비공개입니다. 이름, 이메일, 전화번호는 적지 마세요. 파일은 첨부할 수 없습니다.</p>
    <fieldset className="support-context" disabled={busy}>
      <legend>문의 대상</legend>
      <div className="support-context-fields">
        <label>서비스<select value={input.service} onChange={event => setInput({ ...input, service: event.target.value, page: 'service' })}><Options values={services} /></select></label>
        <label>문의할 화면<select value={input.page} onChange={event => setInput({ ...input, page: event.target.value })}>
          <Options values={pages} />
          {input.service === 'game' && <optgroup label="게임별 문의">{gamePages.map(key => <option key={key} value={key}>{supportGameLabel(key)}</option>)}</optgroup>}
        </select></label>
        <label>세부 유형<select value={input.problem} onChange={event => setInput({ ...input, problem: event.target.value })}><Options values={problemsForCategory(input.category)} /></select></label>
      </div>
    </fieldset>
    {capability === 'loading' && <p className="support-capability" role="status">접수 가능 여부를 확인하고 있습니다. 글은 계속 작성할 수 있습니다.</p>}
    {capability === 'error' && <div className="support-capability support-error" role="alert"><p>접수 설정을 확인하지 못했습니다. 작성한 글은 이 탭에 남아 있습니다.</p><button type="button" onClick={() => setRevision(value => value + 1)}>다시 확인하기</button></div>}
    <div className="support-submit-row">
      {owner ? <><p>답변은 내 문의에서 확인할 수 있습니다.<br />같은 내용은 10분 뒤 다시 접수할 수 있습니다.</p><button className="support-primary" disabled={busy || !ready}>{busy ? '접수 중…' : '문의 접수하기'}<span aria-hidden="true">→</span></button></> : <SupportLogin draft />}
    </div>
  </form>;
}

export function LockIcon() {
  return <svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true"><rect x="4" y="8" width="12" height="9" rx="2" /><path d="M6.5 8V5a3.5 3.5 0 0 1 7 0v3M10 11v3" /></svg>;
}
