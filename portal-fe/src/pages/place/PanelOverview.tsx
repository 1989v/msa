import { useId, useState } from 'react';
import type { PlaceLang } from '../../api/placeApi';
/** Key by the selected public attraction and language at the call site. */
export default function PanelOverview({ text, lang }: { text: string; lang: PlaceLang }) {
  const [expanded, setExpanded] = useState(false);
  const id = useId();
  const collapsible = text.length > 280;
  return <div className="place-panel-description">
    <p id={id} className="place-detail-overview" data-panel-collapsed={collapsible && !expanded || undefined}>{text}</p>
    {collapsible && <button type="button" className="place-detail-more" aria-expanded={expanded} aria-controls={id} onClick={() => setExpanded(value => !value)}>{lang === 'ko' ? (expanded ? '소개 접기' : '소개 더 보기') : (expanded ? 'Show less' : 'Show full description')}</button>}
  </div>;
}
