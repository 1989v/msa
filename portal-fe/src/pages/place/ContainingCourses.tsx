import './ContainingCourses.css';
import { lazy, Suspense, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import type { PlaceLang } from '../../api/placeApi';
import { attractionPath } from '../../seo/copy.mjs';
import { validCourseCenter } from './courseDiscoveryData';
import { coursePositions, loadContainingCourses, type ContainingCourse } from './courseMembership';

const CourseDiscovery = lazy(() => import('./CourseDiscovery'));
const CuratedCourses = lazy(() => import('./CuratedCourses'));
const INITIAL_SHOWN = 3;

export default function ContainingCourses({ id, contentId, lang, center }: { id: string; contentId?: string | null; lang: PlaceLang; center?: { latitude: number; longitude: number } }) {
  const [result, setResult] = useState<{ key: string; courses: ContainingCourse[] } | null>(null);
  const [expandedKey, setExpandedKey] = useState<string | null>(null);
  const [nearbyOpenKey, setNearbyOpenKey] = useState<string | null>(null);
  const key = `${lang}:${id}:${contentId ?? ''}`;
  useEffect(() => {
    if (lang !== 'ko') return;
    let active = true;
    loadContainingCourses(id, contentId).then(courses => {
      if (active) setResult({ key, courses });
    }).catch(() => { /* Optional section: unavailable snapshots stay hidden. */ });
    return () => { active = false; };
  }, [id, contentId, lang, key]);
  const courses = result?.key === key ? result.courses : [];
  if (lang === 'en') return <Suspense fallback={null}><CuratedCourses placeId={id} /></Suspense>;
  const showNearby = validCourseCenter(center);
  if (!courses.length && !showNearby) return null;
  const expanded = expandedKey === key;
  return (
    <>
    {courses.length > 0 && <section className="place-detail-info place-containing-courses" aria-label="이곳이 포함된 여행 코스" data-place-section="containing-courses">
      <h2 className="place-detail-info-title">이곳이 포함된 여행 코스</h2>
      <ul className="place-near-list">
        {courses.slice(0, expanded ? undefined : INITIAL_SHOWN).map(course => (
          <li key={course.id}>
            <Link className="place-near-link" to={attractionPath('ko', course.id)}>{course.title}</Link>
            {course.schedule && <p className="place-course-schedule">안내 일정: {course.schedule}</p>}
            {coursePositions(course, id, contentId).map(position => (
              <p className="place-course-context" key={position}>
                {`${course.stops.length}곳 중 ${position + 1}번째`}
                {position > 0 && ` · 이전: ${course.stops[position - 1].name}`}
                {position < course.stops.length - 1 && ` · 다음: ${course.stops[position + 1].name}`}
              </p>
            ))}
            <details>
              <summary>전체 방문 순서 보기</summary>
              <ol className="place-course-stops">
                {course.stops.map((stop, index) => <li key={index}>{stop.name}</li>)}
              </ol>
            </details>
          </li>
        ))}
      </ul>
      {courses.length > INITIAL_SHOWN && <button type="button" className="place-tab" aria-expanded={expanded} onClick={() => setExpandedKey(expanded ? null : key)}>
        {expanded ? '여행 코스 접기' : `여행 코스 ${courses.length - INITIAL_SHOWN}개 더 보기`}
      </button>}
      <p className="place-source">출처: <a href="https://www.data.go.kr/data/15101578/openapi.do">한국관광공사 국문 관광정보 서비스</a> · 2026-12-29 기준</p>
    </section>}
    {showNearby && <details key={key} className="place-detail-info place-containing-courses" onToggle={event => setNearbyOpenKey(event.currentTarget.open ? key : null)}>
      <summary>주변 여행 코스 보기</summary>
      {nearbyOpenKey === key && <Suspense fallback={null}><CourseDiscovery center={center} placeId={id} /></Suspense>}
    </details>}
    </>
  );
}
