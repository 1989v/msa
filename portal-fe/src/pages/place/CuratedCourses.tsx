import { useState } from 'react';
import courses from './curatedCourses.json';
import { TripPlanner } from './TripPlanner';
import type { TripStop } from './tripPlan';

/** English editorial itineraries use the published Korean course order, without runtime course API calls. */
export default function CuratedCourses({ keyword = '', placeId, lang = 'en' }: { keyword?: string; placeId?: string; lang?: 'ko' | 'en' }) {
  const en = lang === 'en';
  const [selected, setSelected] = useState<{ course: typeof courses[number]; attempt: number } | null>(null);
  const words = keyword.toLowerCase().replace(/[^a-z ]/g, '').split(/\s+/).filter(word => word && !['trip', 'course', 'itinerary', 'korea'].includes(word));
  const matching = courses.filter(course => placeId ? course.stops.some(stop => stop.id === placeId) : !words.length || words.some(word => course.title.toLowerCase().includes(word)));
  const shown = !placeId && !matching.length ? courses : matching;
  if (!shown.length) return null;
  return <section className="place-detail-info place-containing-courses" aria-label={en ? 'Trip ideas' : '추천 여행 코스'}>
    <h2>{en ? 'Trip ideas' : '추천 여행 코스'}</h2>
    <p>{en ? 'Suggested visit order from published Korea Tourism Organization courses. Check opening hours, reservations and transport before travelling. Some detail links are in Korean.' : '한국관광공사에 소개된 방문 순서입니다. 운영시간, 예약과 교통편은 방문 전에 확인해 주세요.'}</p>
    <ul className="place-near-list">{shown.map(course => <li key={course.id}>
      <h3>{en ? course.title : course.koTitle}</h3>
      <details><summary>{en ? 'View stops' : '방문지 보기'}</summary><ol>{course.stops.map(stop => <li key={stop.id}><a href={`${en && stop.lang === 'en' ? '/en' : ''}/attractions/${en ? stop.id : stop.koId}`}>{en ? stop.name : stop.koName}</a></li>)}</ol></details>
      <button type="button" className="place-btn" onClick={() => setSelected(previous => ({ course, attempt: (previous?.attempt ?? 0) + 1 }))}>{en ? 'Add course stops to my trip' : '코스 방문지를 내 일정에 추가'}</button>
      <a href={`/attractions/${course.id}`}>{en ? 'Original course (Korean)' : '원문 여행 코스 보기'}</a>
    </li>)}</ul>
    {selected && <TripPlanner key={selected.attempt} autoOpen lang={lang} itinerary={selected.course.stops.map(stop => ({ ...stop, id: stop.koId, name: stop.koName, lang: 'ko' })) as TripStop[]} />}
    <p className="place-source">{en ? 'Source: ' : '출처: '}<a href="https://www.data.go.kr/data/15101578/openapi.do">{en ? 'Korea Tourism Organization' : '한국관광공사'}</a>{en ? '. Place links checked 29 December 2026. Editorial English names; no walking-time or accessibility guarantee.' : ' · 장소 링크 확인: 2026년 12월 29일. 도보 소요시간과 전 구간 접근성을 확인한 코스는 아닙니다.'}</p>
  </section>;
}
