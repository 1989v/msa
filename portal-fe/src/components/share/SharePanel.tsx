import { useEffect, useId, useRef, useState } from 'react';
import './SharePanel.css';

const LABELS = {
  ko: {
    group: '공유',
    copy: '링크 복사',
    copied: '복사됨',
    share: '공유',
    newWindow: '새 창',
    link: '공유 링크',
    guidance: '링크를 길게 누르거나 선택한 뒤 복사해 주세요.',
    close: '닫기',
    success: '링크를 복사했습니다.',
  },
  en: {
    group: 'Share',
    copy: 'Copy link',
    copied: 'Copied',
    share: 'Share',
    newWindow: 'new window',
    link: 'Share link',
    guidance: 'Select or press and hold the link to copy it.',
    close: 'Close',
    success: 'Link copied.',
  },
} as const;

export type ShareChannel = 'copy' | 'share' | 'x' | 'linkedin';

const ALL_CHANNELS: ReadonlyArray<ShareChannel> = ['copy', 'share', 'x', 'linkedin'];

interface Props {
  /** 서버가 준 단축 주소. 노출 설정이 꺼져 있으면 null 이고, 그때는 `url` 을 쓴다 */
  shortUrl?: string | null;
  /** 단축 주소가 없을 때 쓸 주소. 비우면 현재 페이지 주소 */
  url?: string;
  title: string;
  lang?: 'ko' | 'en';
  /** 놓이는 화면의 배치 규칙을 붙일 클래스 */
  className?: string;
  /**
   * 보일 채널. 기본은 넷 다. 비공개 자료(여행 묶음)는 1:1 채널(복사·Web Share)만 준다 —
   * X·LinkedIn 은 링크를 공개 게시물로 만든다 (ADR-0107 §7)
   */
  channels?: ReadonlyArray<ShareChannel>;
  /** 채널 버튼을 누를 때마다 그 채널 이름으로 불린다(계측용) */
  onShare?: (channel: ShareChannel) => void;
}

/**
 * 공유 — 블로그 글·게임·관광지 상세가 같이 쓴다.
 *
 * 복사·Web Share·외부 공유 링크가 모두 **한 주소**를 쓴다. 단축 주소가 있으면 그것,
 * 없으면 호출자가 넘긴 canonical 주소다. 현재 주소를 그대로 복사하면 쿼리스트링·앵커가 섞여
 * 같은 글이 여러 주소로 돌아다니고, 그러면 색인도 공유 카드도 갈라진다.
 */
export default function SharePanel({
  shortUrl,
  url,
  ...props
}: Props) {
  const target = shortUrl || url || window.location.href;
  const context = JSON.stringify([target, props.title, props.lang ?? 'ko', props.channels ?? ALL_CHANNELS]);

  return <SharePanelContent key={context} {...props} target={target} />;
}

function SharePanelContent({
  target,
  title,
  lang = 'ko',
  className,
  channels = ALL_CHANNELS,
  onShare,
}: Omit<Props, 'shortUrl' | 'url'> & { target: string }) {
  const [copied, setCopied] = useState(false);
  const [fallback, setFallback] = useState(false);
  const L = LABELS[lang];
  const id = useId();
  const inputRef = useRef<HTMLInputElement>(null);
  const triggerRef = useRef<HTMLButtonElement | null>(null);
  const timerRef = useRef<number | undefined>(undefined);
  const operationRef = useRef(0);

  useEffect(() => {
    return () => {
      operationRef.current += 1;
      window.clearTimeout(timerRef.current);
    };
  }, []);

  useEffect(() => {
    if (fallback) {
      inputRef.current?.focus();
      inputRef.current?.select();
    }
  }, [fallback]);

  const begin = (trigger: HTMLButtonElement) => {
    operationRef.current += 1;
    window.clearTimeout(timerRef.current);
    setCopied(false);
    setFallback(false);
    triggerRef.current = trigger;
    return operationRef.current;
  };

  const showFallback = () => {
    setFallback(true);
    // A second click may keep the already-mounted fallback open.
    inputRef.current?.focus();
    inputRef.current?.select();
  };

  const closeFallback = () => {
    operationRef.current += 1;
    setFallback(false);
    if (triggerRef.current?.isConnected) triggerRef.current.focus();
  };

  const copy = async (operation: number) => {
    try {
      await navigator.clipboard.writeText(target);
      if (operation !== operationRef.current) return;
      setCopied(true);
      timerRef.current = window.setTimeout(() => setCopied(false), 1500);
    } catch {
      if (operation === operationRef.current) showFallback();
    }
  };

  const share = async (operation: number) => {
    try {
      const data = { title, url: target };
      if (!navigator.share || (navigator.canShare && !navigator.canShare(data))) {
        showFallback();
        return;
      }
      await navigator.share(data);
    } catch (error) {
      if (operation !== operationRef.current) return;
      if (error && typeof error === 'object' && 'name' in error && error.name === 'AbortError') return;
      showFallback();
    }
  };

  const encoded = encodeURIComponent(target);
  const encodedTitle = encodeURIComponent(title);

  return (
    <div className={`share-panel${className ? ` ${className}` : ''}`} role="group" aria-label={L.group}>
      {channels.includes('copy') && (
        <button
          type="button"
          className="share-panel__btn"
          onClick={(event) => {
            const operation = begin(event.currentTarget);
            onShare?.('copy');
            void copy(operation);
          }}
        >
          <span>{copied ? L.copied : L.copy}</span>
        </button>
      )}
      {channels.includes('share') && (
        <button
          type="button"
          className="share-panel__btn"
          onClick={(event) => {
            const operation = begin(event.currentTarget);
            onShare?.('share');
            void share(operation);
          }}
        >
          {L.share}
        </button>
      )}
      {channels.includes('x') && (
        <a
          className="share-panel__btn"
          href={`https://twitter.com/intent/tweet?url=${encoded}&text=${encodedTitle}`}
          target="_blank"
          rel="noopener noreferrer"
          aria-label={`X (${L.newWindow})`}
          onClick={() => onShare?.('x')}
        >
          X
        </a>
      )}
      {channels.includes('linkedin') && (
        <a
          className="share-panel__btn"
          href={`https://www.linkedin.com/sharing/share-offsite/?url=${encoded}`}
          target="_blank"
          rel="noopener noreferrer"
          aria-label={`LinkedIn (${L.newWindow})`}
          onClick={() => onShare?.('linkedin')}
        >
          LinkedIn
        </a>
      )}
      <span className="share-panel__status" role="status" aria-live="polite" aria-atomic="true">
        {copied ? L.success : ''}
      </span>
      {fallback && (
        <div className="share-panel__fallback" onKeyDown={(event) => {
          if (event.key === 'Escape') {
            event.preventDefault();
            event.stopPropagation();
            closeFallback();
          }
        }}>
          <label htmlFor={`${id}-link`}>{L.link}</label>
          <p id={`${id}-guidance`}>{L.guidance}</p>
          <input
            ref={inputRef}
            id={`${id}-link`}
            className="share-panel__input"
            type="text"
            value={target}
            readOnly
            aria-describedby={`${id}-guidance`}
            onFocus={(event) => event.currentTarget.select()}
          />
          <button type="button" className="share-panel__close" onClick={closeFallback}>{L.close}</button>
        </div>
      )}
    </div>
  );
}
