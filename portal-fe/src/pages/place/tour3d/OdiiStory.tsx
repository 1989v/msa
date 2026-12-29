import { useState } from 'react';
import { Headphones } from 'lucide-react';
import type { TourPoint } from './types';
import availableSites from './odii-available.json';
import OdiiTranscript from './OdiiTranscript';
import { odiiWidgetUrl } from './odii-url';
function OdiiPlayer({ point, en, siteId }: { point: TourPoint; en: boolean; siteId?: string }) {
  const [opened, setOpened] = useState('');
  const source = en ? point.audioUrlEn : point.audioUrl;
  const url = odiiWidgetUrl(source, en);
  if (!source || !/^https:\/\/www\.odii\.kr\//.test(source)) return null;
  const identity = `${point.id}-${url}`, open = opened === identity;
  return <section className="tour3d-audio" aria-label={en ? 'Audio guide' : '음성 해설'}>
    {url && <button type="button" aria-expanded={open} onClick={() => setOpened(open ? '' : identity)}><Headphones size={17} />{en ? open ? 'Close audio guide' : 'Listen to audio guide' : open ? '음성 해설 닫기' : '음성 해설 듣기'}</button>}
    {url && !open && <small>{en ? 'Loads the Korea Tourism Organization Odii player. Odii receives your IP, browser/device and story request, and may use cookies or browser storage. Location and autoplay are blocked.' : '누르면 한국관광공사 오디에 IP 주소, 브라우저·기기 정보와 해설 요청이 전달됩니다. 오디가 쿠키나 브라우저 저장소를 사용할 수 있습니다. 위치 권한과 자동 재생은 차단됩니다.'}</small>}
    {open && url && <div className="tour3d-player"><iframe key={identity} src={url} title={en ? 'Official Odii audio guide' : '오디 공식 음성 해설'} sandbox="allow-scripts allow-same-origin" referrerPolicy="no-referrer" ref={node => { node?.setAttribute('credentialless', ''); }} allow="geolocation 'none'; autoplay 'none'" /></div>}
    {siteId && (availableSites as readonly string[]).includes(siteId) && url && <OdiiTranscript key={`${siteId}-${identity}`} siteId={siteId} point={point} en={en} />}
    <a aria-label={en ? 'Listen to the guide on Odii' : '오디에서 해설 듣기'} href={source} target="_blank" rel="noopener noreferrer">{en ? 'Korea Tourism Organization · Listen on Odii' : '한국관광공사 · 오디에서 해설 듣기'} ↗</a>
  </section>;
}

export function OdiiStory({ point, en, siteId }: { point: TourPoint; en: boolean; siteId?: string }) {
  return <OdiiPlayer key={`${point.id}-${en}-${en ? point.audioUrlEn : point.audioUrl}`} point={point} en={en} siteId={siteId} />;
}
