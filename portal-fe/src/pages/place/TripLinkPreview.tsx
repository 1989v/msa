import { createPortal } from 'react-dom';
import { useCallback, useEffect, useEffectEvent, useRef, useState } from 'react';
import { fetchAttraction } from '../../api/placeApi';
import { TRIP_KEY, tripPresentation, validateTrip, type TripLanguage, type TripStop } from './tripPlan';
import { mergeTrip, parseTripLink } from './tripLink';
import type { TripLocalePair } from './tripPlan';
const words = {
 ko: ['공유받은 여행 일정', '닫기', '장소 불러오기 / 다시 시도', '확인된 장소만 내 일정에 추가', '아직 내 일정은 바뀌지 않았습니다.', '확인하지 못한 장소', '일정이 가득 찼습니다. 기존 장소를 삭제해 주세요.', '일정을 저장하지 못했습니다.', '일정에 추가했습니다.', '되돌리기', '올바른 여행 일정 링크가 아닙니다.', '불러오는 중…'],
 en: ['Shared trip', 'Close', 'Load places / retry', 'Append available places to my trip', 'Your trip has not changed yet.', 'Place unavailable', 'Trip is full. Remove places first.', 'Could not save your trip.', 'Added to your trip.', 'Undo', 'Invalid trip link.', 'Loading…'],
 ja: ['共有された旅程', '閉じる', 'スポットを読み込む / 再試行', '確認できたスポットを旅程に追加', '旅程はまだ変更されていません。', 'スポットを確認できません', '旅程がいっぱいです。先に削除してください。', '旅程を保存できませんでした。', '旅程に追加しました。', '元に戻す', '旅程リンクが正しくありません。', '読み込み中…'],
 'zh-CN': ['分享的行程', '关闭', '加载景点 / 重试', '将已确认景点加入我的行程', '您的行程尚未更改。', '无法确认景点', '行程已满，请先删除景点。', '无法保存行程。', '已加入行程。', '撤销', '行程链接无效。', '加载中…'],
};
const noUnsavedTrip = () => false;
export function TripLinkPreview({ lang, hasUnsavedTrip = noUnsavedTrip }: { lang: TripLanguage; hasUnsavedTrip?: () => boolean }) {
  const [hash, setHash] = useState('');
  const [resolved, setResolved] = useState<Record<string, TripStop>>({});
  const [attempted, setAttempted] = useState<Set<string>>(new Set());
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState('');
  const [current, setCurrent] = useState<TripStop[]>([]);
  const [undo, setUndo] = useState<{before: string | null; after: string} | null>(null);
  const [pairs, setPairs] = useState<TripLocalePair[]>([]);
  const dialog = useRef<HTMLDialogElement>(null);
  const generation = useRef({value: 0});
  const loading = useRef(false);
  const payload = parseTripLink(hash);
  const [title, closeLabel, loadLabel, appendLabel, unchanged, unavailable, full, storageError, added, undoLabel, invalid, loadingLabel] = words[lang];
  const pending = {ko: '확인 전', en: 'Not loaded', ja: '未確認', 'zh-CN': '尚未加载'}[lang];
  const nextLabel = {ko: '다음 장소 불러오기', en: 'Load next places', ja: '次のスポットを読み込む', 'zh-CN': '加载后续景点'}[lang];
  const key = (s: {id: string; lang: string}) => `${s.lang}:${s.id}`;
  const readStored = useCallback(() => {
    if (hasUnsavedTrip()) throw new Error('Unsaved changes');
    const raw = localStorage.getItem(TRIP_KEY);
    const data: unknown = raw ? JSON.parse(raw) : [];
    const stops = validateTrip(data);
    if (!Array.isArray(data) || data.length !== stops.length) throw new Error('Invalid storage');
    return {raw, stops};
  }, [hasUnsavedTrip]);
  useEffect(() => {
    const lifecycle = generation.current;
    const changed = () => {
      generation.current.value++; loading.current = false; setBusy(false);
      setHash(window.location.hash.startsWith('#trip=') ? window.location.hash : '');
      setResolved({}); setAttempted(new Set()); setNotice(''); setUndo(null);
      try { setCurrent(readStored().stops); } catch { setNotice(storageError); }
    };
    const storageChanged = () => { try {setCurrent(readStored().stops);} catch {setNotice(storageError);} };
    changed();
    window.addEventListener('hashchange', changed);
    window.addEventListener('storage', storageChanged);
    return () => {
      lifecycle.value++;
      window.removeEventListener('hashchange', changed);
      window.removeEventListener('storage', storageChanged);
    };
  }, [storageError, readStored]);
  const loadInitialBatch = useEffectEvent(() => { void load(); });
  useEffect(() => {
    if (hash && !dialog.current?.open) dialog.current?.showModal();
    else if (!hash && dialog.current?.open) dialog.current.close();
    if (!parseTripLink(hash)) return;
    void import('./tripLocalePairs.json').then(data => setPairs(data.default));
    // Scheduling avoids duplicate fetches during the development effect replay.
    const timer = window.setTimeout(() => { loadInitialBatch(); }, 0);
    return () => window.clearTimeout(timer);
  }, [hash]);
  function close() {
    if (window.location.hash === hash) history.replaceState(history.state, '', window.location.pathname + window.location.search);
    generation.current.value++; setHash('');
  }
  async function load() {
    if (!payload || loading.current) return;
    const token = generation.current.value;
    loading.current = true; setBusy(true);
    const unique = [...new Map(payload.stops.map(s => [key(s), s])).values()].filter(s => !resolved[key(s)]);
    const fresh = unique.filter(s => !attempted.has(key(s)));
    const batch = (fresh.length ? fresh : unique).slice(0, 5);
    const results: Record<string, TripStop> = {};
    let cursor = 0;
    async function worker() {
      while (cursor < batch.length && token === generation.current.value) {
        const stop = batch[cursor++];
        try {
          const a = await fetchAttraction(stop.id);
          if (String(a.id) !== stop.id || (a.lang === 'en' ? 'en' : 'ko') !== stop.lang) continue;
          const valid = validateTrip([{id: stop.id, lang: stop.lang, name: a.title, latitude: a.latitude, longitude: a.longitude}])[0];
          if (valid) results[key(stop)] = valid;
        } catch { /* Preserve the unresolved entry and allow an explicit retry. */ }
      }
    }
    await Promise.all([worker(), worker()]);
    if (token !== generation.current.value) return;
    setResolved(prev => ({...prev, ...results}));
    setAttempted(prev => new Set([...prev, ...batch.map(key)]));
    loading.current = false; setBusy(false);
  }
  const incoming = payload?.stops.flatMap(s => resolved[key(s)] ? [resolved[key(s)]] : []) ?? [];
  const merged = mergeTrip(current, incoming);
  const additions = merged ? merged.length - current.length : 0;
  const allAttempted = payload?.stops.every(s => attempted.has(key(s))) ?? false;
  function append() {
    if (!payload || !allAttempted) return;
    try {
      const {raw, stops} = readStored();
      const next = mergeTrip(stops, incoming);
      setCurrent(stops);
      if (!next) { setNotice(full); return; }
      if (next.length === stops.length) return;
      const after = JSON.stringify(next);
      localStorage.setItem(TRIP_KEY, after);
      window.dispatchEvent(new StorageEvent('storage', {key: TRIP_KEY, newValue: after}));
      setUndo({before: raw, after}); setNotice(added);
    } catch { setNotice(storageError); }
  }
  return createPortal(<dialog ref={dialog} className="place-trip-dialog" aria-label={title} onCancel={event => {event.preventDefault(); close();}}>
    <header className="place-trip-heading"><h2>{title}</h2><button type="button" className="trip-icon-button place-trip-preview-close" onClick={close}>{closeLabel}</button></header>
    <div className="place-trip-body">
      <p>{undo ? added : unchanged}</p><p role="status">{notice === added ? '' : notice}</p>
      {!payload ? <p role="alert">{invalid}</p> : <>
        <p aria-live="polite">{incoming.length} / {payload.stops.length}</p>
        <ol className="place-trip-preview-list">{payload.stops.map((stop, i) => {
          const found = resolved[key(stop)];
          const view = found ? tripPresentation(found, lang, pairs) : null;
          return <li key={i}>{view ? <><a href={view.href}>{view.name}</a>{view.fallback && <small> ({stop.lang === 'ko' ? '한국어' : 'English'})</small>}</> : <span>{attempted.has(key(stop)) ? unavailable : pending}</span>}</li>;
        })}</ol>
        {incoming.length < payload.stops.length && <button type="button" className="place-trip-action" disabled={busy} onClick={() => void load()}>{busy ? loadingLabel : allAttempted ? loadLabel : nextLabel}</button>}
        {!merged && <p role="alert">{full}</p>}
      </>}
    </div>
    <footer className="place-trip-footer place-trip-preview-actions">
      <button type="button" className="place-trip-action place-trip-primary" disabled={!additions || !allAttempted || busy || !!undo} onClick={append}>{appendLabel} ({additions})</button>
      {undo && <button type="button" className="place-trip-action" onClick={() => {
        try {
          if (localStorage.getItem(TRIP_KEY) !== undo.after || hasUnsavedTrip()) {setNotice(storageError); return;}
          if (undo.before === null) localStorage.removeItem(TRIP_KEY); else localStorage.setItem(TRIP_KEY, undo.before);
          window.dispatchEvent(new StorageEvent('storage', {key: TRIP_KEY, newValue: undo.before}));
          setUndo(null); setNotice('');
        } catch {setNotice(storageError);}
      }}>{undoLabel}</button>}
    </footer>
  </dialog>, document.body);
}
