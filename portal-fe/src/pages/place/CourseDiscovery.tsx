import { lazy, Suspense, useEffect, useState } from 'react';
import { attractionPath } from '../../seo/copy.mjs';
import { COURSE_REGIONS, loadCourseDiscovery, nearbyCourses, regionalCourses, restoreCourseState, rememberCourseState, type DiscoveryCourse } from './courseDiscoveryData';
import './ContainingCourses.css';
const CuratedCourses = lazy(() => import('./CuratedCourses'));

export default function CourseDiscovery({ center, placeId, suggested = false, initialRegion = '', stateScope }: {
  center?: { latitude: number; longitude: number }; placeId?: string; suggested?: boolean; initialRegion?: string; stateScope?: 'hub';
}) {
  const [courses, setCourses] = useState<DiscoveryCourse[] | null>(null);
  const [failed, setFailed] = useState(false);
  const storageKey = stateScope ? `place.courseDiscovery.v1:${stateScope}:${initialRegion || 'all'}` : undefined;
  const [selection, setSelection] = useState(() => restoreCourseState(storageKey, initialRegion));
  const { region, title, narratedOnly, halfDayOnly, shown } = selection;
  const [attempt, setAttempt] = useState(0);
  useEffect(() => { rememberCourseState(storageKey, selection); }, [storageKey, selection]);
  useEffect(() => {
    let active = true;
    loadCourseDiscovery().then(rows => { if (active) setCourses(rows); }).catch(() => { if (active) setFailed(true); });
    return () => { active = false; };
  }, [attempt]);
  if (failed) return <div><p role="status">여행 코스를 불러오지 못했습니다.</p><button type="button" className="place-tab" onClick={() => { setFailed(false); setAttempt(value => value + 1); }}>다시 불러오기</button></div>;
  if (!courses) return <p role="status">여행 코스를 불러오는 중입니다.</p>;
  const nearby = center && placeId ? nearbyCourses(courses, center, placeId) : null;
  const filtered = regionalCourses(courses, region, title, narratedOnly, halfDayOnly);
  return <div className="place-containing-courses place-course-discovery">
    {nearby ? <>
      <p className="place-course-context">이 장소에서 코스 대표 위치까지 직선거리 5km 이내입니다. 첫 방문지까지의 거리와는 다를 수 있습니다.</p>
      {nearby.length ? <ul className="place-near-list">{nearby.map(({ course, distance }) => <li key={course.id}>
        <a className="place-near-link" href={attractionPath('ko', course.id)}>{course.title}</a>
        <p className="place-course-context">{course.stopCount == null ? '방문지 정보 확인 필요' : `방문지 ${course.stopCount}곳`} · 대표 위치까지 직선 {distance.toFixed(1)}km</p>
        <CourseExtras course={course} />
      </li>)}</ul> : <p>5km 안에 소개된 주변 코스가 없습니다.</p>}
    </> : <>
      <p className="place-course-context">대표 위치나 방문지를 기준으로 지역을 나눴습니다.</p>
      <div className="place-course-filters">
        <label>코스 지역<select value={region} onChange={e => { setSelection(previous => ({ ...previous, region: e.target.value, shown: 6 })); }}><option value="">전국</option>{Object.entries(COURSE_REGIONS).map(([code, name]) => <option key={code} value={code}>{name}</option>)}</select></label>
        <label>코스 이름<input type="search" value={title} placeholder="코스 제목으로 검색" onChange={e => { setSelection(previous => ({ ...previous, title: e.target.value.slice(0, 300), shown: 6 })); }} /></label>
      </div>
      <div className="place-course-duration-filter">
        <button type="button" aria-pressed={halfDayOnly} onClick={() => { setSelection(previous => ({ ...previous, halfDayOnly: !previous.halfDayOnly, shown: 6 })); }}>반나절</button>
        <span>안내 시간 4시간 이내 · 거리 5km 이내</span>
      </div>
      {halfDayOnly && <p className="place-course-context">공개된 원래 코스의 시간과 거리입니다. 도보 소요시간이나 현재 입장 가능 여부를 뜻하지 않습니다. 식사 장소는 원문에 포함된 방문지입니다.</p>}
      <label className="place-course-3d-filter"><input type="checkbox" checked={narratedOnly} onChange={e => { setSelection(previous => ({ ...previous, narratedOnly: e.target.checked, shown: 6 })); }} />3D 해설이 있는 코스</label>
      <p className="place-course-context" role="status">여행 코스 {filtered.length.toLocaleString('ko-KR')}개</p>
      <ul className="place-near-list">{filtered.slice(0, shown).map(course => <li key={course.id}>
        <a className="place-near-link" href={attractionPath('ko', course.id)}>{course.title}</a>
        <p className="place-course-context">{COURSE_REGIONS[course.region] ?? '지역 미확인'} · {course.stopCount == null ? '방문지 정보 확인 필요' : `방문지 ${course.stopCount}곳`}</p>
        <CourseExtras course={course} />
      </li>)}</ul>
      {!filtered.length && <p>조건에 맞는 코스가 없습니다. 지역, 코스 이름, 반나절 또는 3D 해설 조건을 바꿔 보세요.</p>}
      {filtered.length > shown && <button type="button" className="place-tab" onClick={() => setSelection(previous => ({ ...previous, shown: Math.min(1200, previous.shown + 6) }))}>여행 코스 {Math.min(6, filtered.length - shown)}개 더 보기</button>}
      {suggested && <details><summary>추천 여행 코스 보기</summary><Suspense fallback={null}><CuratedCourses lang="ko" /></Suspense></details>}
    </>}
    <p className="place-source">출처: <a href="https://www.data.go.kr/data/15101578/openapi.do">한국관광공사 국문 관광정보 서비스</a> · 2026-12-29 기준</p>
  </div>;
}

function CourseExtras({ course }: { course: DiscoveryCourse }) {
  return <>
    {course.halfDay && <div className="place-course-half-day">
      <p className="place-course-half-day-facts">안내 시간 {course.halfDay.duration} · 안내 거리 {course.halfDay.distance}</p>
      <p className="place-course-context">출발 {course.halfDay.firstStop} → 도착 {course.halfDay.lastStop}</p>
      <p className="place-course-context">방문 전 확인: {course.halfDay.caveat}</p>
    </div>}
    {!course.halfDay && course.schedule && <p className="place-course-context">안내 일정: {course.schedule}</p>}
    {course.tours && <ul className="place-course-3d-links">{course.tours.map(tour => <li key={tour.siteId}>
      <a href={`${attractionPath('ko', tour.stopId)}?tour3d=${encodeURIComponent(tour.siteId)}`}>
        {tour.name} · {tour.narrated ? '3D 해설' : '3D 지도'}
      </a>
    </li>)}</ul>}
  </>;
}
