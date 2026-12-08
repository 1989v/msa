import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { fetchAdministrativeRegions, searchAttractions, type Attraction } from '../../api/placeApi';
import Footer from '../../components/Footer';
import ThemeToggle from '../../components/ThemeToggle';
import { useHeritageSurface } from '../../hooks/useHeritageSurface';
import { placeUrl, rankUrl, TODAY_EVENTS_META } from '../../seo/copy.mjs';
import { todayKst } from '../../seo/eventSchedule';
import { useSeo } from '../../seo/useSeo';
import EventLine from '../place/EventLine';
import RankWebNav from './RankWebNav';
import { useCafeDesktop } from './useCafeDesktop';
import AppInstallMenu from '../../components/shell/AppInstallMenu';
import { resolveExplorerHref } from '../../shell/serviceHref';
import { secureImageUrl } from '../place/placeView';
import { EVENT_KINDS, fetchEventHighlights, todayEventsQuery, type EventKind } from './todayEvents';
import './RankPage.css';
import './TodayEventsPage.css';

function EventList({ events }: { events: Attraction[] }) {
  return <ul className="today-events-list">{events.map(event => <li key={event.id}>
    <a className="today-event" href={placeUrl('ko', `/attractions/${encodeURIComponent(event.id)}`)}>
      {(event.thumbnailUrl || event.imageUrl) && <img src={secureImageUrl(event.thumbnailUrl || event.imageUrl!)} alt="" width={112} height={84} loading="lazy" />}
      <div><h3>{event.title}</h3><p>{[event.sidoName, event.sigunguName].filter(Boolean).join(' ') || event.address}</p>
        <EventLine attraction={event} lang="ko" />
        {event.signalsAsOf && <p className="today-events-note">관광지 클릭·찜 집계: {event.signalsAsOf} 기준</p>}
        <span className="today-event-detail">행사 상세 보기</span>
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
  const query = todayEventsQuery(sido, kind);
  const list = useQuery({
    queryKey: ['today-events', today, sido, kind, page],
    queryFn: () => searchAttractions({ ...query, sort: 'eventStart', page, size: 20 }),
    staleTime: 60_000, retry: false,
  });
  const highlights = useQuery({
    queryKey: ['today-event-highlights', today, sido, kind],
    queryFn: () => fetchEventHighlights(query), staleTime: 60_000, retry: false,
  });
  useSeo({ ...TODAY_EVENTS_META, lang: 'ko', canonical: rankUrl('/events'), noindex: !!sido || kind !== '전체' || page > 0 });
  function changeFilter(key: string, value: string) {
    const next = new URLSearchParams(params);
    if (value) next.set(key, value); else next.delete(key);
    next.delete('page');
    setParams(next);
  }
  const basis = highlights.data?.basis;
  return <>{desktop && <RankWebNav />}<div className="rank-page today-events-page">
    <header className="rank-header">
      <nav className="rank-header__bar" aria-label="탐색 경로"><a href={resolveExplorerHref('rank', '/rank')}>랭킹 홈</a>{!desktop && <><AppInstallMenu /><ThemeToggle /></>}</nav>
      <h1 className="rank-header__title kh-display">{TODAY_EVENTS_META.heading}</h1>
      <p className="rank-header__subtitle">{TODAY_EVENTS_META.description}</p>
    </header>
    <main className="today-events-main">
      <p><time dateTime={today}>{today}</time> · 한국 시간 기준</p>
      <div className="today-events-filters">
        <label>지역<select value={sido} onChange={event => changeFilter('region', event.target.value)}>
          <option value="">전국</option>
          {sido && !regions.data?.some(region => region.code === sido) && <option value={sido}>선택한 지역 ({sido})</option>}
          {regions.data?.map(region => <option key={region.code} value={region.code}>{region.name}</option>)}
        </select></label>
        <label>행사 종류<select value={kind} onChange={event => changeFilter('kind', event.target.value === '전체' ? '' : event.target.value)}>
          {EVENT_KINDS.map(value => <option key={value}>{value}</option>)}
        </select></label>
      </div>
      {regions.isError && <p role="alert">지역 목록을 불러오지 못했습니다. <button className="kh-button kh-button-ghost" onClick={() => void regions.refetch()}>지역 다시 불러오기</button></p>}
      <p className="today-events-note">한국관광공사에 등록된 행사 종류로 찾습니다. 운영 시간과 휴무일은 행사 상세에서 확인해 주세요.</p>
      <p className="today-events-note">클릭 출처: 관광지 탐색·통합 검색의 관광지 선택 기록. 찜 출처: 회원의 관광지 찜. 이 랭킹 화면의 클릭·찜 통계는 수집하지 않습니다.</p>
      {highlights.isLoading && <p role="status">클릭·찜 자료를 확인하는 중…</p>}
      {highlights.isError && <p role="status">클릭·찜 자료를 확인하지 못했습니다. 전체 일정은 아래에서 볼 수 있습니다.</p>}
      {highlights.data?.unavailable && <p role="status">클릭·찜 자료 일부를 확인하지 못했습니다.</p>}
      {highlights.data && highlights.data.basis !== 'schedule' && <section aria-labelledby="today-highlight-title">
        <h2 id="today-highlight-title">{basis === 'clicked' ? '관광지 목록에서 많이 누른 행사' : '회원이 많이 찜한 행사'}</h2>
        <p className="today-events-note">{basis === 'clicked'
          ? '관광지 탐색과 통합 검색에서 최근 14일 동안 누른 사람이 많은 순입니다. 5명 이상인 행사만 보여 줍니다.'
          : '클릭 자료가 부족해 이 행사를 찜한 회원이 많은 순으로 보여 줍니다. 3명 이상인 행사만 포함합니다.'}</p>
        <EventList events={highlights.data.result.attractions} />
      </section>}
      <section aria-labelledby="today-all-title" aria-busy={list.isFetching}>
        <h2 id="today-all-title">오늘 진행 중인 행사{list.data ? ` (${list.data.totalElements})` : ''}</h2>
        {basis === 'schedule' && <p className="today-events-note">클릭·찜 자료가 부족해 전체 일정을 보여 줍니다.</p>}
        <p className="today-events-note">시작일이 빠른 순입니다. 같은 날이면 행사 번호순으로 보여 줍니다.</p>
        {list.isLoading && <p role="status">행사를 불러오는 중…</p>}
        {list.isError && <p role="alert">행사를 불러오지 못했습니다. <button className="kh-button kh-button-ghost" onClick={() => void list.refetch()}>다시 불러오기</button></p>}
        {list.data && !list.isError && <>
          {list.data.attractions.length ? <EventList events={list.data.attractions} /> : <p role="status">이 조건으로 오늘 진행 중인 행사가 없습니다. 지역이나 행사 종류를 바꿔 보세요.</p>}
          <nav className="today-events-pagination" aria-label="행사 목록 페이지">
            {page > 0 && <button className="kh-button kh-button-ghost" onClick={() => { const next = new URLSearchParams(params); next.set('page', String(page - 1)); setParams(next); }}>이전</button>}
            {page + 1 < list.data.totalPages && <button className="kh-button kh-button-ghost" onClick={() => { const next = new URLSearchParams(params); next.set('page', String(page + 1)); setParams(next); }}>다음</button>}
          </nav>
        </>}
      </section>
      <p className="today-events-note">출처: 한국관광공사 TourAPI. 일정은 변경될 수 있습니다. 행사 상세의 공식 안내를 확인해 주세요.</p>
    </main>
    <Footer lang="ko" />
  </div></>;
}
