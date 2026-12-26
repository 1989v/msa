import { useEffect, useState } from 'react';

/** Measures the published markdown only; comments and related content do not extend reading. */
export default function ReadingProgress() {
  const [ratio, setRatio] = useState(0);
  const [scrollable, setScrollable] = useState(false);

  useEffect(() => {
    let frame = 0;
    const measure = () => {
      frame = 0;
      const body = document.querySelector<HTMLElement>('[data-blog-reading-body]');
      if (!body) {
        setScrollable(false);
        return;
      }
      const rect = body.getBoundingClientRect();
      const start = rect.top + window.scrollY;
      const span = rect.height - window.innerHeight;
      if (span <= 0) {
        setScrollable(false);
        return;
      }
      setScrollable(true);
      setRatio(Math.min(1, Math.max(0, (window.scrollY - start) / span)));
    };
    const schedule = () => {
      if (frame === 0) frame = window.requestAnimationFrame(measure);
    };

    measure();
    window.addEventListener('scroll', schedule, { passive: true });
    window.addEventListener('resize', schedule);
    // 본문은 마크다운을 그린 뒤에야 길이가 정해진다 — 첫 계산이 그보다 빠르면
    // 스크롤할 것이 없다고 잘못 판단한다. 문서 크기 변화를 직접 본다.
    const observer = new ResizeObserver(schedule);
    observer.observe(document.body);
    const body = document.querySelector('[data-blog-reading-body]');
    if (body) observer.observe(body);

    return () => {
      if (frame !== 0) window.cancelAnimationFrame(frame);
      window.removeEventListener('scroll', schedule);
      window.removeEventListener('resize', schedule);
      observer.disconnect();
    };
  }, []);

  if (!scrollable) return null;

  const percent = Math.round(ratio * 100);
  return (
    <div
      className="blog-progress"
      role="progressbar"
      aria-label="읽은 분량"
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={percent}
    >
      <div className="blog-progress__fill" style={{ transform: `scaleX(${ratio})` }} />
    </div>
  );
}
