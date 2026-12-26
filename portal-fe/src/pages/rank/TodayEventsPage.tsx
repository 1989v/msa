import { useEffect, useRef, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { fetchAdministrativeRegions, searchAttractions, type Attraction } from '../../api/placeApi';
import Footer from '../../components/Footer';
import ThemeToggle from '../../components/ThemeToggle';
import { useHeritageSurface } from '../../hooks/useHeritageSurface';
import { attractionSourceName, placeIntroText, placeUrl, rankUrl, TODAY_EVENTS_META } from '../../seo/copy.mjs';
import { effectivePeriod, eventRange, todayKst } from '../../seo/eventSchedule';
import { useSeo } from '../../seo/useSeo';
import RankWebNav from './RankWebNav';
import { useCafeDesktop } from './useCafeDesktop';
import AppInstallMenu from '../../components/shell/AppInstallMenu';
import { resolveExplorerHref } from '../../shell/serviceHref';
import { secureImageUrl } from '../place/placeView';
import { EVENT_KINDS, EVENT_PERIODS, fetchEventHighlights, todayEventsQuery, type EventKind, type EventPeriod } from './todayEvents';
import './RankPage.css';
import './TodayEventsPage.css';

function eventVenue(event: Attraction) {
  return placeIntroText(event.introRaw, 'eventplace') || [event.sidoName, event.sigunguName].filter(Boolean).join(' ') || event.address;
}

// Date-only values stay in the calendar, without the visitor's timezone shifting a day.
function EventDates({ event }: { event: Attraction }) {
  const period = effectivePeriod(event.eventStart, event.eventEnd);
  const validDate = (value: string) => /^\d{4}-\d{2}-\d{2}$/.test(value)
    && !Number.isNaN(Date.parse(`${value}T00:00:00Z`))
    && new Date(`${value}T00:00:00Z`).toISOString().slice(0, 10) === value;
  if (!period || !validDate(period.start) || !validDate(period.end)) return <p className="today-event-dates">일정은 행사 상세에서 확인해 주세요.</p>;
  const label = (value: string, year: boolean) => `${year ? `${Number(value.slice(0, 4))}년 ` : ''}${Number(value.slice(5, 7))}월 ${Number(value.slice(8))}일`;
  const startYear = period.start.slice(0, 4);
  return <p className="today-event-dates"><time dateTime={period.start}>{label(period.start, startYear !== todayKst().slice(0, 4))}</time>
    {period.end !== period.start && <> ~ <time dateTime={period.end}>{label(period.end, startYear !== period.end.slice(0, 4))}</time></>}
  </p>;
}

function EventPoster({ events }: { events: Attraction[] }) {
  const [failed, setFailed] = useState<string[]>([]);
  const [loaded, setLoaded] = useState('');
  const candidates = events.flatMap(event => {
    const source = attractionSourceName(event.source, 'ko');
    if (!source) return [];
    return [...new Set([event.imageUrl, event.thumbnailUrl].filter((url): url is string => !!url))]
      .map(url => ({ event, url: secureImageUrl(url), source }));
  });
  const candidate = candidates.find(photo => !failed.includes(photo.url));
  if (!candidate) return null;
  const { event, url, source } = candidate;
  return <div className="today-events-poster" hidden={loaded !== url}>
    <a href={placeUrl('ko', `/attractions/${encodeURIComponent(event.id)}`)}>
      <img src={url} alt="" width={144} height={176} onLoad={() => setLoaded(url)} onError={() => setFailed(previous => [...previous, url])} />
      <div className="today-events-poster-caption"><strong>{event.title}</strong>{eventVenue(event) && <span>{eventVenue(event)}</span>}<EventDates event={event} /><small>사진 출처: {source}</small></div>
    </a>
  </div>;
}

function EventPhoto({ event }: { event: Attraction }) {
  const photos = [...new Set([event.thumbnailUrl, event.imageUrl].filter((url): url is string => !!url))];
  const [failed, setFailed] = useState<string[]>([]);
  const photo = photos.find(url => !failed.includes(url));
  return <span className="today-event-photo" aria-hidden="true">
    {photo ? <img src={secureImageUrl(photo)} alt="" width={96} height={96} loading="lazy" onError={() => setFailed(previous => [...previous, photo])} />
      : <><svg viewBox="0 0 32 32" fill="none" stroke="currentColor" strokeWidth="1.5"><rect x="5" y="7" width="22" height="21" rx="3" /><path d="M5 13h22M11 4v6M21 4v6M11 18h4M18 18h4M11 23h4" /></svg><span>행사 안내</span></>}
  </span>;
}

function EventList({ events }: { events: Attraction[] }) {
  return <ul className="today-events-list">{events.map(event => <li key={event.id}>
    <a className="today-event" href={placeUrl('ko', `/attractions/${encodeURIComponent(event.id)}`)}>
      <EventPhoto event={event} />
      <div className="today-event-body"><h3>{event.title}</h3>
        <p className="today-event-place">{eventVenue(event) || '장소는 행사 상세에서 확인해 주세요.'}</p>
        <EventDates event={event} />
      </div>
    </a>
  </li>)}</ul>;
}

export default function TodayEventsPage() {
  useHeritageSurface();
  const desktop = useCafeDesktop();
  const [params, setParams] = useSearchParams();
  const sido = /^\d{2}$/.test(params.get('region') ?? '') ? params.get('region')! : '';
  const kind: EventKind = EVENT_KINDS.find(value => value === params.get('kind')) ?? '전체';
  const period: EventPeriod = EVENT_PERIODS.find(item => item.value === params.get('period'))?.value ?? 'today';
  const keyword = (params.get('q') ?? '').trim();
  const [draft, setDraft] = useState(keyword);
  const [previousKeyword, setPreviousKeyword] = useState(keyword);
  if (previousKeyword !== keyword) {
    setPreviousKeyword(keyword);
    setDraft(keyword);
  }
  const rawPage = Number(params.get('page') ?? 0);
  const page = Number.isSafeInteger(rawPage) && rawPage >= 0 ? rawPage : 0;
  const [today, setToday] = useState(todayKst);
  useEffect(() => {
    const timer = window.setInterval(() => setToday(todayKst()), 30_000);
    return () => window.clearInterval(timer);
  }, []);
  const regions = useQuery({
    queryKey: ['event-regions'], queryFn: () => fetchAdministrativeRegions({ level: 'SIDO', lang: 'ko' }), staleTime: 3_600_000,
  });
  const query = todayEventsQuery(sido, kind, period, keyword);
  const list = useQuery({
    queryKey: ['today-events', today, sido, kind, period, keyword, page],
    queryFn: () => searchAttractions({ ...query, sort: 'eventStart', page, size: 20 }),
    staleTime: 60_000, retry: false,
  });
  const highlights = useQuery({
    queryKey: ['today-event-highlights', today, sido, kind, period, keyword],
    queryFn: () => fetchEventHighlights(query), staleTime: 60_000, retry: false,
  });
  useSeo({ ...TODAY_EVENTS_META, lang: 'ko', canonical: rankUrl('/events'), noindex: !!sido || kind !== '전체' || page > 0 || period !== 'today' || !!keyword });
  function changeFilter(key: string, value: string) {
    const next = new URLSearchParams(params);
    if (value) next.set(key, value); else next.delete(key);
    next.delete('page');
    setParams(next);
  }
  const basis = highlights.data?.basis;
  const regionSelect = useRef<HTMLSelectElement>(null);
  const scheduleTitle = useRef<HTMLHeadingElement>(null);
  const previousQuery = useRef({ page, sido, kind, period, keyword });
  const focusPage = useRef(false);
  useEffect(() => {
    if (previousQuery.current.page !== page && previousQuery.current.sido === sido && previousQuery.current.kind === kind && previousQuery.current.period === period && previousQuery.current.keyword === keyword) focusPage.current = true;
    previousQuery.current = { page, sido, kind, period, keyword };
    if (focusPage.current && !list.isFetching) {
      scheduleTitle.current?.focus({ preventScroll: true });
      scheduleTitle.current?.scrollIntoView?.({ block: 'start' });
      focusPage.current = false;
    }
  }, [page, sido, kind, period, keyword, list.isFetching]);
  function changePage(value: number) {
    const next = new URLSearchParams(params);
    if (value) next.set('page', String(value)); else next.delete('page');
    setParams(next);
  }
  function resetFilters() {
    const next = new URLSearchParams(params);
    for (const key of ['region', 'kind', 'period', 'q', 'page']) next.delete(key);
    setParams(next);
    setDraft('');
    regionSelect.current?.focus();
  }
  const filtered = !!sido || kind !== '전체' || period !== 'today' || !!keyword;
  const periodOption = EVENT_PERIODS.find(item => item.value === period)!;
  const range = eventRange(periodOption.status, today);
  const scheduleLabel = period === 'today' ? '오늘 진행 중인 행사' : `${periodOption.label} 행사`;
  const popular = highlights.data && highlights.data.basis !== 'schedule' ? highlights.data : null;
  return <>{desktop && <RankWebNav />}<div className="rank-page today-events-page">
    <header className="today-events-header">
      <nav className="today-events-bar" aria-label="탐색 경로"><a className="today-events-brand" href={resolveExplorerHref('rank', '/rank')}><span aria-hidden="true">1989v</span> 랭킹 홈</a>{!desktop && <span className="today-events-utilities"><AppInstallMenu /><ThemeToggle /></span>}</nav>
      <div className="today-events-hero"><div className="today-events-intro"><h1>{TODAY_EVENTS_META.heading}</h1><p>지역과 기간을 골라 축제와 공연을 찾아보세요.</p>
        <p className="today-events-date"><time dateTime={today}>{today}</time><span>한국 시간 기준</span></p></div>
        {desktop && !list.isError && <EventPoster events={list.data?.attractions ?? []} />}
      </div>
    </header>
    <main className="today-events-main">
      <div className="today-events-controls">
        <form className="today-events-search" role="search" onSubmit={event => { event.preventDefault(); setDraft(draft.trim()); changeFilter('q', draft.trim()); }}>
          <label htmlFor="today-event-keyword">검색어</label>
          <div><input id="today-event-keyword" type="search" value={draft} onChange={event => setDraft(event.target.value)} placeholder="행사 이름 검색" /><button type="submit">검색</button></div>
        </form>
        <div className="today-events-periods" role="group" aria-label="행사 기간">
          {EVENT_PERIODS.map(item => <button key={item.value} aria-pressed={period === item.value} onClick={() => changeFilter('period', item.value === 'today' ? '' : item.value)}>{item.label}</button>)}
        </div>
        {period !== 'today' && <p className="today-events-note today-events-period-note">{range.endGte} ~ {range.startLte} · 한국 시간 기준</p>}
        <div className="today-events-toolbar">
          <label htmlFor="today-event-region">지역</label><select ref={regionSelect} id="today-event-region" value={sido} onChange={event => changeFilter('region', event.target.value)}>
            <option value="">전국</option>
            {sido && !regions.data?.some(region => region.code === sido) && <option value={sido}>선택한 지역 ({sido})</option>}
            {regions.data?.map(region => <option key={region.code} value={region.code}>{region.name}</option>)}
          </select>
          {(filtered || page > 0) && <button className="today-events-reset" onClick={resetFilters}>조건 초기화</button>}
        </div>
        <div className="today-events-kinds" role="group" aria-label="행사 종류">
          {EVENT_KINDS.map(value => <button key={value} aria-pressed={value === kind} onClick={() => changeFilter('kind', value === '전체' ? '' : value)}>{value}</button>)}
        </div>
        {regions.isError && <p className="today-events-note" role="alert">지역 목록을 불러오지 못했습니다. <button onClick={() => void regions.refetch()}>지역 다시 불러오기</button></p>}
      </div>
      <div className={`today-events-results${popular ? ' today-events-results--popular' : ''}`}>
        {popular && <section className="today-events-popular" aria-labelledby="today-highlight-title">
          <div className="today-events-section-head"><h2 id="today-highlight-title">{basis === 'clicked' ? '관광지 목록에서 많이 누른 행사' : '회원이 많이 찜한 행사'}</h2></div>
          <EventList events={popular.result.attractions} />
        </section>}
        <section className="today-events-schedule" aria-labelledby="today-all-title" aria-busy={list.isFetching}>
          <div className="today-events-section-head"><h2 ref={scheduleTitle} tabIndex={-1} id="today-all-title" aria-live="polite">{scheduleLabel}{list.data && !list.isError ? ` (${list.data.totalElements})` : ''}</h2><span>시작일순</span></div>
          {list.isLoading && <div className="today-events-state" role="status">행사를 불러오는 중…</div>}
          {list.isError && <div className="today-events-state" role="alert"><p>행사를 불러오지 못했습니다.</p><button onClick={() => void list.refetch()}>다시 불러오기</button></div>}
          {list.data && !list.isError && <>
            {list.data.attractions.length ? <EventList events={list.data.attractions} /> : <div className="today-events-state" role="status">
              <p>{page > 0 ? '이 페이지에 표시할 행사가 없습니다.' : keyword ? `‘${keyword}’ 검색 결과가 없습니다.` : '이 조건에 맞는 행사가 없습니다. 기간이나 지역을 바꿔 보세요.'}</p>
              <div className="today-events-recovery">
                {page > 0 && <button onClick={() => changePage(0)}>첫 페이지로</button>}
                {keyword && <button onClick={() => changeFilter('q', '')}>검색어 지우기</button>}
                {sido && <button onClick={() => changeFilter('region', '')}>전국에서 찾기</button>}
                {kind !== '전체' && <button onClick={() => changeFilter('kind', '')}>모든 종류 보기</button>}
                {period !== 'today' && <button onClick={() => changeFilter('period', '')}>오늘 행사 보기</button>}
                {filtered && <button onClick={resetFilters}>조건 초기화</button>}
              </div>
            </div>}
            {(page > 0 || list.data.totalPages > 1) && <nav className="today-events-pagination" aria-label="행사 목록 페이지">
              <button disabled={page === 0} onClick={() => changePage(page - 1)}>이전</button>
              <span>{page + 1}{list.data.totalPages > page ? ` / ${list.data.totalPages}` : ''} 페이지</span>
              <button disabled={page + 1 >= list.data.totalPages} onClick={() => changePage(page + 1)}>다음</button>
            </nav>}
          </>}
        </section>
      </div>
      <details className="today-events-disclosure">
        <summary>출처와 집계 기준</summary>
        <div>
          {highlights.isLoading && <p role="status">클릭·찜 자료를 확인하는 중…</p>}
          {highlights.isError && <p role="status">클릭·찜 자료를 확인하지 못했습니다. 전체 일정은 위에서 볼 수 있습니다.</p>}
          {highlights.data?.unavailable && <p role="status">클릭·찜 자료 일부를 확인하지 못했습니다.</p>}
          {basis === 'schedule' && <p>클릭·찜 자료가 부족해 전체 일정을 보여 줍니다.</p>}
          {basis === 'clicked' && <p>관광지 탐색과 통합 검색에서 최근 14일 동안 누른 사람이 많은 순입니다. 5명 이상인 행사만 보여 줍니다.</p>}
          {basis === 'saved' && <p>클릭 자료가 부족해 이 행사를 찜한 회원이 많은 순으로 보여 줍니다. 3명 이상인 행사만 포함합니다.</p>}
          {popular && [...new Set(popular.result.attractions.map(event => event.signalsAsOf).filter(Boolean))].map(date => <p key={date}>관광지 클릭·찜 집계: {date} 기준</p>)}
          <p>클릭 출처: 관광지 탐색·통합 검색의 관광지 선택 기록. 찜 출처: 회원의 관광지 찜. 이 랭킹 화면의 클릭·찜 통계는 수집하지 않습니다.</p>
          <p>전체 일정은 시작일이 빠른 순입니다. 같은 날이면 행사 번호순으로 보여 줍니다.</p>
          <p>한국관광공사에 등록된 행사 종류로 찾습니다. 운영 시간과 휴무일은 행사 상세에서 확인해 주세요.</p>
          <p>출처: 한국관광공사 TourAPI. 일정은 변경될 수 있습니다. 행사 상세의 공식 안내를 확인해 주세요.</p>
        </div>
      </details>
    </main>
    <Footer lang="ko" />
  </div></>;
}
