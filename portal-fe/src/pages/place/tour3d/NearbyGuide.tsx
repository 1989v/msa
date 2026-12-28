import { useEffect, useState } from 'react';
import { nearbyCandidates, pointTitle, useHeading } from './heading';
import type { LocationFix } from './location';
import type { Site } from './types';
export default function NearbyGuide({
  site,
  fix,
  locationActive,
  en,
  onSelect,
  onRecommend,
}: {
  site: Site;
  fix: LocationFix | null;
  locationActive: boolean;
  en: boolean;
  onSelect: (id: string) => void;
  onRecommend?: (id: string) => void;
}) {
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
  if (!locationActive) return null;
  return (
    <section className="tour3d-nearby">
      <h3>{en ? 'Nearby buildings' : '가까운 건물'}</h3>
      <p>
        {en
          ? 'Indoor reception and compass interference can affect results. These are candidates, not an identification of the building you see.'
          : '실내에서는 위치가 부정확하고 주변 금속에 따라 방향이 달라질 수 있습니다. 바라보는 건물을 확정하는 기능이 아닌 후보 안내입니다.'}
      </p>
      <details>
        <summary>{en ? 'Use a viewing direction' : '바라보는 방향 사용'}</summary>
        <button type="button" onClick={() => void direction.start()}>
          {en ? 'Allow device compass' : '기기 방향 사용 허용'}
        </button>
        <label>
          {en ? 'Or choose direction' : '또는 직접 방향 선택'}{' '}
          <select
            aria-label={en ? 'Viewing direction' : '바라보는 방향'}
            value={direction.active ? '' : (direction.heading ?? '')}
            onChange={(event) =>
              direction.manual(event.target.value === '' ? null : Number(event.target.value))
            }
          >
            <option value="">{en ? 'No manual direction' : '직접 선택 안 함'}</option>
            {(en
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
          {en ? 'Clear direction' : '방향 사용 해제'}
        </button>
        {direction.active && (
          <p role="status">
            {direction.heading === null
              ? en
                ? 'Waiting for compass…'
                : '기기 방향을 확인하는 중…'
              : `${Math.round(direction.heading)}°`}
          </p>
        )}
        {direction.error && (
          <p role="status">
            {en
              ? 'Device direction is unavailable. Choose a direction manually.'
              : '기기 방향을 확인할 수 없습니다. 직접 방향을 선택해 주세요.'}
          </p>
        )}
      </details>
      {result && (
        <>
          {!result.reliable && (
            <p>
              {en
                ? 'Location is outside the map, stale or too imprecise to recommend a building.'
                : '지도 범위 밖이거나 위치가 오래되었거나 오차가 커서 건물을 추천할 수 없습니다.'}
            </p>
          )}
          <ol>
            {result.candidates.map((item) => (
              <li key={item.point.id}>
                <button type="button" onClick={() => onSelect(item.point.id)}>
                  {pointTitle(item.point, en)}
                  {result.recommended === item.point.id
                    ? en
                      ? ' · In your direction'
                      : ' · 바라보는 방향의 후보'
                    : ''}
                </button>{' '}
                {Math.round(item.distance)} m · {Math.round(item.bearing)}°
              </li>
            ))}
          </ol>
          <p>
            {en
              ? 'Select a building to read its guide. Your selection stays as you move.'
              : '건물을 누르면 해설이 열립니다. 이동해도 선택한 해설은 유지됩니다.'}
          </p>
        </>
      )}
    </section>
  );
}
