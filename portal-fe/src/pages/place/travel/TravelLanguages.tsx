import { useLocation } from 'react-router-dom';
import { languagePath, type TravelLang } from './paths';
import './languages.css';
const labels = {ko:'한국어',en:'English',ja:'日本語','zh-CN':'简体中文'};
export function TravelLanguages({ lang, onLanguageChange, overrides }: { lang: TravelLang; onLanguageChange?: (lang: 'ko' | 'en') => void; overrides?: Partial<Record<TravelLang,string>> }) {
  const location = useLocation();
  const href = (code: TravelLang) => {
    const path = overrides?.[code] ?? languagePath(location.pathname, code, location.search);
    const placeHost = window.location.hostname === 'place.1989v.com';
    const [pathname, query] = path.split('?');
    return !placeHost && (pathname === '/' || pathname === '/en') ? `${code === 'ko' ? '/place' : '/en/place'}${query ? `?${query}` : ''}` : path;
  };
  return <span className="travel-language-control"><details><summary aria-label="Language">{labels[lang]} ▾</summary><span className="travel-language-options">{(['ko','en','ja','zh-CN'] as const).map(code => onLanguageChange && (code === 'ko' || code === 'en') ? <button key={code} type="button" aria-pressed={lang === code} onClick={event => {onLanguageChange(code); event.currentTarget.closest('details')?.removeAttribute('open');}}>{code === 'ko' ? labels.ko : 'EN'}</button> : <a key={code} href={href(code)} lang={code} hrefLang={code} aria-current={lang === code ? 'page' : undefined}>{labels[code]}</a>)}</span></details></span>;
}
