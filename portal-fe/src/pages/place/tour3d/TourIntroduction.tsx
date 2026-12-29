import { odiiCopy } from './odii-copy';
import type { GuideLang } from './regionLabel';
import { OdiiSiteStories } from '../PlaceOdiiIntro';
import { useId, useState } from 'react';
import { ChevronDown, ChevronUp, ChevronRight } from 'lucide-react';
import { attractionPath } from '../../../seo/copy.mjs';

function excerpt(text: string): string {
  if (text.length <= 320) return text;
  const head = text.slice(0, 320);
  const sentence = [...head.matchAll(/[.!?。！？](?:\s|$)/g)].at(-1);
  const end = sentence && sentence.index >= 120 ? sentence.index + 1 : head.lastIndexOf(' ');
  return end > 0 ? `${text.slice(0, end).trim()}…` : `${text.slice(0, text.indexOf(' ', 320) === -1 ? text.length : text.indexOf(' ', 320))}…`;
}

export default function TourIntroduction({ intro, en, pending, hasPoints, detailId, detailLang, siteId, lang = en ? 'en' : 'ko' }: {
  intro: string; en: boolean; pending: boolean; hasPoints: boolean; detailId?: string; detailLang: 'ko' | 'en'; siteId?: string; lang?: GuideLang;
}) {
  const [expanded, setExpanded] = useState(false);
  const textId = useId();
  const preview = excerpt(intro);
  return <section className="tour3d-introduction" aria-label={en ? 'Attraction introduction' : '관광지 소개'}>
    <h3>{lang === 'ja' ? 'この観光地について' : lang === 'zh-CN' ? '景点介绍' : en ? 'About this destination' : '관광지 소개'}</h3>
    <p id={textId} className="tour3d-intro-preview">{intro ? expanded ? intro : preview : pending ? en ? odiiCopy('Loading the introduction…', lang) : '소개를 불러오는 중…' : hasPoints ? en ? odiiCopy('Explore the site on the map and discover its places below.', lang) : '지도에서 관광지를 둘러보고 아래 목록에서 장소별 이야기를 만나보세요.' : en ? odiiCopy('Explore the buildings and paths on the map.', lang) : '지도에서 건물과 길의 배치를 살펴보세요.'}</p>
    {intro && <p className="tour3d-text-source">{en ? 'Source: Korea Tourism Organization · TourAPI. English summaries may be adapted from the Korean introduction.' : '출처: 한국관광공사 · TourAPI. 영문 요약은 한국어 소개를 바탕으로 작성했습니다.'}{' '}<a href={en && detailLang === 'en' ? 'https://www.data.go.kr/data/15101753/openapi.do' : 'https://www.data.go.kr/data/15101578/openapi.do'} target="_blank" rel="noopener noreferrer">{en ? 'TourAPI source' : 'TourAPI 원자료 안내'}</a>{detailId && <>{' · '}<a href={attractionPath(detailLang, detailId)}>{en ? 'Destination source details' : '관광지 원자료 보기'}</a></>}</p>}
    {intro.length > 320 && <button className="tour3d-intro-toggle" type="button" aria-expanded={expanded} aria-controls={textId} onClick={() => setExpanded(value => !value)}>{en ? expanded ? odiiCopy('Show less', lang) : odiiCopy('Read the full introduction', lang) : expanded ? '소개 접기' : '소개 전체 읽기'}{expanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}</button>}
    {!intro && detailId && <a href={attractionPath(detailLang, detailId)}>{en ? detailLang === 'en' ? 'Read the attraction introduction' : 'Read the attraction introduction (Korean)' : '관광지 상세 소개 보기'} <ChevronRight size={14} /></a>}
    <OdiiSiteStories key={`${siteId}-${lang}`} siteId={siteId} lang={lang} />
  </section>;
}
