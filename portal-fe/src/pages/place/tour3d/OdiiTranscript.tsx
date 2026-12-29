import { odiiCopy } from './odii-copy';
import type { GuideLang } from './regionLabel';
import { useEffect, useState } from 'react';
import availableSites from './odii-available.json';
import type { TourPoint } from './types';
import { odiiWidgetUrl } from './odii-url';
const SOURCE = 'https://www.data.go.kr/data/15101971/openapi.do';
export function matchingTranscript(data: unknown, siteId: string, point: TourPoint, en: boolean, lang: GuideLang = en ? 'en' : 'ko'): string | null {
  const localized = lang === 'ja' || lang === 'zh-CN';
  const href = en ? point.audioUrlEn : point.audioUrl;
  if ((!localized && !odiiWidgetUrl(href, en)) || !data || typeof data !== 'object') return null;
  const record = data as Record<string, unknown>;
  if (record.siteId !== siteId || record.source !== SOURCE || !Array.isArray(record.stories)) return null;
  const url = !localized ? new URL(href!) : null;
  const matches = record.stories.filter(story => story && story.pointId === point.id && story.lang === lang && (localized ? story.published === true && /^\d+$/.test(story.tlid) && /^\d+$/.test(story.slid) : story.tlid === url!.searchParams.get('tlid') && story.slid === url!.searchParams.get('slid')));
  return matches.length === 1 && typeof matches[0].text === 'string' && matches[0].text.trim() ? matches[0].text : null;
}
export default function OdiiTranscript({ siteId, point, en, lang = en ? 'en' : 'ko' }: { siteId: string; point: TourPoint; en: boolean; lang?: GuideLang }) {
  const [open, setOpen] = useState(false);
  const [text, setText] = useState<string | null>(null);
  const [pending, setPending] = useState(false);
  useEffect(() => {
    if (!open || !(availableSites as readonly string[]).includes(siteId) || !/^[a-zA-Z0-9_-]+$/.test(siteId)) return;
    const controller = new AbortController();
    setText(null); setPending(true);
    void (async () => {
      try {
        const response = await fetch(`/dioramas/odii/${siteId}.json`, { signal: controller.signal });
        if (!response.ok) return;
        const value = matchingTranscript(await response.json(), siteId, point, en, lang);
        if (!controller.signal.aborted) setText(value);
      } catch { /* Optional transcript unavailable. */ }
      finally { if (!controller.signal.aborted) setPending(false); }
    })();
    return () => controller.abort();
  }, [open, siteId, point, en, lang]);
  return <details className="tour3d-transcript" onToggle={event => setOpen(event.currentTarget.open)}>
    <summary>{en ? odiiCopy('Read the official Odii transcript', lang) : '오디 공식 해설 글 읽기'}</summary>
    {open && <>{pending ? <p role="status">{en ? odiiCopy('Loading transcript…', lang) : '해설 글을 불러오는 중…'}</p> : <p>{text ?? (en ? odiiCopy('A matching official transcript is not available.', lang) : '이 해설에 맞는 공식 글을 제공할 수 없습니다.')}</p>}
    {text && <a href={SOURCE} target="_blank" rel="noopener noreferrer">{en ? odiiCopy('Source: Korea Tourism Organization · Odii', lang) : '출처: 한국관광공사 · 오디'}</a>}</>}
  </details>;
}
