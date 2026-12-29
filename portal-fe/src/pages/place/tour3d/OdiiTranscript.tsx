import { useEffect, useState } from 'react';
import type { TourPoint } from './types';
import { odiiWidgetUrl } from './odii-url';
const SOURCE = 'https://www.data.go.kr/data/15101971/openapi.do';
export function matchingTranscript(data: unknown, siteId: string, point: TourPoint, en: boolean): string | null {
  const href = en ? point.audioUrlEn : point.audioUrl;
  if (!odiiWidgetUrl(href, en) || !data || typeof data !== 'object') return null;
  const record = data as Record<string, unknown>;
  if (record.siteId !== siteId || record.source !== SOURCE || !Array.isArray(record.stories)) return null;
  const url = new URL(href!);
  const matches = record.stories.filter(story => story && story.pointId === point.id && story.lang === (en ? 'en' : 'ko') && story.tlid === url.searchParams.get('tlid') && story.slid === url.searchParams.get('slid'));
  return matches.length === 1 && typeof matches[0].text === 'string' && matches[0].text.trim() ? matches[0].text : null;
}
export default function OdiiTranscript({ siteId, point, en }: { siteId: string; point: TourPoint; en: boolean }) {
  const [open, setOpen] = useState(false);
  const [text, setText] = useState<string | null>(null);
  const [pending, setPending] = useState(false);
  useEffect(() => {
    if (!open || !/^[a-zA-Z0-9_-]+$/.test(siteId)) return;
    const controller = new AbortController();
    setText(null); setPending(true);
    void (async () => {
      try {
        const availability = await fetch('/dioramas/odii-available.json', { signal: controller.signal });
        if (!availability.ok) return;
        const ids: unknown = await availability.json();
        if (!Array.isArray(ids) || !ids.includes(siteId)) return;
        const response = await fetch(`/dioramas/odii/${siteId}.json`, { signal: controller.signal });
        if (!response.ok) return;
        const value = matchingTranscript(await response.json(), siteId, point, en);
        if (!controller.signal.aborted) setText(value);
      } catch { /* Optional transcript unavailable. */ }
      finally { if (!controller.signal.aborted) setPending(false); }
    })();
    return () => controller.abort();
  }, [open, siteId, point, en]);
  return <details className="tour3d-transcript" onToggle={event => setOpen(event.currentTarget.open)}>
    <summary>{en ? 'Read the official Odii transcript' : '오디 공식 해설 글 읽기'}</summary>
    {open && <>{pending ? <p role="status">{en ? 'Loading transcript…' : '해설 글을 불러오는 중…'}</p> : <p>{text ?? (en ? 'A matching official transcript is not available.' : '이 해설에 맞는 공식 글을 제공할 수 없습니다.')}</p>}
    {text && <a href={SOURCE} target="_blank" rel="noopener noreferrer">{en ? 'Source: Korea Tourism Organization · Odii' : '출처: 한국관광공사 · 오디'}</a>}</>}
  </details>;
}
