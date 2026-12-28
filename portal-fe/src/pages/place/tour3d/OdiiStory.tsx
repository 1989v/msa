import { useState } from 'react';
import { Headphones } from 'lucide-react';
import type { TourPoint } from './types';
import { odiiWidgetUrl } from './odii-url';
function OdiiPlayer({ point, en }: { point: TourPoint; en: boolean }) {
  const [opened, setOpened] = useState('');
  const source = en ? point.audioUrlEn : point.audioUrl;
  const url = odiiWidgetUrl(source, en);
  if (!source || !/^https:\/\/www\.odii\.kr\//.test(source)) return null;
  const identity = `${point.id}-${url}`, open = opened === identity;
  return <section className="tour3d-audio" aria-label={en ? 'Audio guide' : '음성 해설'}>
    {url && <button type="button" aria-expanded={open} onClick={() => setOpened(open ? '' : identity)}><Headphones size={17} />{en ? open ? 'Close audio guide' : 'Listen to audio guide' : open ? '음성 해설 닫기' : '음성 해설 듣기'}</button>}
    {url && !open && <small>{en ? 'Loads the official Odii player here.' : '누르면 오디 공식 플레이어를 불러옵니다.'}</small>}
    {open && url && <div className="tour3d-player"><iframe key={identity} src={url} title={en ? 'Official Odii audio guide' : '오디 공식 음성 해설'} sandbox="allow-scripts allow-same-origin" referrerPolicy="no-referrer" ref={node => { node?.setAttribute('credentialless', ''); }} allow="geolocation 'none'; autoplay 'none'" /></div>}
    <a aria-label={en ? 'Listen to the guide on Odii' : '오디에서 해설 듣기'} href={source} target="_blank" rel="noopener noreferrer">{en ? 'Listen to the guide on Odii' : '오디에서 해설 듣기'} ↗</a>
  </section>;
}

export function OdiiStory({ point, en }: { point: TourPoint; en: boolean }) {
  return <OdiiPlayer key={`${point.id}-${en}-${en ? point.audioUrlEn : point.audioUrl}`} point={point} en={en} />;
}
