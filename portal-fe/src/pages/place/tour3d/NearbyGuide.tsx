import { useEffect, useState } from 'react';
import { nearbyCandidates, pointTitle, useHeading } from './heading';
import type { LocationFix } from './location';
import { distanceBearing } from './location';
import { localizedPointTitle } from './guide-locales';
import { fieldGuideText } from './fieldGuideCopy';
import type { GuideLang } from './regionLabel';
import type { Site } from './types';
export default function NearbyGuide({
  site,
  fix,
  locationActive,
  en,
  lang = en ? 'en' : 'ko',
  selected,
  onSelect,
  onRecommend,
}: {
  site: Site;
  fix: LocationFix | null;
  locationActive: boolean;
  en: boolean;
  lang?: GuideLang;
  selected?: string;
  onSelect: (id: string) => void;
  onRecommend?: (id: string) => void;
}) {
  const tr = (ko: string, english: string) => fieldGuideText(lang, ko, english);
  const title = (point: Site['points'][number]) => localizedPointTitle(point.id, lang) ?? pointTitle(point, lang === 'en');
  const progressKey = `tour-guide-visited:${site.id}`;
  const [progress, setProgress] = useState<{key: string; ids: string[]}>(() => {
    try { const ids: unknown = JSON.parse(localStorage.getItem(progressKey) ?? '[]'); return {key: progressKey, ids: Array.isArray(ids) ? ids.filter((id): id is string => typeof id === 'string' && site.points.some(p => p.id === id)) : []}; } catch { return {key: progressKey, ids: []}; }
  });
  useEffect(() => {
    try { const ids: unknown = JSON.parse(localStorage.getItem(progressKey) ?? '[]'); setProgress({key: progressKey, ids: Array.isArray(ids) ? ids.filter((id): id is string => typeof id === 'string' && site.points.some(p => p.id === id)) : []}); } catch { setProgress({key: progressKey, ids: []}); }
  }, [progressKey, site.points]);
  const visited = progress.key === progressKey ? progress.ids : [];
  const toggleVisited = (id: string) => {
    const ids = visited.includes(id) ? visited.filter(p => p !== id) : [...visited, id];
    setProgress({key: progressKey, ids});
    try { localStorage.setItem(progressKey, JSON.stringify(ids)); } catch { /* Session progress still works when storage is blocked. */ }
  };
  const direction = useHeading();
  const stopDirection = direction.stop;
  useEffect(() => {
    if (!locationActive) stopDirection();
  }, [locationActive, stopDirection]);
  const [, tick] = useState(0);
  useEffect(() => {
    if (!fix || !locationActive) return;
    const timer = window.setTimeout(
      () => tick((value) => value + 1),
      Math.max(0, fix.timestamp + 30000 - Date.now()) + 1,
    );
    return () => window.clearTimeout(timer);
  }, [fix, locationActive]);
  const result = fix ? nearbyCandidates(site, fix, direction.heading) : null;
  const recommended = locationActive ? result?.recommended ?? '' : '';
  useEffect(() => { onRecommend?.(recommended); }, [recommended, onRecommend]);
  const reliable = locationActive && result?.reliable;
  const nearest = reliable ? result?.candidates[0] : undefined;
  const next = reliable && fix ? site.points.map(point => ({point, ...distanceBearing(fix, point)})).filter(item => item.distance <= 200 && item.point.id !== nearest?.point.id && !visited.includes(item.point.id)).sort((a,b) => a.distance-b.distance)[0] : undefined;
  const chosen = site.points.find(point => point.id === selected);

  return (
    <section className="tour3d-nearby">
      <p className="tour3d-progress">{tr('직접 방문 표시', 'Manually marked visits')}: {visited.length} / {site.points.length}</p>
      <p className="tour3d-progress-note">{tr('방문 표시는 이 기기에만 저장됩니다. 위치로 자동 표시하지 않습니다.', 'Visits stay on this device and are never marked automatically by location.')}</p>
      {chosen && <button className="tour3d-visit-toggle" type="button" aria-pressed={visited.includes(chosen.id)} onClick={() => toggleVisited(chosen.id)}>{title(chosen)} · {visited.includes(chosen.id) ? tr('방문 표시 취소', 'Undo visit') : tr('방문 표시', 'Mark visited')}</button>}
      {nearest && nearest.distance <= 200 && <p className="tour3d-nearby-card">{tr('가장 가까운 장소', 'Nearest place')}: {title(nearest.point)} · {Math.round(nearest.distance)} m <button type="button" onClick={() => onSelect(nearest.point.id)}>{tr('가까운 장소 해설 보기', 'Open nearest guide')}</button></p>}
      {next && <p className="tour3d-nearby-card">{tr('아직 방문 표시하지 않은 가까운 장소', 'Nearby place not marked visited')}: {title(next.point)} <button type="button" onClick={() => onSelect(next.point.id)}>{tr('다음 장소 해설 보기', 'Open next guide')}</button></p>}
      {locationActive && <><h3>{en ? tr('', 'Nearby places') : '가까운 장소'}</h3>
      <p>
        {en
          ? tr('', 'Indoor reception and compass interference can affect results. These are candidates, not an identification of the place you see.')
          : '실내에서는 위치가 부정확하고 주변 금속에 따라 방향이 달라질 수 있습니다. 위치와 방향을 바탕으로 눈앞에 있을 만한 장소를 추천합니다.'}
      </p>
      <details>
        <summary>{en ? tr('', 'Use a viewing direction') : '바라보는 방향 사용'}</summary>
        <button type="button" onClick={() => void direction.start()}>
          {en ? tr('', 'Allow device compass') : '기기 방향 사용 허용'}
        </button>
        <label>
          {en ? tr('', 'Or choose direction') : '또는 직접 방향 선택'}{' '}
          <select
            aria-label={en ? tr('', 'Viewing direction') : '바라보는 방향'}
            value={direction.active ? '' : (direction.heading ?? '')}
            onChange={(event) =>
              direction.manual(event.target.value === '' ? null : Number(event.target.value))
            }
          >
            <option value="">{en ? tr('', 'No manual direction') : '직접 선택 안 함'}</option>
            {(lang === 'ja' ? ['北','北東','東','南東','南','南西','西','北西'] : lang === 'zh-CN' ? ['北','东北','东','东南','南','西南','西','西北'] : en
              ? ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']
              : ['북', '북동', '동', '남동', '남', '남서', '서', '북서']
            ).map((name, i) => (
              <option key={name} value={i * 45}>
                {name}
              </option>
            ))}
          </select>
        </label>
        <button type="button" onClick={direction.stop}>
          {en ? tr('', 'Clear direction') : '방향 사용 해제'}
        </button>
        {direction.active && (
          <p role="status">
            {direction.heading === null
              ? en
                ? tr('', 'Waiting for compass…')
                : '기기 방향을 확인하는 중…'
              : `${Math.round(direction.heading)}°`}
          </p>
        )}
        {direction.error && (
          <p role="status">
            {en
              ? tr('', 'Device direction is unavailable. Choose a direction manually.')
              : '기기 방향을 확인할 수 없습니다. 직접 방향을 선택해 주세요.'}
          </p>
        )}
      </details>
      {result && (
        <>
          {!result.reliable && (
            <p>
              {en
                ? tr('', 'Location is outside the map, stale or too imprecise to recommend a place.')
                : '지도 범위 밖이거나 위치가 오래되었거나 오차가 커서 장소를 추천할 수 없습니다.'}
            </p>
          )}
          {result.reliable && <ol>
            {result.candidates.map((item) => (
              <li key={item.point.id}>
                <button type="button" onClick={() => onSelect(item.point.id)}>
                  {title(item.point)}
                  {result.recommended === item.point.id
                    ? en
                      ? tr('', ' · In your direction')
                      : ' · 바라보는 방향의 후보'
                    : ''}
                </button>{' '}
                {Math.round(item.distance)} m · {Math.round(item.bearing)}°
              </li>
            ))}
          </ol>}
          <p>
            {en
              ? tr('', 'Select a place to read its guide. Your selection stays as you move.')
              : '장소를 누르면 설명이 열립니다. 이동해도 선택한 해설은 유지됩니다.'}
          </p>
        </>
      )}</>}
    </section>
  );
}
