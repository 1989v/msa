import { useId, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { gamePath } from '../../seo/copy.mjs';
import { parseInvitation } from './invitation';
import type { GameLang } from '../../api/gameApi';

export default function InviteEntry({ lang = 'ko', onJoin }: { lang?: GameLang; onJoin?: (code: string) => void }) {
  const inputId = useId();
  const errorId = `${inputId}-error`;
  const [value, setValue] = useState('');
  const [error, setError] = useState(false);
  const navigate = useNavigate();
  return <form className="party-join-form" onSubmit={(e) => {
    e.preventDefault();
    const invite = parseInvitation(value);
    if (invite.kind !== 'join') { setError(true); return; }
    setError(false);
    if (onJoin) onJoin(invite.code); else navigate(gamePath(lang, `/party/${invite.code}`));
  }}>
    <label htmlFor={inputId}>{lang === 'en' ? 'Room code or invitation link' : '방 코드 또는 초대 링크'}</label>
    <input id={inputId} aria-invalid={error} aria-describedby={error ? errorId : undefined} autoComplete="off" enterKeyHint="go" value={value} autoCapitalize="characters" spellCheck={false}
      placeholder="ABC234" onChange={(e) => { setValue(e.target.value); setError(false); }} />
    <button type="submit" className="party-copy">{lang === 'en' ? 'Join room' : '입장하기'}</button>
    {error && <p id={errorId} role="alert">{lang === 'en' ? 'Enter a valid six-character room code.' : '6자리 방 코드를 입력하거나 초대 링크를 붙여 넣으세요.'}</p>}
  </form>;
}
