import { useState } from 'react';
import type { Attraction, PlaceLang, WeatherOutlook } from '../../api/placeApi';
import { attractionPath } from '../../seo/copy.mjs';
import { TripPlanner } from './TripPlanner';
import { loadIndoorCandidates, nearestIndoor, wetPeriods, type IndoorCandidate } from './indoorAlternativeData';
import { issuedAt } from './forecastTime';
import './IndoorAlternatives.css';
export default function IndoorAlternatives({ attraction, weather, lang }: { attraction: Attraction; weather?: WeatherOutlook; lang: PlaceLang }) {
  const en = lang === 'en';
  const [rows, setRows] = useState<IndoorCandidate[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [failed, setFailed] = useState(false);
  const [opened, setOpened] = useState<boolean | null>(null);
  const [date, setDate] = useState<string | null>(null);
  const periods = wetPeriods(weather);
  const now = Date.now();
  const today = new Date(now + 9 * 3600000).toISOString().slice(0, 10);
  const tomorrow = new Date(now + 33 * 3600000).toISOString().slice(0, 10);
  const chosen = date ?? periods[0]?.date ?? today;
  const period = periods.find(p => p.date === chosen);
  const matches = rows ? nearestIndoor(rows, { ...attraction, id: String(attraction.id) }, chosen) : [];
  async function open() { setLoading(true); setFailed(false); try { setRows(await loadIndoorCandidates()); } catch { setFailed(true); } finally { setLoading(false); } }
  return <section className="place-indoor-alternatives" aria-label={en ? 'Nearby indoor alternatives' : '가까운 실내 여행지'}>
    <details open={opened ?? !!period} onToggle={event => setOpened(event.currentTarget.open)}><summary>{en ? 'An indoor alternative nearby' : (period ? '비 오는 날, 가까운 실내 여행지' : '주변 실내 여행지 보기')}</summary>
    {period ? <p>{period.date} {en ? ({ am: 'AM', pm: 'PM', allDay: 'all day' }[period.period]) : ({ am: '오전', pm: '오후', allDay: '종일' }[period.period])} · {period.pop !== null ? `${en ? 'Chance of precipitation' : '강수확률'} ${period.pop}%` : en ? 'Precipitation forecast' : '비·눈 예보'}<br />{en ? 'KMA district forecast' : '기상청 시군구 예보'} · {issuedAt(period.issuedAt, lang)} {en ? 'issued (KST)' : '발표 (한국 시간)'}</p> : <p>{en ? 'No usable rain or snow forecast for this date. You can still browse indoor candidates.' : '이 날짜에 안내할 비·눈 예보가 없습니다. 실내 여행지를 직접 찾아볼 수 있습니다.'}</p>}
    <div className="place-indoor-actions">{[today, tomorrow].map(day => <button type="button" key={day} aria-pressed={chosen === day} onClick={() => { setOpened(true); setDate(day); }}>{day === today ? en ? 'Today' : '오늘' : en ? 'Tomorrow' : '내일'}</button>)}<button type="button" disabled={loading} onClick={() => void open()}>{loading ? en ? 'Loading…' : '찾는 중…' : en ? 'Find indoor alternatives' : '실내 여행지 찾기'}</button></div>
    {failed && <p role="status">{en ? 'Could not load alternatives. Please try again.' : '실내 여행지를 불러오지 못했습니다. 다시 시도해 주세요.'}</p>}
    {rows && <><p>{en ? 'Within 5 km in a straight line. Published weekly closing days are excluded; check actual opening, reservations and holiday closures before visiting. These are indoor exhibition candidates, not verified weatherproof routes.' : '직선거리 5km 이내에서 찾습니다. 안내된 정기휴무일은 제외하지만, 실제 운영·예약·공휴일 휴관은 방문 전에 확인해 주세요. 실내 전시 시설이며 비를 피하는 이동 경로는 확인하지 않았습니다.'}</p>
      {!matches.length && <p role="status">{en ? 'No nearby indoor candidates for this date.' : '이 날짜에 안내할 가까운 실내 여행지가 없습니다.'}</p>}
      {!!matches.length && <p>{en ? 'If this place is in your trip, only its first visit will be replaced. Otherwise, the alternative will be added.' : '일정에서 이 장소를 처음 들르는 순서에 넣습니다. 이 장소가 없으면 마지막에 추가합니다.'}</p>}
      <ul>{matches.map(({ place, distance }) => <li key={place.id}><a href={attractionPath('ko', place.id)} lang="ko">{place.title}</a><span>{en ? 'Korean detail · straight line' : '직선거리'} {distance.toFixed(1)}km</span><TripPlanner lang={lang} replaceAttraction={attraction} itinerary={[{ id: place.id, name: place.title, lang: 'ko', latitude: place.latitude, longitude: place.longitude }]} /></li>)}</ul>
      {!!matches.length && <p>{en ? 'If the current place is in your trip, replace its first occurrence; otherwise add the alternative. Undo is available in your trip.' : '현재 장소가 일정에 있으면 첫 방문 순서에 교체하고, 없으면 추가합니다. 일정에서 되돌릴 수 있습니다.'}</p>}
      <p className="place-source">{en ? 'Source: Korea Tourism Organization, Korean tourism information · 2026-12-29' : '출처: 한국관광공사 국문 관광정보 서비스 · 2026-12-29'} · <a href="https://www.data.go.kr/data/15101578/openapi.do">TourAPI</a></p></>}
  </details></section>;
}
