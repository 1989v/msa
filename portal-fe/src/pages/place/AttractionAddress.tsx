import { useState } from 'react';
import type { PlaceLang } from '../../api/placeApi';

/** Clipboard failure leaves a selectable address rather than claiming success. */
export default function AttractionAddress({ address, modifiedAt, lang }: { address?: string | null; modifiedAt?: string | null; lang: PlaceLang }) {
  const [copied, setCopied] = useState(false);
  const [fallback, setFallback] = useState(false);
  const en = lang === 'en';
  const date = modifiedAt?.match(/^\d{4}-\d{2}-\d{2}/)?.[0];
  return <div className="attraction-detail-address">
    {address?.trim() && <>
      <div className="attraction-detail-address-line"><p>{address}</p><button type="button" className="place-btn" onClick={async () => {
        try { await navigator.clipboard.writeText(address); setCopied(true); setFallback(false); }
        catch { setFallback(true); setCopied(false); }
      }}>{en ? 'Copy address' : '주소 복사'}</button></div>
      {copied && <p role="status">{en ? 'Address copied.' : '주소를 복사했습니다.'}</p>}
      {fallback && <label>{en ? 'Select and copy the address' : '주소를 선택해 복사해 주세요'}<input readOnly value={address} onFocus={event => event.currentTarget.select()} /></label>}
    </>}
    <p className="attraction-detail-data-note">{date ? (en ? `Source updated ${date}. ` : `원천 정보 수정일 ${date}. `) : ''}{en ? 'Hours and closures may change. Check before visiting.' : '이용시간과 휴무일은 달라질 수 있습니다. 방문 전에 확인해 주세요.'}</p>
  </div>;
}
