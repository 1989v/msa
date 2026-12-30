import { useEffect, useState } from 'react';
import { attractionPath } from '../../seo/copy.mjs';
import { languagePath, hasTravelDestination, type TravelLang } from './travel/paths';
import { changeVisit, readVisits, sameVisit, VISIT_KEY, VISIT_LIMIT, type VisitPlace, type VisitResult, type VisitStamp } from './visitPassportStore';
import './VisitPassport.css';
const copy = {
  ko: { undo: '되돌리기', title: '방문 기록', mark: '방문 도장 찍기', unmark: '방문 도장 지우기', local: '이 기기에만 저장됩니다. 브라우저 데이터를 지우면 기록도 사라집니다.', empty: '다녀온 장소의 상세 화면에서 방문 도장을 찍어 보세요.', remove: '기록 삭제', storage: '기록을 읽거나 저장하지 못했습니다. 브라우저 저장 설정을 확인해 주세요.', invalid: '저장된 기록을 읽을 수 없습니다. 기존 기록은 변경하지 않았습니다.', full: `방문 기록은 ${VISIT_LIMIT}곳까지 저장됩니다. 기록을 삭제한 뒤 다시 시도해 주세요.`, saved: '방문 도장을 찍었습니다.', removed: '방문 기록을 삭제했습니다.' },
  en: { undo: 'Undo', title: 'Visited places', mark: 'Stamp my visit', unmark: 'Remove visit stamp', local: 'Saved only on this device. Clearing browser data removes these records.', empty: 'Stamp your visit on a place’s detail page.', remove: 'Delete record', storage: 'Could not read or save visits. Check your browser storage settings.', invalid: 'Saved visits could not be read. Existing records were left unchanged.', full: `Up to ${VISIT_LIMIT} places can be saved. Remove a record and try again.`, saved: 'Visit stamped.', removed: 'Visit record removed.' },
  ja: { undo: '元に戻す', title: '訪問記録', mark: '訪問スタンプを押す', unmark: '訪問スタンプを消す', local: 'この端末にのみ保存します。ブラウザのデータを消すと記録も消えます。', empty: '訪れたスポットの詳細画面でスタンプを押せます。', remove: '記録を削除', storage: '記録を読み込むか保存できませんでした。ブラウザの保存設定をご確認ください。', invalid: '保存された記録を読み込めません。既存の記録は変更していません。', full: `${VISIT_LIMIT}件まで保存できます。記録を削除してからお試しください。`, saved: '訪問を記録しました。', removed: '訪問記録を削除しました。' },
  'zh-CN': { undo: '撤销', title: '到访记录', mark: '盖上到访印章', unmark: '移除到访印章', local: '仅保存在此设备。清除浏览器数据也会删除记录。', empty: '可在已到访景点的详情页盖章。', remove: '删除记录', storage: '无法读取或保存记录，请检查浏览器存储设置。', invalid: '无法读取已保存的记录，原有记录未被更改。', full: `最多保存${VISIT_LIMIT}个景点，请删除记录后重试。`, saved: '已记录到访。', removed: '已删除到访记录。' },
};
export default function VisitPassport({ lang, place, mode = 'default' }: { lang: TravelLang; place?: VisitPlace; mode?: 'default'|'embedded'|'action' }) {
  const t = copy[lang];
  const [state, setState] = useState<VisitResult>({ entries: [] });
  const [undo, setUndo] = useState<VisitStamp | null>(null);
  const [notice, setNotice] = useState('');
  useEffect(() => {
    const sync = () => setState(readVisits());
    const storage = (event: StorageEvent) => { if (event.key === null || event.key === VISIT_KEY) sync(); };
    sync(); window.addEventListener('storage', storage); window.addEventListener('place-visits-changed', sync);
    return () => { window.removeEventListener('storage', storage); window.removeEventListener('place-visits-changed', sync); };
  }, []);
  const stamped = !!place && state.entries.some(p => sameVisit(p, place));
  function change(target: VisitPlace, remove: boolean) {
    const removed = remove ? state.entries.find(entry => sameVisit(entry, target)) : undefined;
    const result = changeVisit(target, remove); setState(result);
    if (!result.error) setUndo(removed ?? null);
    setNotice(result.error ? '' : remove ? t.removed : t.saved);
  }
  return <div className="visit-passport">
    {place && <button type="button" className="place-btn visit-stamp-button" aria-pressed={stamped} onClick={() => change(place, stamped)}>{stamped ? t.unmark : t.mark}</button>}
    {mode==='embedded'?<section aria-label={t.title}>      <div className="place-hub-disclosure-content">
        <p className="visit-passport-local">{t.local}</p>
        {!state.entries.length && !state.error && <p>{t.empty}</p>}
        <ul>{state.entries.map(entry => {
          const original = attractionPath(entry.lang, entry.id);
          const href = (lang === 'ja' || lang === 'zh-CN') && hasTravelDestination(entry.id) ? languagePath(original, lang) : original;
          return <li key={`${entry.lang}:${entry.id}`}><div><a href={href} lang={entry.lang}>{entry.name}</a><time dateTime={entry.visitedAt}>{new Date(entry.visitedAt).toLocaleDateString(lang === 'ko' ? 'ko-KR' : lang, { year: 'numeric', month: 'short', day: 'numeric' })}</time></div><button type="button" onClick={() => change(entry, true)} aria-label={`${t.remove}: ${entry.name}`}>{t.remove}</button></li>;
        })}</ul>
      </div>
</section>:mode==='action'?null:(<details name="place-hub-discovery" className="place-hub-disclosure visit-passport-disclosure"><summary>{t.title} · {state.entries.length}</summary>      <div className="place-hub-disclosure-content">
        <p className="visit-passport-local">{t.local}</p>
        {!state.entries.length && !state.error && <p>{t.empty}</p>}
        <ul>{state.entries.map(entry => {
          const original = attractionPath(entry.lang, entry.id);
          const href = (lang === 'ja' || lang === 'zh-CN') && hasTravelDestination(entry.id) ? languagePath(original, lang) : original;
          return <li key={`${entry.lang}:${entry.id}`}><div><a href={href} lang={entry.lang}>{entry.name}</a><time dateTime={entry.visitedAt}>{new Date(entry.visitedAt).toLocaleDateString(lang === 'ko' ? 'ko-KR' : lang, { year: 'numeric', month: 'short', day: 'numeric' })}</time></div><button type="button" onClick={() => change(entry, true)} aria-label={`${t.remove}: ${entry.name}`}>{t.remove}</button></li>;
        })}</ul>
      </div>
</details>)}
    {undo && <button type="button" onClick={() => { const result = changeVisit(undo, false, undo.visitedAt); setState(result); if (!result.error) { setUndo(null); setNotice(t.saved); } }}>{t.undo}</button>}
    {(state.error || notice) && <p className="visit-passport-notice" role="status">{state.error ? t[state.error] : notice}</p>}
  </div>;
}
