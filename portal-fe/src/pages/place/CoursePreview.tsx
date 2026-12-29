import type { Attraction, PlaceLang } from '../../api/placeApi';
import { courseSchedule } from './coursePreviewData';
export default function CoursePreview({ attraction, lang }: { attraction: Attraction; lang: PlaceLang }) {
  if (attraction.category !== 'course') return null;
  const schedule = courseSchedule(attraction.introRaw);
  const stops = attraction.courseStops?.slice().sort((a, b) => a.order - b.order) ?? [];
  return <div className="place-course-preview">
    {schedule && <p>{lang === 'en' ? 'Published schedule: ' : '안내 일정: '}{schedule}</p>}
    {stops.length > 0 && <p>{lang === 'en' ? 'Stops: ' : '경유지: '}{stops.slice(0, 3).map(s => s.name).join(' → ')}{stops.length > 3 ? ` · +${stops.length - 3}` : ''}</p>}
    {!schedule && <p>{lang === 'en' ? 'Duration not provided' : '일정 정보 없음'}</p>}
  </div>;
}
