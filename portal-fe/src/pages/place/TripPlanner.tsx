import VisitPassport from './VisitPassport';
import {readVisits,VISIT_KEY} from './visitPassportStore';
import {useTravelRecords} from './travel-records/useTravelRecords';
import {travelHubCopy,type TravelHubSection} from './travelHubCopy';
import { lazy, Suspense, useEffect, useId, useRef, useState } from 'react';
import { GripVertical, MoreHorizontal, ChevronDown, X, Share2, Copy, Undo2, ArrowUp, ArrowDown, Trash2, Route } from 'lucide-react';
import { useTripDrag } from './useTripDrag';
import { createPortal } from 'react-dom';
import type { Attraction } from '../../api/placeApi';
import { tripCopy } from './tripCopy';
import { replaceTripPlace, containsCourse, tripPresentation, tripTitle, type TripLanguage, sameTripStop, type TripLocalePair, coordinates, importedStops, TRIP_KEY, TRIP_LIMIT, tripShareText, tripDistance, validateTrip, type TripStop } from './tripPlan';
import './TripPlanner.css';
import { tripLink } from './tripLink';
const TravelRecordReview=lazy(()=>import('./travel-records/TravelRecordReview'));
const TripLinkPreview = lazy(() => import('./TripLinkPreview').then(m => ({default: m.TripLinkPreview})));
let memoryTrip: TripStop[] = [];
let memoryUnsaved = false;
let memoryStorageBase: string | null = null;
function hasUnsavedTrip() { return memoryUnsaved; }
const distanceLabel = (km: number) => km < 1 ? `${Math.round(km * 1000)} m` : `${km.toFixed(1)} km`;
export function TripPlanner({ lang, attraction, itinerary, autoOpen = false, appendUnique = false, replaceAttraction, singlePlace = false, initialSection='schedule' }: { lang: TripLanguage; attraction?: Attraction; itinerary?: TripStop[]; autoOpen?: boolean; appendUnique?: boolean; replaceAttraction?: Attraction; singlePlace?: boolean; initialSection?:TravelHubSection }) {
  const helpId = useId();
  const didAutoOpen = useRef(false);
  useEffect(() => { if (autoOpen && !didAutoOpen.current) { didAutoOpen.current = true; open(); } });
  const hub=travelHubCopy[lang];
  const [section,setSection]=useState<TravelHubSection>(initialSection);
  const sectionRef=useRef<TravelHubSection>(initialSection);
  function chooseSection(next:TravelHubSection){sectionRef.current=next;setSection(next);drag.cancel();setMore(null);if(body.current)body.current.scrollTop=0;}
  const en = lang === 'en';
  const t = (english: string, korean: string) => tripCopy(lang, english, korean);
  const [hasTripLink, setHasTripLink] = useState(() => window.location.hash.startsWith('#trip='));
  useEffect(() => { const changed = () => setHasTripLink(window.location.hash.startsWith('#trip=')); window.addEventListener('hashchange', changed); return () => window.removeEventListener('hashchange', changed); }, []);
  const [pairs, setPairs] = useState<TripLocalePair[]>([]);
  const [shareLang, setShareLang] = useState<TripLanguage>(lang);
  const currentShareLanguage = useRef(shareLang);
  currentShareLanguage.current = shareLang;

  useEffect(() => { setShareLang(lang); setCopyFallback(''); setNotice(''); }, [lang]);
  const dialog = useRef<HTMLDialogElement>(null);
  const [editorOpen,setEditorOpen]=useState(false);
  const recordState=useTravelRecords(editorOpen);
  const [stampCount,setStampCount]=useState(0);
  useEffect(()=>{if(!editorOpen)return;const sync=()=>setStampCount(readVisits().entries.length);const storage=(event:StorageEvent)=>{if(event.key===null||event.key===VISIT_KEY)sync();};sync();window.addEventListener('place-visits-changed',sync);window.addEventListener('storage',storage);return()=>{window.removeEventListener('place-visits-changed',sync);window.removeEventListener('storage',storage);};},[editorOpen]);
  const body = useRef<HTMLDivElement>(null);
  useEffect(()=>{const request=(event:Event)=>{if(event.defaultPrevented||!(event instanceof CustomEvent)||event.detail?.lang!==lang)return;event.preventDefault();setEditorOpen(true);chooseSection('records');setStops(read());setNotice('');setCopyFallback('');dialog.current?.showModal();};window.addEventListener('place-open-records',request);return()=>window.removeEventListener('place-open-records',request);});

  const identities = useRef(new WeakMap<TripStop, string>());
  const sequence = useRef(0);
  function identity(stop: TripStop) { let key = identities.current.get(stop); if (!key) { key = `visit-${++sequence.current}`; identities.current.set(stop, key); } return key; }
  const [more, setMore] = useState<string | null>(null);
  const [selectedVisit,setSelectedVisit]=useState<string|null>(null);
  function selectVisit(index:number,focusRow=false) { const stop=stops[index];if(!stop)return;const key=identity(stop);setSelectedVisit(key);if(focusRow)requestAnimationFrame(()=>{if(sectionRef.current!=='schedule'||!dialog.current?.open)return;const button=body.current?.querySelector<HTMLButtonElement>(`[data-trip-select="${key}"]`);button?.scrollIntoView?.({block:'nearest'});button?.focus({preventScroll:true});}); }
  const undoFocus = useRef<string | null>(null);
  const [undo, setUndo] = useState<TripStop[] | null>(null);
  const drag = useTripDrag(body, moveTo);
  const cancelDrag = drag.cancel;
  function focusVisit(key:string){requestAnimationFrame(()=>{if(sectionRef.current==='schedule'&&dialog.current?.open)dialog.current.querySelector<HTMLButtonElement>(`[data-trip-grip="${key}"]`)?.focus();});}
  function moveTo(key: string, target: number) {
    const index = stops.findIndex(stop => identity(stop) === key);
    if (index < 0 || target < 0 || target >= stops.length || index === target) return;
    const next = [...stops], [moved] = next.splice(index, 1); next.splice(target, 0, moved);
    undoFocus.current = key;
    setUndo(stops); save(next); setMore(null); focusVisit(key);
    setNotice(lang === 'ja' ? `${target + 1}番目に移動しました。` : lang === 'zh-CN' ? `已移至第${target + 1}站。` : en ? `${moved.name} moved to stop ${target + 1}.` : `${target + 1}번째로 이동 · ${moved.name}`);
  }
  function removeStop(index: number) {
    const next = stops.filter((_, i) => i !== index);
    undoFocus.current = identity(stops[index]);
    setUndo(stops); save(next); setMore(null);
    if (next.length) focusVisit(identity(next[Math.min(index, next.length - 1)]));
    else requestAnimationFrame(() => dialog.current?.querySelector<HTMLButtonElement>('[data-trip-close]')?.focus());
    setNotice(lang === 'ja' ? 'スポットを削除しました。' : lang === 'zh-CN' ? '已删除景点。' : en ? `${stops[index].name} removed.` : `${stops[index].name}: 일정에서 삭제했습니다.`);
  }
  function close() { setEditorOpen(false); drag.cancel(); setMore(null); dialog.current?.close(); }
  const [stops, setStops] = useState<TripStop[]>([]);
  const [notice, setNotice] = useState('');
  const [storageFailed, setStorageFailed] = useState(false);
  const [copyFallback, setCopyFallback] = useState('');
  useEffect(() => {
    function changed(event: StorageEvent) {
      if (event.storageArea !== null && event.storageArea !== localStorage) return;
      if (event.key !== null && event.key !== TRIP_KEY) return;
      let next: TripStop[] = [];
      try { if (event.newValue && event.newValue.length <= 60000) next = validateTrip(JSON.parse(event.newValue)); } catch { /* Invalid storage clears the itinerary. */ }
      cancelDrag(); setUndo(null); setMore(null);
      memoryTrip = next;
      memoryUnsaved = false;
      memoryStorageBase = event.newValue;
      setStops(next);
      setCopyFallback('');
      setNotice('');
      setStorageFailed(false);
    }
    window.addEventListener('storage', changed);
    return () => window.removeEventListener('storage', changed);
  }, [cancelDrag]);
  function read() {
    try {
      const raw = localStorage.getItem(TRIP_KEY);
      if (memoryUnsaved && raw === memoryStorageBase) { setStorageFailed(true); return memoryTrip; }
      memoryUnsaved = false;
      memoryStorageBase = raw;
      try { memoryTrip = raw && raw.length <= 60000 ? validateTrip(JSON.parse(raw)) : []; }
      catch { memoryTrip = []; }
      setStorageFailed(false);
      return memoryTrip;
    } catch { setStorageFailed(true); return memoryTrip; }
  }
  function save(next: TripStop[]) {
    memoryTrip = next;
    setCopyFallback('');
    setStops(next);
    try { localStorage.setItem(TRIP_KEY, JSON.stringify(next)); setStorageFailed(false); memoryUnsaved = false; memoryStorageBase = JSON.stringify(next); window.dispatchEvent(new Event('place-trip-changed')); }
    catch { setStorageFailed(true); memoryUnsaved = true; }
  }
  function open() {
    setEditorOpen(true);
    chooseSection(attraction||itinerary?'schedule':initialSection);
    void import('./tripLocalePairs.json').then(data => setPairs(data.default));
    const localePairs = pairs;
    const current = read();
    drag.cancel(); setUndo(null); setMore(null);
    setNotice('');
    setCopyFallback('');
    if (replaceAttraction && itinerary?.[0]) {
      const target = importedStops(replaceAttraction).stops[0];
      const candidate = validateTrip(itinerary)[0];
      if (!target || !candidate) return;
      const result = replaceTripPlace(current, target, candidate, replaceAttraction.alternateId);
      if (result.changed) { setUndo(current); save(result.stops); }
      else setStops(current);
      setNotice(result.reason === 'duplicate' ? t('The alternative is already in your trip. Your trip was left unchanged.', '대체 장소가 이미 일정에 있습니다. 일정은 변경하지 않았습니다.') : result.reason === 'full' ? t('Your trip is full. Remove a place first.', '일정이 가득 찼습니다. 장소를 삭제한 뒤 다시 추가해 주세요.') : result.mode === 'replaced' ? t('The first visit to the current place was replaced. You can undo this change.', '현재 장소의 첫 번째 방문지를 바꿨습니다. 되돌리기로 복원할 수 있습니다.') : t('The alternative was added to your trip. You can undo this change.', '대체 장소를 일정에 추가했습니다. 되돌리기로 복원할 수 있습니다.'));
      dialog.current?.showModal(); return;
    }
    if (attraction || itinerary) {
      const imported = itinerary ? { stops: validateTrip(itinerary), missing: 0 } : importedStops(attraction!);
      const incoming = imported.stops;
      const course = !appendUnique && (Boolean(itinerary) || attraction?.contentTypeId === '25');
      const exists = course && containsCourse(current, incoming, localePairs);
      const additions = exists ? [] : incoming.filter(s => course || !current.some(c => sameTripStop(c, s, localePairs)));
      if (current.length + additions.length > TRIP_LIMIT) {
        setStops(current);
        setNotice(lang === 'ja' ? `最大${TRIP_LIMIT}件まで追加できます。先にスポットを削除してください。` : lang === 'zh-CN' ? `最多可添加${TRIP_LIMIT}个景点，请先删除已有景点。` : en ? `Not added: this would exceed ${TRIP_LIMIT} places. Remove places first.` : `추가하면 ${TRIP_LIMIT}곳을 넘습니다. 기존 장소를 삭제한 뒤 다시 추가해 주세요.`);
        dialog.current?.showModal(); return;
      }
      const next = validateTrip([...current, ...additions]);
      const added = next.length - current.length;
      save(next);
      setNotice(exists ? (t('This course is already in your trip.', '이미 추가한 코스입니다.')) : lang === 'ja' ? `${added ? `${added}件を追加しました。` : '追加済み、または訪問先の情報がありません。'}${imported.missing ? ` ${imported.missing}件の詳細リンクがありません。` : ''}` : lang === 'zh-CN' ? `${added ? `已添加${added}个景点。` : '已添加或暂无可添加的景点。'}${imported.missing ? ` ${imported.missing}个景点无详情链接。` : ''}` : en ? `${added ? `${added} added.` : exists || incoming.length ? 'Already in your trip.' : 'No published stops to add.'}${imported.missing ? ` ${imported.missing} stops have no detail links.` : ''}${next.length === TRIP_LIMIT ? ` Limit: ${TRIP_LIMIT} places.` : ''}`
        : `${added ? `${added}곳을 추가했습니다.` : exists || incoming.length ? '이미 일정에 추가한 장소입니다.' : '추가할 방문지 정보가 없습니다.'}${imported.missing ? ` 상세 링크가 없는 ${imported.missing}곳은 이름만 표시합니다.` : ''}${next.length === TRIP_LIMIT ? ` 최대 ${TRIP_LIMIT}곳까지 담을 수 있습니다.` : ''}`);
    } else setStops(current);
    dialog.current?.showModal();
  }
  async function copyTrip(text: string, language = shareLang) {
    try {
      if (!navigator.clipboard?.writeText) throw new Error('Clipboard unavailable');
      await navigator.clipboard.writeText(text);
      if (currentShareLanguage.current !== language) return;
      setNotice(t('Trip copied.', '여행 일정을 복사했습니다.'));
    } catch {
      if (currentShareLanguage.current !== language) return;
      setNotice(t('Could not copy. Select and copy the trip text below.', '복사하지 못했습니다. 아래 일정 내용을 선택해 복사해 주세요.'));
      setCopyFallback(text);
    }
  }
  async function shareTrip() {
    const url = tripLink(stops, shareLang);
    const text = url ?? tripShareText(stops, shareLang, (await import('./tripLocalePairs.json')).default);
    if (!text) return;
    setCopyFallback('');
    if (!navigator.share) { await copyTrip(text); return; }
    try {
      await navigator.share(url ? { title: tripTitle(shareLang), url } : { title: tripTitle(shareLang), text });
      setNotice(t('Trip shared.', '여행 일정을 공유했습니다.'));
    } catch (error) {
      if (error != null && typeof error === 'object' && 'name' in error && error.name === 'AbortError') {
        setNotice(t('Sharing cancelled.', '공유를 취소했습니다.'));
        return;
      }
      await copyTrip(text);
    }
  }
  const legs = stops.slice(1).map((s, i) => tripDistance(stops[i], s));
  const incomplete = legs.some(d => d == null);
  const allUnknown = legs.length > 0 && legs.every(d => d == null);
  const total = legs.reduce<number>((sum, d) => sum + (d ?? 0), 0);
  const dragFrom = drag.preview ? stops.findIndex(stop => identity(stop) === drag.preview?.key) : -1;
  return <>
    {!attraction && !itinerary && hasTripLink && <Suspense fallback={null}><TripLinkPreview lang={lang} hasUnsavedTrip={hasUnsavedTrip} /></Suspense>}
    {!autoOpen && <button type="button" className="place-btn" onClick={open}>{replaceAttraction ? t('Swap current place / add to trip', '현재 장소 대신 일정에 담기') : attraction || itinerary ? (itinerary && !singlePlace) || attraction?.contentTypeId === '25' ? (t('Add course stops to my trip', '코스 방문지를 내 일정에 추가')) : (t('Add to my trip', '내 일정에 추가')) : hub.title}</button>}
    {typeof document !== 'undefined' && createPortal(<dialog ref={dialog} className="place-trip-dialog" onCancel={() => { setEditorOpen(false); drag.cancel(); setMore(null); }} onClose={() => { setEditorOpen(false); drag.cancel(); }} aria-labelledby={`trip-title-${helpId}`}>
      <header className="place-trip-heading">
        <div><h2 id={`trip-title-${helpId}`}>{hub.title}</h2>{section==='schedule'&&legs.some(d => d != null) && <p className="place-trip-total"><span>{t('Straight line', '전체 직선거리')}</span><strong>{distanceLabel(total)}</strong>{incomplete && <small>{t('Known legs only', '확인된 구간만')}</small>}</p>}</div>
        <div className="place-trip-heading-actions">{section==='schedule'&&undo && <button type="button" className="trip-icon-button" aria-label={t('Undo', '되돌리기')} title={t('Undo', '되돌리기')} onClick={() => { drag.cancel(); const previous = undo; setUndo(null); save(previous); if (undoFocus.current) focusVisit(undoFocus.current); setNotice(t('Last change undone.', '마지막 변경을 되돌렸습니다.')); }}><Undo2 size={19} /></button>}
        <button type="button" data-trip-close className="trip-icon-button" aria-label={t('Close', '닫기')} onClick={close}><X size={22} /></button></div>
      </header>
      <nav className="travel-hub-tabs" role="tablist" aria-label={hub.nav}>{(['schedule','stamps','records'] as const).map(value=><button type="button" role="tab" id={`travel-tab-${helpId}-${value}`} aria-controls={`travel-panel-${helpId}-${value}`} aria-selected={section===value} tabIndex={section===value?0:-1} key={value} onClick={()=>chooseSection(value)} onKeyDown={event=>{const values=['schedule','stamps','records'] as const;const index=values.indexOf(value);const next=event.key==='ArrowRight'?values[(index+1)%3]:event.key==='ArrowLeft'?values[(index+2)%3]:event.key==='Home'?values[0]:event.key==='End'?values[2]:undefined;if(next){event.preventDefault();chooseSection(next);document.getElementById(`travel-tab-${helpId}-${next}`)?.focus();}}}>{hub[value]} <span>{value==='schedule'?stops.length:value==='stamps'?stampCount:recordState.records.length}</span></button>)}</nav>
      <div ref={body} className="place-trip-body">
        <div hidden={section!=='stamps'} role="tabpanel" id={`travel-panel-${helpId}-stamps`} aria-labelledby={`travel-tab-${helpId}-stamps`}>{editorOpen&&<VisitPassport lang={lang} mode="embedded"/>}<a className="place-btn" href={lang==='ko'?'/':lang==='en'?'/en/place':lang==='ja'?'/ja':'/zh-cn'}>{hub.explore}</a></div>
        <div hidden={section!=='records'} role="tabpanel" id={`travel-panel-${helpId}-records`} aria-labelledby={`travel-tab-${helpId}-records`}>{!recordState.error&&!recordState.records.length&&<p className="travel-hub-help">{hub.emptyRecords}</p>}{editorOpen&&section==='records'&&<Suspense fallback={null}><TravelRecordReview lang={lang} embedded/></Suspense>}</div>
        <div role="tabpanel" id={`travel-panel-${helpId}-schedule`} aria-labelledby={`travel-tab-${helpId}-schedule`} hidden={section!=='schedule'}>
        <div className="place-trip-feedback" role="status" aria-live="polite">{notice}</div>
        {storageFailed && <p role="alert">{t('This browser could not save your trip. Changes remain here until you leave.', '이 브라우저에 일정을 저장하지 못했습니다. 화면을 벗어나면 변경 내용이 사라질 수 있습니다.')}</p>}
        {!stops.length && <div className="place-trip-empty"><Route size={32} /><h3>{t('Where would you like to go?', '어디로 떠나볼까요?')}</h3><p>{t('Add places from their detail pages.', '장소 상세 화면에서 방문할 곳을 추가해 주세요.')}</p></div>}
        {stops.length > 1 && <p className="place-trip-hint"><GripVertical size={16} aria-hidden="true" />{t('Drag the left handles to change visit order.', '왼쪽 손잡이를 끌어 순서를 바꾸세요.')}</p>}
        <div className="place-trip-layout">
          <ol className={`place-trip-timeline ${drag.preview ? 'is-drag-preview' : ''}`} aria-label={t('Visit order', '방문 순서')}>{stops.map((stop, i) => {
            const key = identity(stop);
            const displayed = tripPresentation(stop, lang, pairs);
            const from = dragFrom;
            const shifted = drag.preview && i !== from && (from < drag.preview.target ? i > from && i <= drag.preview.target : i >= drag.preview.target && i < from);
            const translate = drag.preview?.key === key ? drag.preview.offset : shifted ? (from < drag.preview!.target ? -drag.preview!.height : drag.preview!.height) : 0;
            return <li key={key} data-trip-row={key} data-active={selectedVisit===key||undefined} data-drop-side={drag.preview && drag.preview.target > dragFrom ? 'after' : 'before'} className={`${drag.preview?.key === key ? 'is-dragging' : ''} ${drag.preview?.target === i ? 'is-drop-target' : ''}`}>
              <div className="place-trip-row" style={translate || drag.preview?.key === key ? { transform: `translateY(${translate}px)${drag.preview?.key === key ? ' scale(1.015)' : ''}` } : undefined}>
                <button type="button" className="trip-icon-button place-trip-grip" data-trip-grip={key} aria-label={`${displayed.name} ${t('reorder', '순서 바꾸기')}`} aria-describedby={helpId}
                  onPointerDown={event => drag.start(event, key, i)} onLostPointerCapture={drag.lostCapture}
                  onKeyDown={event => { if (event.key === 'ArrowUp' || event.key === 'ArrowDown') { event.preventDefault(); moveTo(key, i + (event.key === 'ArrowUp' ? -1 : 1)); } }}><GripVertical size={19} /></button>
                {drag.preview?.key === key && <span className="place-trip-drop-label">{lang === 'ja' ? `${drag.preview.target + 1}番目へ` : lang === 'zh-CN' ? `移至第${drag.preview.target + 1}站` : en ? `Move to ${drag.preview.target + 1}` : `${drag.preview.target + 1}번째로 이동`}</span>}
                <button type="button" className="place-trip-waypoint" data-trip-select={key} aria-pressed={selectedVisit===key} aria-label={`${i+1}. ${displayed.name} · ${t('Select visit','방문지 선택')}`} onClick={()=>selectVisit(i)}>{String(i+1).padStart(2,'0')}</button>
                <div className="place-trip-place">{stop.id ? <><a href={displayed.href}>{displayed.name}</a>{displayed.fallback && <small lang={lang}>{lang === 'ja' ? '原文の言語' : lang === 'zh-CN' ? '原始语言' : lang === 'ko' ? '원문 언어' : 'Original language'}: {displayed.lang === 'ko' ? '한국어' : 'English'}</small>}</> : <span>{displayed.name}<small>{t('Detail unavailable', '상세 정보 없음')}</small></span>}
                  {i > 0 && legs[i - 1] != null && <p>{t('From previous stop · straight line', '이전 장소에서 직선')} {distanceLabel(legs[i - 1]!)}</p>}
                </div>
                <button type="button" className="trip-icon-button" aria-label={`${displayed.name} ${t('More', '더보기')}`} aria-expanded={more === key} onClick={() => setMore(more === key ? null : key)}><MoreHorizontal size={21} /></button>
              </div>
              {more === key && <div className="place-trip-row-actions" role="group" aria-label={`${displayed.name} ${t('edit', '편집')}`}>
                <button type="button" disabled={i === 0} aria-label={`${displayed.name} ${t('move up', '위로')}`} onClick={() => moveTo(key, i - 1)}><ArrowUp size={16} />{t('Up', '위로')}</button>
                <button type="button" disabled={i === stops.length - 1} aria-label={`${displayed.name} ${t('move down', '아래로')}`} onClick={() => moveTo(key, i + 1)}><ArrowDown size={16} />{t('Down', '아래로')}</button>
                <button type="button" aria-label={`${displayed.name} ${t('remove', '삭제')}`} onClick={() => removeStop(i)}><Trash2 size={16} />{t('Remove', '삭제')}</button>
              </div>}
            </li>;
          })}</ol>
          {stops.filter(stop => coordinates(stop.latitude, stop.longitude)).length > 1 && <details className="place-trip-route" open><summary><Route size={17} />{t('Route overview', '방문 순서 개요')}<ChevronDown className="place-trip-chevron" size={17} /></summary><TripOverview stops={stops} lang={lang} selected={stops.findIndex(stop=>identity(stop)===selectedVisit)} onSelect={index=>selectVisit(index,true)} /></details>}
        </div>
        <p id={helpId} className="place-trip-sr">{t('Use up and down arrow keys to reorder. Escape cancels dragging.', '위아래 방향키로 순서를 바꿀 수 있습니다. Escape를 누르면 끌기를 취소합니다.')}</p>
        {stops.length > 1 && <p className="place-trip-summary">{allUnknown && (t('Known legs only: Unavailable because place coordinates are missing. ', '장소 위치 정보가 없어 직선거리를 계산할 수 없습니다. '))}{t('Travel routes and times may differ.', '실제 이동 경로와 소요 시간은 다릅니다.')}</p>}
        {copyFallback && <label className="place-trip-copy">{t('Trip text to copy', '복사할 여행 일정')}<textarea readOnly value={copyFallback} onFocus={event => event.currentTarget.select()} /></label>}
        </div>
      </div>
      <footer className="place-trip-footer" hidden={section!=='schedule'}>
        {stops.length > 0 && !tripLink(stops, shareLang) && <p className="place-trip-link-help">{lang === 'ja' ? '詳細リンクのないスポットが含まれるため、旅程をテキストで共有します。' : lang === 'zh-CN' ? '行程包含无详情链接的景点，将以文字分享。' : en ? 'Some stops have no detail link. Share this trip as text.' : '상세 링크가 없는 장소가 있어 일정 내용을 텍스트로 공유합니다.'}</p>}
        <label className="place-trip-share-language">{t('Share language', '공유 언어')} <select aria-label={t('Share language', '공유 언어')} value={shareLang} onChange={event => { setShareLang(event.target.value as TripLanguage); setCopyFallback(''); setNotice(''); }}><option value="ko">한국어</option><option value="en">English</option><option value="ja">日本語</option><option value="zh-CN">简体中文</option></select></label>
        <div className="place-trip-share-actions"><button type="button" disabled={!tripLink(stops, shareLang)} onClick={() => { const url = tripLink(stops, shareLang); if (url) void copyTrip(url); }}>{lang === "ja" ? "リンクをコピー" : lang === "zh-CN" ? "复制链接" : en ? "Copy link" : "링크 복사"}</button><button type="button" className="place-trip-primary" disabled={!stops.length} onClick={shareTrip}><Share2 size={18} />{t('Share trip', '여행 일정 공유')}</button><button type="button" disabled={!stops.length} onClick={async () => { setCopyFallback(''); const verified = (await import('./tripLocalePairs.json')).default; await copyTrip(tripShareText(stops, shareLang, verified)); }}><Copy size={18} />{t('Copy trip text', '여행 일정 복사')}</button></div>
      </footer>
    </dialog>, document.body)}
  </>;
}

function TripOverview({ stops, lang, selected, onSelect }: { stops: TripStop[]; lang: TripLanguage; selected:number; onSelect:(index:number)=>void }) {
  const t = (english: string, korean: string) => tripCopy(lang, english, korean);
  const points = stops.map(s => coordinates(s.latitude, s.longitude));
  const known = points.filter(p => p != null);
  if (known.length < 2) return null;
  const lat = known.map(p => p[0]), lon = known.map(p => p[1]);
  const scaleX = Math.cos(lat.reduce((a,b) => a+b,0) / lat.length * Math.PI / 180);
  const minX = Math.min(...lon) * scaleX, maxX = Math.max(...lon) * scaleX;
  const minY = Math.min(...lat), maxY = Math.max(...lat);
  const scale = 220 / Math.max(maxX - minX, maxY - minY, 0.001);
  const plot = (p: [number, number]) => [140 + (p[1] * scaleX - (minX + maxX) / 2) * scale, 140 - (p[0] - (minY + maxY) / 2) * scale];
  return <figure className="place-trip-overview"><svg viewBox="0 0 280 280" role="group" aria-label={t('Numbered straight-line trip overview; missing locations break the line', '방문 순서와 직선거리 개요. 위치 정보가 없는 구간은 연결하지 않습니다')}>
    {points.map((p, i) => { const previous = points[i-1]; if (!p || !previous) return null; const a = plot(previous), b = plot(p); return <line key={`leg-${i}`} x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} />; })}
    {points.map((p, i) => { if (!p) return null; const [x,y] = plot(p); return <g key={i} role="button" tabIndex={0} aria-label={`${i+1}. ${stops[i].name}`} aria-pressed={selected===i} onClick={()=>onSelect(i)} onKeyDown={event=>{if(event.key==='Enter'||event.key===' '){event.preventDefault();onSelect(i);}}}><circle className="place-trip-hit" cx={x} cy={y} r="28"/><circle cx={x} cy={y} r="14"/><text x={x} y={y} dy=".35em" textAnchor="middle">{i+1}</text></g>; })}
  </svg><figcaption>{t('Straight lines between known places', '위치가 확인된 장소를 직선으로 연결했습니다')}</figcaption></figure>;
}
