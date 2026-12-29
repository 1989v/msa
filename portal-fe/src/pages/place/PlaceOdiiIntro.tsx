import { useEffect, useState } from 'react';
import type { Attraction, PlaceLang } from '../../api/placeApi';
import { matchingSite } from './tour3d/catalogue';
import manifest from './odii-site-stories.json';
import './PlaceOdiiIntro.css';

type Story = { lang: PlaceLang; tid: string; tlid: string; stid: string; stlid: string; title: string; text: string };
type Document = { siteId: string; lang: PlaceLang; association: string; stories: Story[] };
const available: Record<string, Partial<Record<PlaceLang, number>>> = manifest;

function StoryText({ story }: { story: Story }) {
  const [open, setOpen] = useState(false);
  return <details onToggle={event => setOpen(event.currentTarget.open)}>
    <summary>{story.title}</summary>
    {open && <p className="place-odii-text" lang={story.lang}>{story.text}</p>}
  </details>;
}

function LoadedStories({ siteId, lang }: { siteId: string; lang: PlaceLang }) {
  const [document, setDocument] = useState<Document>();
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    const controller = new AbortController();
    fetch(`/destination-stories/${siteId}-${lang}.json`, { signal: controller.signal })
      .then(response => { if (!response.ok) throw new Error('Unavailable'); return response.json(); })
      .then((value: Document) => {
        if (value.siteId !== siteId || value.lang !== lang || value.association !== 'theme' || !Array.isArray(value.stories)
          || value.stories.length !== available[siteId]?.[lang]
          || value.stories.some(story => story.lang !== lang || !['tid', 'tlid', 'stid', 'stlid'].every(key => /^\d+$/.test(String(story[key as keyof Story]))) || typeof story.title !== 'string' || typeof story.text !== 'string')) throw new Error('Invalid stories');
        if (!controller.signal.aborted) setDocument(value);
      }).catch(() => { if (!controller.signal.aborted) setFailed(true); });
    return () => controller.abort();
  }, [siteId, lang]);
  if (failed) return <p role="status">{lang === 'en' ? 'The stories could not be loaded.' : '이야기를 불러오지 못했습니다.'}</p>;
  if (!document) return <p role="status">{lang === 'en' ? 'Loading stories…' : '이야기를 불러오는 중…'}</p>;
  return <div>{document.stories.map(story => <StoryText key={`${story.stid}-${story.stlid}`} story={story} />)}</div>;
}

export function OdiiSiteStories({ siteId, lang }: { siteId?: string; lang: PlaceLang }) {
  const [open, setOpen] = useState(false);
  const counts = siteId ? available[siteId] : undefined;
  if (!siteId || !counts) return null;
  const textLang = counts[lang] ? lang : counts.ko ? 'ko' : 'en';
  const en = lang === 'en';
  return <section className="place-odii" aria-label={en ? 'Odii destination stories' : '오디 관광지 이야기'}>
    <details onToggle={event => setOpen(event.currentTarget.open)}>
      <summary>{en ? 'Read Odii destination stories' : '오디 관광지 이야기 읽기'} ({counts[textLang]})</summary>
      <p>{en ? 'Stories about this destination and its surroundings, supplied by the Korea Tourism Organization. Individual stories are not map locations.' : '한국관광공사에서 제공하는 관광지와 주변 이야기입니다. 각 이야기는 지도 위의 특정 위치와 연결되어 있지 않습니다.'}</p>
      {textLang !== lang && <p>{en ? 'English text is unavailable. The Korean original is shown.' : '한국어 본문이 없어 영문 원문을 보여 드립니다.'}</p>}
      <p><a href="https://www.data.go.kr/data/15101971/openapi.do" target="_blank" rel="noopener noreferrer">{en ? 'Source: Korea Tourism Organization · Odii' : '출처: 한국관광공사 · 오디'}</a></p>
      {open && <LoadedStories key={`${siteId}-${textLang}`} siteId={siteId} lang={textLang} />}
    </details>
  </section>;
}

export default function PlaceOdiiIntro({ attraction, lang }: { attraction: Attraction; lang: PlaceLang }) {
  const site = matchingSite(attraction);
  return <OdiiSiteStories key={`${site?.id}-${lang}`} siteId={site?.id} lang={lang} />;
}
