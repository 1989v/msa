import { useEffect, useRef, useState, type FormEvent } from 'react';
import { Link } from 'react-router-dom';
import { buildLoginHref } from '../auth/auth';
import { supportApi, type Submission, type Ticket, type Capabilities } from './api';
import { boundComposition, checkedPolicy, limitTextEdit, normalLimits, normalWriteLimits, retryAfterSeconds, textCount, waitDuration } from './writePolicy';
import { readAttachment, type Screenshot } from './attachment';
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
  const [policy, setPolicy] = useState<Capabilities | null>(null);
  const [cooldownUntil, setCooldownUntil] = useState(0);
  const [cooldown, setCooldown] = useState(0);
  const [limitNotice, setLimitNotice] = useState('');
  const composition = useRef<{ field: 'title' | 'body'; base: string } | null>(null);
  const [revision, setRevision] = useState(0);
  const [title, setTitle] = useState('');
  const [body, setBody] = useState('');
  const [error, setError] = useState('');
  const [invalid, setInvalid] = useState<'title' | 'body' | null>(null);
  const [submitted, setSubmitted] = useState<Ticket | null>(null);
  const [attachment, setAttachment] = useState<Screenshot | null>(null);
  const [acknowledged, setAcknowledged] = useState(false);
  const [preview, setPreview] = useState('');
  const [fileBusy, setFileBusy] = useState(false);
  const [fileError, setFileError] = useState('');
  const fileRevision = useRef(0);
  const fileRef = useRef<HTMLInputElement>(null);
  const [busy, setBusy] = useState(false);
  const titleRef = useRef<HTMLInputElement>(null);
  const bodyRef = useRef<HTMLTextAreaElement>(null);
  // A guest draft stays in this component through its first login. Parent remounts on logout/account switches.
  useEffect(() => {
    if (!owner) { setCapability('guest'); setPolicy(null); return; }
    let active = true;
    setCapability('loading');
    supportApi.capabilities().then(value => {
      if (active) {
        setPolicy(checkedPolicy(value) ? value : null);
        setCapability(checkedPolicy(value) ? value.textEnabled ? 'enabled' : 'disabled' : 'error');
      }
    }).catch(() => { if (active) setCapability('error'); });
    return () => { active = false; };
  }, [owner, revision]);
  useEffect(() => {
    if (!owner) return;
    const refresh = () => setRevision(value => value + 1);
    window.addEventListener('focus', refresh);
    return () => window.removeEventListener('focus', refresh);
  }, [owner]);
  useEffect(() => {
    if (!cooldownUntil) return;
    const update = () => {
      const remaining = Math.max(0, Math.ceil((cooldownUntil - Date.now()) / 1000));
      setCooldown(remaining);
      if (!remaining) { setCooldownUntil(0); setError(''); }
    };
    update();
    const timer = window.setInterval(update, 1000);
    return () => window.clearInterval(timer);
  }, [cooldownUntil]);
  const limits = (owner ? policy?.limits?.[input.category] : undefined) ?? normalLimits[input.category] ?? normalLimits.BUG;
  const writeLimits = owner && policy?.writeLimits ? policy.writeLimits : normalWriteLimits;
  const titleCount = textCount(title);
  const bodyCount = textCount(body);
  function edit(field: 'title' | 'body', value: string, finished = false) {
    const old = field === 'title' ? title : body;
    const maximum = field === 'title' ? limits.titleMax : limits.bodyMax;
    const inComposition = composition.current?.field === field;
    const accepted = inComposition && !finished ? boundComposition(value, composition.current!.base, maximum) : limitTextEdit(inComposition ? composition.current!.base : old, value, maximum);
    if (!inComposition || finished) {
      setLimitNotice(accepted !== value ? `${field === 'title' ? '제목' : '내용'}은 ${maximum.toLocaleString('ko-KR')}자까지 작성할 수 있습니다.` : '');
    }
    if (field === 'title') setTitle(accepted); else setBody(accepted);
    if (invalid === field) { setInvalid(null); setError(''); }
    return accepted;
  }
  function finishComposition(field: 'title' | 'body', element: HTMLInputElement | HTMLTextAreaElement) {
    element.value = edit(field, element.value, true);
    composition.current = null;
  }
  const enabled = capability === 'enabled';
  const attachmentsEnabled = enabled && policy?.attachments === true;
  const attachmentAccess = useRef(false);
  attachmentAccess.current = attachmentsEnabled;
  useEffect(() => {
    const generation = fileRevision;
    if (!attachmentsEnabled) { generation.current++; setFileBusy(false); }
    return () => { generation.current++; };
  }, [attachmentsEnabled]);
  useEffect(() => {
    if (!attachment) { setPreview(''); return; }
    const url = URL.createObjectURL(attachment.blob);
    setPreview(url);
    return () => URL.revokeObjectURL(url);
  }, [attachment]);
  async function chooseFile(file?: File) {
    const revision = ++fileRevision.current;
    setFileError('');
    setAcknowledged(false);
    setAttachment(null);
    if (fileRef.current) fileRef.current.value = '';
    setFileBusy(false);
    if (!file) return;
    setFileBusy(true);
    try {
      const image = await readAttachment(file);
      if (revision === fileRevision.current && attachmentAccess.current) setAttachment(image);
    } catch {
      if (revision === fileRevision.current) setFileError('JPEG(.jpg, .jpeg) 또는 PNG(.png) 이미지를 선택해 주세요. 640KiB 이하, 가로·세로 각각 2,048픽셀까지 첨부할 수 있습니다.');
    } finally { if (revision === fileRevision.current) setFileBusy(false); }
  }
  const ready = capability === 'enabled' || capability === 'disabled';
  const showText = capability !== 'disabled' || !!title || !!body;
  const hint = hints[input.category] ?? hints.BUG;
  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!owner || busy || fileBusy || !ready || cooldown > 0) return;
    if (attachment !== null && !attachmentsEnabled) { setError('파일 첨부 권한을 다시 확인해 주세요. 첨부를 삭제한 뒤에는 파일 없이 접수할 수 있습니다.'); return; }
    if (attachment && !acknowledged) { setError('이미지에서 개인정보를 지웠는지 확인해 주세요.'); return; }
    const target = safeSupportTarget(input.service, input.page);
    if (target.service !== input.service || target.page !== input.page || !Object.hasOwn(categories, input.category) || !Object.hasOwn(problemsForCategory(input.category), input.problem)) {
      setError('문의 종류와 대상을 다시 선택해 주세요');
      return;
    }
    if (enabled && (titleCount < 5 || titleCount > limits.titleMax)) {
      setError(`제목은 앞뒤 공백을 제외하고 5~${limits.titleMax}자로 작성해 주세요`);
      setInvalid('title');
      titleRef.current?.focus();
      return;
    }
    if (enabled && (bodyCount < 10 || bodyCount > limits.bodyMax)) {
      setError(`내용은 앞뒤 공백을 제외하고 10~${limits.bodyMax.toLocaleString('ko-KR')}자로 작성해 주세요`);
      setInvalid('body');
      bodyRef.current?.focus();
      return;
    }
    setBusy(true);
    setError('');
    setInvalid(null);
    try {
      const result = await supportApi.submit(enabled ? { ...input, title: title.trim(), body: body.trim(), ...(attachmentsEnabled && attachment !== null ? { screenshotBase64: attachment.base64, screenshotExtension: attachment.extension } : {}) } : input);
      setTitle('');
      setBody('');
      setAttachment(null);
      setSubmitted(result);
    } catch (error) {
      const forbidden = (error as { response?: { status?: number } })?.response?.status === 403;
      const invalidImage = attachment !== null && (error as { response?: { status?: number; data?: { error?: { code?: string } } } })?.response?.status === 400 && (error as { response?: { data?: { error?: { code?: string } } } })?.response?.data?.error?.code === 'SUPPORT_INVALID';
      setError(invalidImage ? '이미지의 형식과 첨부 권한을 확인해 주세요. 첨부를 삭제한 뒤 파일 없이 다시 접수할 수 있습니다. 작성한 글은 그대로 남아 있습니다.' : forbidden ? '접수 권한이 바뀌었습니다. 설정을 다시 확인한 뒤 첨부를 삭제하거나 다시 접수해 주세요. 작성한 글은 그대로 남아 있습니다.' : supportError(error));
      if (forbidden || invalidImage) setRevision(value => value + 1);
      const status = (error as { response?: { status?: number } })?.response?.status;
      const seconds = status === 429 ? retryAfterSeconds(error) : null;
      if (seconds) { setCooldown(seconds); setCooldownUntil(Date.now() + seconds * 1000); }
    }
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
        <div className="support-field-heading"><label htmlFor="support-title">제목</label><span id="support-title-count" className={titleCount > limits.titleMax ? 'is-over' : ''} aria-live="polite">5자 이상 · {titleCount} / {limits.titleMax}자</span></div>
        <input id="support-title" ref={titleRef} required value={title} onChange={event => edit('title', event.target.value)} onCompositionStart={() => { composition.current = { field: 'title', base: title }; }} onCompositionEnd={event => finishComposition('title', event.currentTarget)} placeholder={hint.title} autoComplete="off" disabled={busy} readOnly={capability === 'disabled'} aria-invalid={invalid === 'title' || titleCount > limits.titleMax} aria-describedby={`support-title-count${invalid === 'title' ? ' support-validation' : ''}`} />
      </div>
      <div className="support-field support-body-field">
        <div className="support-field-heading"><label htmlFor="support-body">내용</label><span id="support-body-count" className={bodyCount > limits.bodyMax ? 'is-over' : ''} aria-live="polite">10자 이상 · {bodyCount.toLocaleString('ko-KR')} / {limits.bodyMax.toLocaleString('ko-KR')}자</span></div>
        <textarea id="support-body" ref={bodyRef} required rows={7} value={body} onChange={event => edit('body', event.target.value)} onCompositionStart={() => { composition.current = { field: 'body', base: body }; }} onCompositionEnd={event => finishComposition('body', event.currentTarget)} placeholder={hint.body} disabled={busy} readOnly={capability === 'disabled'} aria-invalid={invalid === 'body' || bodyCount > limits.bodyMax} aria-describedby={`support-body-count support-privacy${invalid === 'body' ? ' support-validation' : ''}`} />
      </div>
    </div>}
    {limitNotice && <p className="support-limit-notice" role="status">{limitNotice}</p>}
    {(titleCount > limits.titleMax || bodyCount > limits.bodyMax) && <p className="support-error">문의 종류나 작성 한도가 바뀌었습니다. 글자 수를 줄여 접수해 주세요. 작성한 글은 지워지지 않습니다.</p>}
    {error && <p className="support-error" id="support-validation" role="alert">{error}</p>}
    {capability === 'disabled' && <p className="support-notice">현재는 선택한 항목만 접수합니다. 직접 작성한 글이나 파일은 보낼 수 없습니다.{(title || body) && ' 작성한 글은 전송되지 않습니다.'}</p>}
    {(attachmentsEnabled || attachment !== null) && <section className="support-field" aria-label="첨부할 이미지">
      <label htmlFor="support-file">이미지 첨부</label>
      <p>JPEG(.jpg, .jpeg) 또는 PNG(.png) 이미지 1개를 첨부할 수 있습니다. 640KiB 이하, 가로·세로 각각 2,048픽셀까지 지원합니다. 텍스트 파일은 지원하지 않습니다.</p>
      <input id="support-file" ref={fileRef} type="file" accept=".jpg,.jpeg,.png,image/jpeg,image/png" disabled={busy || !attachmentsEnabled} onChange={event => { void chooseFile(event.target.files?.[0]); }} />
      {fileBusy && <p role="status">이미지를 확인하는 중…</p>}
      {fileError && <p role="alert">{fileError}</p>}
      {attachment !== null && <>
        {preview && <img className="support-screenshot" src={preview} alt="첨부할 이미지 미리보기" />}
        <p>이미지 1개{!attachmentsEnabled && ' · 현재 첨부할 수 없습니다.'}</p>
        <label className="support-checkbox"><input type="checkbox" disabled={busy} checked={acknowledged} onChange={event => setAcknowledged(event.target.checked)} />이미지에 보이는 이름, 연락처 등 개인정보를 지웠습니다</label>
        <button type="button" disabled={busy} onClick={() => { fileRevision.current++; setAttachment(null); setAcknowledged(false); setFileBusy(false); setFileError(''); if (fileRef.current) fileRef.current.value = ''; }}>첨부 삭제</button>
      </>}
    </section>}
    <p className="support-privacy" id="support-privacy"><LockIcon />문의와 답변은 비공개입니다. 개인정보와 연락처, 인터넷 주소, HTML은 적지 마세요. {attachmentsEnabled ? '이미지에서도 개인정보를 지운 뒤 첨부해 주세요.' : '이미지 첨부는 허용된 계정만 사용할 수 있습니다. 이미지가 필요하면 문의 내용에 첨부 권한을 요청해 주세요.'}</p>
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
    <p className="support-write-limits">{owner && !policy ? '계정별 접수 한도를 확인한 뒤 접수할 수 있습니다.' : <>접수 한도: 1분 {writeLimits.minute}건 · 1시간 {writeLimits.hour}건 · 하루 {writeLimits.day}건{!owner && ' · 로그인 후 계정별 한도를 확인합니다.'}</>}</p>
    {cooldown > 0 && <p className="support-cooldown" role="status">{waitDuration(cooldown)} 뒤 다시 접수할 수 있습니다. 작성한 글은 그대로 남아 있습니다.</p>}
    <div className="support-submit-row">
      {owner ? <><p>답변은 내 문의에서 확인할 수 있습니다.<br />같은 내용은 10분 뒤 다시 접수할 수 있습니다.</p><button className="support-primary" disabled={busy || fileBusy || !ready || cooldown > 0 || (attachment !== null && (!attachmentsEnabled || !acknowledged))}>{busy ? '접수 중…' : '문의 접수하기'}<span aria-hidden="true">→</span></button></> : <SupportLogin draft />}
    </div>
  </form>;
}

export function LockIcon() {
  return <svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true"><rect x="4" y="8" width="12" height="9" rx="2" /><path d="M6.5 8V5a3.5 3.5 0 0 1 7 0v3M10 11v3" /></svg>;
}
