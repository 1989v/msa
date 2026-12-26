import { useEffect, useRef, useState } from 'react';
import { useParams } from 'react-router-dom';
import './CommentThreadReplies.css';
import type { BlogCommentNode } from '../../api/blogApi';
import { formatDate } from './PostCard';

interface Props {
  comments: BlogCommentNode[];
  loggedIn: boolean;
  needsDisplayName: boolean;
  busy: boolean;
  error: string | null;
  onSubmit: (input: { parentId: number | null; body: string; displayName?: string }) => void;
  onEdit: (id: number, body: string) => void;
  onDelete: (id: number) => void;
  onRequireLogin: () => void;
}

/**
 * 댓글 스레드 — 대댓글은 1단계까지 (ADR-0072).
 *
 * 삭제·숨김 댓글도 자리를 남긴다. 빼 버리면 대댓글이 부모를 잃고 대화의 맥락이 끊긴다.
 */
export default function CommentThread(props: Props) {
  const { slug } = useParams<{ slug: string }>();
  // Cached post navigation can reuse this component without a loading screen.
  return <CommentThreadComposer key={JSON.stringify([slug, props.loggedIn])} {...props} />;
}

function CommentThreadComposer({
  comments,
  loggedIn,
  needsDisplayName,
  busy,
  error,
  onSubmit,
  onEdit,
  onDelete,
  onRequireLogin,
}: Props) {
  const [body, setBody] = useState('');
  const [displayName, setDisplayName] = useState('');
  const [replyTo, setReplyTo] = useState<number | null>(null);
  const [replyDrafts, setReplyDrafts] = useState<Record<number, string>>({});
  const [collapsed, setCollapsed] = useState<Record<number, boolean>>({});
  const replyInput = useRef<HTMLTextAreaElement>(null);
  const [errorTarget, setErrorTarget] = useState<string | null>(null);
  const [visibleError, setVisibleError] = useState<string | null>(null);
  const [previousFeedback, setPreviousFeedback] = useState({ error, busy });
  const [pending, setPending] = useState<{ parentId: number | null; body: string; ids: number[] } | null>(null);
  const [pendingEdit, setPendingEdit] = useState<{ id: number; body: string; original: string; waiting: boolean } | null>(null);
  const [editDrafts, setEditDrafts] = useState<Record<number, string>>({});
  const [editing, setEditing] = useState<number | null>(null);
  const [editBody, setEditBody] = useState('');

  useEffect(() => {
    if (replyTo !== null) replyInput.current?.focus();
  }, [replyTo]);

  // Adjust only when feedback props change. An inherited error is not feedback
  // for a new action; a completed create also identifies repeated failures.
  if (previousFeedback.error !== error || previousFeedback.busy !== busy) {
    const changedError = previousFeedback.error !== error;
    const finishedCreate = previousFeedback.busy && !busy
      && (errorTarget === 'root' || errorTarget?.startsWith('reply-'));
    setPreviousFeedback({ error, busy });
    if (changedError && !error) {
      setVisibleError(null);
    } else if (error && errorTarget && (changedError || finishedCreate)) {
      setVisibleError(error);
      if (changedError && pendingEdit) setPendingEdit({ ...pendingEdit, waiting: false });
    }
  }

  // The callbacks return void. Only reflected server data confirms a write.
  // Consume each pending write once, retaining any draft typed after submission.
  if (pending) {
    const nodes = pending.parentId === null
      ? comments : comments.find((c) => c.id === pending.parentId)?.replies ?? [];
    if (nodes.some((c) => c.mine && c.body.trim() === pending.body.trim() && !pending.ids.includes(c.id))) {
      if (pending.parentId === null) {
        if (body === pending.body) setBody('');
      } else if (replyDrafts[pending.parentId] === pending.body) {
        setReplyDrafts({ ...replyDrafts, [pending.parentId]: '' });
      }
      setPending(null);
      setErrorTarget(null);
      setVisibleError(null);
    }
  }
  const nodes = comments.flatMap((c) => [c, ...c.replies]);
  if (pendingEdit && nodes.some((c) => c.id === pendingEdit.id && c.body.trim() === pendingEdit.body.trim() && c.body !== pendingEdit.original)) {
    if (editing === pendingEdit.id && editBody === pendingEdit.body) setEditing(null);
    if (editDrafts[pendingEdit.id] === pendingEdit.body) {
      const next = { ...editDrafts };
      delete next[pendingEdit.id];
      setEditDrafts(next);
    }
    setPendingEdit(null);
    setErrorTarget(null);
    setVisibleError(null);
  }

  const submit = (parentId: number | null, text: string) => {
    if (!loggedIn || busy || pendingEdit?.waiting || !text.trim() || (needsDisplayName && !displayName.trim())) return;
    const nodes = parentId === null ? comments : comments.find((c) => c.id === parentId)?.replies ?? [];
    setPending({ parentId, body: text, ids: nodes.map((c) => c.id) });
    setVisibleError(null);
    setErrorTarget(parentId === null ? 'root' : `reply-${parentId}`);
    onSubmit({ parentId, body: text, displayName: needsDisplayName ? displayName : undefined });
  };

  const showError = (target: string) => visibleError && errorTarget === target
    ? <p className="blog-error" role="alert">{visibleError} 작성한 내용은 남아 있습니다. 다시 제출해 주세요.</p> : null;

  const total = comments.reduce((sum, c) => sum + 1 + c.replies.length, 0);

  const renderNode = (comment: BlogCommentNode, isReply: boolean) => {
    const removed = comment.status !== 'VISIBLE';
    return (
      <div key={comment.id}>
        <article id={`blog-comment-${comment.id}`} tabIndex={-1} className={`blog-comment${isReply ? ' blog-comment--reply' : ''}`}>
          <div className="blog-comment__head">
            <span className="blog-comment__author">{comment.author.displayName}</span>
            <span className="kh-mono">{formatDate(comment.createdAt)}</span>
          </div>
          {loggedIn && comment.mine && !removed && editing === comment.id ? (
            <>
              <textarea
                className="blog-textarea"
                aria-label="댓글 수정"
                maxLength={2000}
                value={editBody}
                onChange={(e) => {
                  setEditBody(e.target.value);
                  setEditDrafts((drafts) => ({ ...drafts, [comment.id]: e.target.value }));
                }}
              />
              {showError(`edit-${comment.id}`)}
              <div className="blog-comment__tools">
                <button
                  type="button"
                  className="blog-linkbtn"
                  disabled={busy || !!pendingEdit?.waiting || !editBody.trim() || editBody.trim() === comment.body.trim()}
                  onClick={() => {
                    if (busy || pendingEdit?.waiting || !editBody.trim() || editBody.trim() === comment.body.trim()) return;
                    setPendingEdit({ id: comment.id, body: editBody, original: comment.body, waiting: true });
                    setVisibleError(null);
                    setErrorTarget(`edit-${comment.id}`);
                    onEdit(comment.id, editBody);
                  }}
                >
                  저장
                </button>
                <button type="button" className="blog-linkbtn" onClick={() => {
                  if (!pendingEdit?.waiting || pendingEdit.id !== comment.id) {
                    setEditDrafts((drafts) => {
                      const next = { ...drafts };
                      delete next[comment.id];
                      return next;
                    });
                  }
                  setEditing(null);
                }}>
                  취소
                </button>
              </div>
            </>
          ) : (
            <p className={`blog-comment__body${removed ? ' is-removed' : ''}`}>{comment.body}</p>
          )}
          {!removed && editing !== comment.id && (
            <div className="blog-comment__tools">
              {!isReply && (
                <button
                  type="button"
                  className="blog-linkbtn"
                  onClick={() => {
                    if (!loggedIn) return onRequireLogin();
                    setReplyTo(replyTo === comment.id ? null : comment.id);
                    setCollapsed((value) => ({ ...value, [comment.id]: false }));
                  }}
                >
                  답글
                </button>
              )}
              {loggedIn && comment.mine && (
                <>
                  <button
                    type="button"
                    className="blog-linkbtn"
                    onClick={() => {
                      setEditing(comment.id);
                      setEditBody(editDrafts[comment.id] ?? comment.body);
                    }}
                  >
                    수정
                  </button>
                  <button
                    type="button"
                    className="blog-linkbtn"
                    disabled={busy || !!pendingEdit?.waiting}
                    onClick={() => { setVisibleError(null); setErrorTarget('delete'); onDelete(comment.id); }}
                  >
                    삭제
                  </button>
                </>
              )}
            </div>
          )}
        </article>
        {loggedIn && !removed && replyTo === comment.id && (
          <div className="blog-comment blog-comment--reply">
            {needsDisplayName && <label htmlFor="blog-comment-display-name">위의 표시할 이름을 입력해 주세요.</label>}
            <p className="blog-replies__context">{comment.author.displayName}의 댓글에 답글 남기기</p>
            <textarea
              ref={replyInput}
              aria-label={`${comment.author.displayName}의 댓글에 답글`}
              maxLength={2000}
              className="blog-textarea"
              placeholder="답글을 남겨 주세요"
              value={replyDrafts[comment.id] ?? ''}
              onChange={(e) => setReplyDrafts({ ...replyDrafts, [comment.id]: e.target.value })}
            />
            {showError(`reply-${comment.id}`)}
            <div className="blog-actions">
              <button
                type="button"
                className="blog-btn"
                disabled={busy || !!pendingEdit?.waiting || !(replyDrafts[comment.id] ?? '').trim() || (needsDisplayName && !displayName.trim())}
                onClick={() => submit(comment.id, replyDrafts[comment.id] ?? '')}
              >
                답글 남기기
              </button>
              <button type="button" className="blog-linkbtn" onClick={() => {
                setReplyTo(null);
                document.getElementById(`blog-comment-${comment.id}`)?.focus();
              }}>댓글로 돌아가기</button>
            </div>
          </div>
        )}
        {!isReply && comment.replies.length > 0 && (
          <>
            <button type="button" className="blog-linkbtn blog-replies__toggle"
              aria-expanded={!collapsed[comment.id]} aria-controls={`blog-replies-${comment.id}`}
              onClick={() => setCollapsed({ ...collapsed, [comment.id]: !collapsed[comment.id] })}>
              답글 {comment.replies.length}개 {collapsed[comment.id] ? '펼치기' : '접기'}
            </button>
            <div id={`blog-replies-${comment.id}`} hidden={!!collapsed[comment.id]}>
              {comment.replies.map((reply) => renderNode(reply, true))}
            </div>
          </>
        )}
      </div>
    );
  };

  return (
    <section className="blog-comments" aria-label="댓글">
      <h2 className="kh-section-label">댓글 {total}</h2>

      {loggedIn ? (
        <div className="blog-field">
          {needsDisplayName && (
            <input
              className="blog-input"
              id="blog-comment-display-name"
              aria-label="표시할 이름"
              placeholder="표시할 이름 (한 번만 정합니다)"
              value={displayName}
              maxLength={40}
              onChange={(e) => setDisplayName(e.target.value)}
            />
          )}
          <textarea
            className="blog-textarea"
            aria-label="댓글 내용"
            placeholder="댓글을 남겨 주세요"
            value={body}
            maxLength={2000}
            onChange={(e) => setBody(e.target.value)}
          />
          {showError('root')}
          {visibleError && errorTarget === 'delete' && <p className="blog-error" role="alert">{visibleError}</p>}
          <div className="blog-actions">
            <button
              type="button"
              className="blog-btn"
              disabled={busy || !!pendingEdit?.waiting || !body.trim() || (needsDisplayName && !displayName.trim())}
              onClick={() => submit(null, body)}
            >
              등록
            </button>
          </div>
        </div>
      ) : (
        /* 좋아요·평점과 달리 댓글만 로그인을 요구한다 — 이유를 화면에서 밝혀 둔다 */
        <p className="blog-status">
          댓글은 로그인 후 남길 수 있습니다.{' '}
          <button type="button" className="blog-linkbtn" onClick={onRequireLogin}>
            로그인
          </button>
        </p>
      )}

      {comments.map((comment) => renderNode(comment, false))}
    </section>
  );
}
