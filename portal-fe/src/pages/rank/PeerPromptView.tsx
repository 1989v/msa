import { useId, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQueryClient } from '@tanstack/react-query';
import { promptDomains, removePeerPrompt, removePeerReview, reviewLabel, promptTags, type PromptTag, type PeerReview, type PromptDetail } from '../../api/peerPromptsApi';
import { blogErrorMessage } from '../../api/blogApi';
import { useAuth } from '../../auth/useAuth';
import { PEER_ORIGIN, peerLoginHref } from './peerPromptLinks';
import { PeerReviewForm } from './PeerPromptForms';
import './PeerPromptReader.css';

export default function PeerPromptView({ detail }: { detail: PromptDetail }) {
  const { summary, content, reviews, myReview } = detail;
  const { isLoggedIn } = useAuth();
  const client = useQueryClient();
  const navigate = useNavigate();
  const [notice, setNotice] = useState('');
  const [busy, setBusy] = useState(false);
  const [confirmRemove, setConfirmRemove] = useState(false);
  const [reviewQuery, setReviewQuery] = useState('');
  const reviewsId = useId();
  const reviewSearchId = useId();
  const reviewHelpId = useId();
  const separateMyReview = myReview && !reviews.some((review) => review.mine) ? myReview : null;
  const query = reviewQuery.trim().toLocaleLowerCase();
  const matches = (review: PeerReview) => [review.reviewerName, review.content.reviewerDomain, review.content.reviewerRole, review.content.worked, review.content.limitations, review.content.context].some((text) => text.toLocaleLowerCase().includes(query));
  const matchingReviews = reviews.filter(matches);
  const matchingMyReview = separateMyReview && matches(separateMyReview) ? separateMyReview : null;
  const loadedReviewCount = reviews.length + (separateMyReview ? 1 : 0);
  const matchingReviewCount = matchingReviews.length + (matchingMyReview ? 1 : 0);
  const url = `${PEER_ORIGIN}/prompts/${summary.id}`;
  const refresh = async () => { await client.invalidateQueries({ queryKey: ['peer-prompt'] }); await client.invalidateQueries({ queryKey: ['peer-prompts'] }); };
  async function remove(reviewId?: number) {
    setBusy(true); setNotice('');
    try { if (reviewId) { await removePeerReview(summary.id, reviewId); await refresh(); } else { await removePeerPrompt(summary.id); await refresh(); navigate('/prompts'); } }
    catch (err) { setNotice(blogErrorMessage(err, '삭제하지 못했습니다.')); }
    finally { setBusy(false); }
  }
  return <>
    <article className="peer-panel">
      <p className="peer-note">{promptDomains[summary.domain]} · {summary.authorName} · {new Date(summary.createdAt).toLocaleDateString('ko-KR')}</p>
      <div className="peer-detail-title"><h2>{summary.title}</h2><div className="peer-badges">{(summary.tags ?? []).filter(tag => tag in promptTags).map(tag => <span key={tag}>{promptTags[tag as PromptTag]}</span>)}</div></div><p>{reviewLabel(summary)}</p>
      <a className="peer-reader-review-link" href={`#${reviewsId}`}>동료 리뷰로 이동</a>
      <h3>업무 목적</h3><p className="peer-prewrap">{content.purpose}</p>
      <h3>모델 · 사용 맥락</h3><p className="peer-prewrap">{content.modelContext}</p>
      <PromptReader key={`${summary.id}:${content.promptText}`} text={content.promptText} url={url} />
      <p className="peer-note">고정 주소: <a href={url}>{url}</a></p>
      <div className="peer-actions"><a href={`mailto:1989v@naver.com?subject=${encodeURIComponent('프롬프트 게시물 신고')}&body=${encodeURIComponent(`게시물: ${url}\n신고 사유: `)}`}>게시물·리뷰 신고</a>{summary.mine && <button className="kh-button kh-button-ghost" disabled={busy} onClick={() => setConfirmRemove(true)}>내 프롬프트 삭제</button>}</div>
      {confirmRemove && <div role="alert"><p>원문과 리뷰를 공개 목록에서 내립니다. 삭제할까요?</p><button className="kh-button kh-button-ghost" disabled={busy} onClick={() => void remove()}>삭제 확인</button><button className="kh-button kh-button-ghost" disabled={busy} onClick={() => setConfirmRemove(false)}>취소</button></div>}
    </article>
    {notice && <p role="status">{notice}</p>}
    <section className="peer-panel peer-reader-reviews" id={reviewsId} tabIndex={-1} aria-labelledby={`${reviewsId}-title`}><h2 id={`${reviewsId}-title`}>동료 리뷰 {summary.reviewCount}개</h2><p className="peer-note">분야·역할은 리뷰어 본인의 설명이며 검증된 전문가 자격이 아닙니다. 사용 환경에 따라 결과가 달라집니다.</p>
      {loadedReviewCount > 0 && <><div className="peer-reader-search">
        <label className="peer-field" htmlFor={reviewSearchId}>리뷰에서 검색<input id={reviewSearchId} type="search" autoComplete="off" value={reviewQuery} onChange={(event) => setReviewQuery(event.target.value)} aria-describedby={reviewHelpId} /></label>
        <button className="kh-button kh-button-ghost" disabled={!reviewQuery} onClick={() => setReviewQuery('')}>검색어 지우기</button>
      </div>
      <p className="peer-note" id={reviewHelpId}>리뷰어 이름, 분야, 역할, 유용했던 점, 한계, 테스트 맥락에서 찾습니다. 검색은 불러온 리뷰에만 적용됩니다.</p>
      <p className="peer-note" role="status">불러온 리뷰 {loadedReviewCount}개 중 {matchingReviewCount}개 표시</p></>}
      {loadedReviewCount === 0 && <p>아직 리뷰가 없습니다. 직접 사용한 맥락과 한계를 남겨주세요.</p>}
      {loadedReviewCount > 0 && matchingReviewCount === 0 && <p>검색어와 일치하는 리뷰가 없습니다.</p>}
      {summary.reviewCount > reviews.length && <p>최근 리뷰 {reviews.length}개를 불러왔습니다. 평점은 전체 {summary.reviewCount}개를 반영합니다.</p>}
      {matchingReviews.map((review) => <Review key={review.id} review={review} busy={busy} onRemove={() => void remove(review.id)} />)}
      {matchingMyReview && <><h3>이전에 작성한 내 리뷰</h3><Review review={matchingMyReview} busy={busy} onRemove={() => void remove(matchingMyReview.id)} /></>}
    </section>
    {summary.mine ? <p>작성자는 자신의 프롬프트를 평가할 수 없습니다.</p> : isLoggedIn ? <PeerReviewForm key={myReview?.id ?? 'new'} detail={detail} onSaved={refresh} /> : <a href={peerLoginHref()}>로그인하고 리뷰 남기기</a>}
  </>;
}

function PromptReader({ text, url }: { text: string; url: string }) {
  const [expanded, setExpanded] = useState(false);
  const [copyFeedback, setCopyFeedback] = useState<{ label: string; text: string; failed: boolean } | null>(null);
  const copyAttempt = useRef(0);
  const promptId = useId();
  const manualId = useId();
  const manualHelpId = useId();
  const preview = Array.from(text.split('\n').slice(0, 16).join('\n')).slice(0, 1200).join('');
  const longPrompt = preview.length < text.length;

  async function copy(value: string, label: string) {
    const attempt = ++copyAttempt.current;
    setCopyFeedback(null);
    try {
      await navigator.clipboard.writeText(value);
      if (attempt === copyAttempt.current) setCopyFeedback({ label, text: value, failed: false });
    } catch {
      if (attempt === copyAttempt.current) setCopyFeedback({ label, text: value, failed: true });
    }
  }

  return <div className="peer-reader">
    <div className="peer-actions"><h3>프롬프트 원문</h3><button className="kh-button kh-button-ghost" onClick={() => void copy(text, '원문')}>원문 복사</button><button className="kh-button kh-button-ghost" onClick={() => void copy(url, '링크')}>링크 복사</button></div>
    {copyFeedback && <div className="peer-reader-copy-feedback">
      <p role="status">{copyFeedback.failed ? `${copyFeedback.label} 자동 복사를 완료하지 못했습니다.` : `${copyFeedback.label} 복사를 완료했습니다.`}</p>
      {copyFeedback.failed && <>
        <p className="peer-note" id={manualHelpId}>아래 내용을 선택한 뒤 기기의 복사 메뉴나 Ctrl+C, Command+C로 복사해 주세요.</p>
        <label className="peer-field" htmlFor={manualId}>직접 복사할 {copyFeedback.label}<textarea id={manualId} readOnly value={copyFeedback.text} aria-describedby={manualHelpId} onFocus={(event) => event.currentTarget.select()} /></label>
      </>}
    </div>}
    {longPrompt && <button className="kh-button kh-button-ghost peer-reader-toggle" aria-controls={promptId} aria-expanded={expanded} onClick={() => setExpanded((value) => !value)}>{expanded ? '원문 접기' : '원문 전체 보기'}</button>}
    <pre className="peer-prompt-text peer-reader-text" id={promptId} tabIndex={0}>{longPrompt && !expanded ? `${preview}\n…` : text}</pre>
  </div>;
}

function Review({ review, busy, onRemove }: { review: PeerReview; busy: boolean; onRemove: () => void }) {
  return <article className="peer-review"><h3>{review.reviewerName} · {review.content.score} / 5</h3><p className="peer-note">{review.content.reviewerDomain} / {review.content.reviewerRole} (본인 소개) · {new Date(review.createdAt).toLocaleDateString('ko-KR')}</p>
    <dl><dt>유용했던 점</dt><dd>{review.content.worked}</dd><dt>한계 · 주의점</dt><dd>{review.content.limitations}</dd><dt>테스트 맥락</dt><dd>{review.content.context}</dd></dl>
    {review.mine && <button className="kh-button kh-button-ghost" disabled={busy} onClick={onRemove}>내 리뷰 삭제</button>}
  </article>;
}
