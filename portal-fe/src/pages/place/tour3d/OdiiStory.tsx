import { odiiCopy } from './odii-copy';
import type { GuideLang } from './regionLabel';
import { officialFallback } from './guide-locales';
import { useEffect, useState } from 'react';
import { Headphones } from 'lucide-react';
import type { TourPoint } from './types';
import availableSites from './odii-available.json';
import OdiiTranscript from './OdiiTranscript';
import { odiiWidgetUrl } from './odii-url';
function OdiiPlayer({ point, en, siteId, lang = en ? 'en' : 'ko', localizedSource }: { point: TourPoint; en: boolean; siteId?: string; lang?: GuideLang; localizedSource?: string }) {
  const [opened, setOpened] = useState('');
  const source = lang === 'ja' || lang === 'zh-CN' ? localizedSource : en ? point.audioUrlEn : point.audioUrl;
  const url = odiiWidgetUrl(source, lang);
  if (!source || !/^https:\/\/www\.odii\.kr\//.test(source)) return null;
  const identity = `${point.id}-${url}`, open = opened === identity;
  return <section className="tour3d-audio" aria-label={en ? odiiCopy('Audio guide', lang) : '음성 해설'}>
    {url && <button type="button" aria-expanded={open} onClick={() => setOpened(open ? '' : identity)}><Headphones size={17} />{en ? open ? odiiCopy('Close audio guide', lang) : odiiCopy('Listen to audio guide', lang) : open ? '음성 해설 닫기' : '음성 해설 듣기'}</button>}
    {url && !open && <small>{en ? odiiCopy('Loads the Korea Tourism Organization Odii player. Odii receives your IP, browser/device and story request, and may use cookies or browser storage. Location and autoplay are blocked.', lang) : '누르면 한국관광공사 오디에 IP 주소, 브라우저·기기 정보와 해설 요청이 전달됩니다. 오디가 쿠키나 브라우저 저장소를 사용할 수 있습니다. 위치 권한과 자동 재생은 차단됩니다.'}</small>}
    {open && url && <div className="tour3d-player"><iframe key={identity} src={url} title={en ? odiiCopy('Official Odii audio guide', lang) : '오디 공식 음성 해설'} sandbox="allow-scripts allow-same-origin" referrerPolicy="no-referrer" ref={node => { node?.setAttribute('credentialless', ''); }} allow="geolocation 'none'; autoplay 'none'" /></div>}
    {siteId && (availableSites as readonly string[]).includes(siteId) && url && <OdiiTranscript key={`${siteId}-${identity}`} siteId={siteId} point={point} en={en} lang={lang} />}
    <a aria-label={en ? odiiCopy('Listen to the guide on Odii', lang) : '오디에서 해설 듣기'} href={source} target="_blank" rel="noopener noreferrer">{en ? odiiCopy('Korea Tourism Organization · Listen on Odii', lang) : '한국관광공사 · 오디에서 해설 듣기'} ↗</a>
  </section>;
}

export function OdiiStory({ point, en, siteId, lang = en ? 'en' : 'ko' }: { point: TourPoint; en: boolean; siteId?: string; lang?: GuideLang }) {
  const [localizedSource, setLocalizedSource] = useState<{url: string; title: string; identity: string}>();
  const localized = lang === 'ja' || lang === 'zh-CN';
  const identity = `${siteId}:${point.id}:${lang}`;
  const currentSource = localizedSource?.identity === identity ? localizedSource : undefined;
  useEffect(() => {
    if (!localized || !siteId || !(availableSites as readonly string[]).includes(siteId)) return;
    const controller = new AbortController();
    void fetch(`/dioramas/odii/${siteId}.json`, {signal: controller.signal}).then(r => r.ok ? r.json() : null).then(data => {
      if (controller.signal.aborted || data?.siteId !== siteId || data?.source !== 'https://www.data.go.kr/data/15101971/openapi.do' || !Array.isArray(data.stories)) return;
      const matches = data.stories.filter((s: {pointId?: string; lang?: string; published?: boolean}) => s.pointId === point.id && s.lang === lang && s.published === true);
      if (matches.length !== 1) return;
      const story = matches[0];
      const url = `https://www.odii.kr/smarttour_web/story/detail?tlid=${story.tlid}&slid=${story.slid}&lang=${lang === 'ja' ? 'ja' : 'chs'}`;
      if (odiiWidgetUrl(url, lang)) setLocalizedSource({identity: `${siteId}:${point.id}:${lang}`, url, title: typeof story.title === 'string' ? story.title : ''});
    }).catch(() => {});
    return () => controller.abort();
  }, [localized, siteId, point.id, lang]);
  if (localized && !currentSource) return <p role="status" lang={lang}>{officialFallback[lang]}</p>;
  return <>{localized && currentSource?.title && <h4 lang={lang}>{currentSource.title}</h4>}<OdiiPlayer key={`${point.id}-${lang}-${currentSource?.url}`} point={point} en={en} siteId={siteId} lang={lang} localizedSource={currentSource?.url} /></>;
}
