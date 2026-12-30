import { useCallback, useEffect, useRef, useState } from 'react';
import { insideMap, distanceBearing, type LocationFix } from './location';
import type { Site, TourPoint } from './types';
export function headingDegrees(event: DeviceOrientationEvent): number | null {
  const ios = event as DeviceOrientationEvent & {
    webkitCompassHeading?: number;
    webkitCompassAccuracy?: number;
  };
  if (
    Number.isFinite(ios.webkitCompassHeading) &&
    (ios.webkitCompassAccuracy == null ||
      (ios.webkitCompassAccuracy >= 0 && ios.webkitCompassAccuracy <= 35))
  )
    return ((ios.webkitCompassHeading! % 360) + 360) % 360;
  return event.absolute && event.alpha != null && Number.isFinite(event.alpha)
    ? (360 - event.alpha) % 360
    : null;
}
export function nearbyCandidates(site: Site, fix: LocationFix, heading: number | null) {
  const age = Date.now() - fix.timestamp;
  const reliable = Number.isFinite(fix.accuracy) && fix.accuracy >= 0 && fix.accuracy <= 35 && Number.isFinite(age) && age >= 0 && age < 30000 && insideMap(fix, site);
  const nearby = site.points
    .map((point) => ({ point, ...distanceBearing(fix, point) }))
    .sort((a, b) => a.distance - b.distance);
  const recommended =
    reliable && heading !== null
      ? nearby
          .filter(
            (item) =>
              item.distance > fix.accuracy * 1.5 &&
              item.distance <= 200 &&
              Math.abs(((item.bearing - heading + 540) % 360) - 180) <= 35,
          )
          .sort(
            (a, b) =>
              Number(a.point.kind === 'feature') - Number(b.point.kind === 'feature') ||
              a.distance - b.distance,
          )[0]?.point.id
      : undefined;
  const candidates = nearby.slice(0, 3);
  if (recommended && !candidates.some((item) => item.point.id === recommended)) {
    const item = nearby.find((item) => item.point.id === recommended)!;
    candidates[2] = item;
  }
  return { reliable, candidates, recommended };
}
export function pointTitle(point: TourPoint, en: boolean) {
  return en ? point.titleEn || point.title : point.title;
}
export function useHeading() {
  const [heading, setHeading] = useState<number | null>(null);
  const [active, setActive] = useState(false);
  const [error, setError] = useState(false);
  const cleanup = useRef<() => void>(() => {});
  const generation = useRef(0);
  const stop = useCallback(() => {
    generation.current++;
    cleanup.current();
    cleanup.current = () => {};
    setHeading(null);
    setActive(false);
    setError(false);
  }, []);
  const manual = useCallback(
    (value: number | null) => {
      stop();
      setHeading(value);
    },
    [stop],
  );
  const start = useCallback(async () => {
    stop();
    const token = generation.current;
    try {
      const orientation = window.DeviceOrientationEvent as typeof DeviceOrientationEvent & {
        requestPermission?: () => Promise<string>;
      };
      if (!orientation) throw new Error('Unavailable');
      if (orientation.requestPermission && (await orientation.requestPermission()) !== 'granted')
        throw new Error('Denied');
      if (token !== generation.current) return;
      let expiry: number | undefined;
      const listener = (event: DeviceOrientationEvent) => {
        if (token !== generation.current) return;
        const next = headingDegrees(event);
        if (next !== null) {
          window.clearTimeout(timeout);
          window.clearTimeout(expiry);
          expiry = window.setTimeout(() => {
            if (token === generation.current) {
              setHeading(null);
              setError(true);
            }
          }, 30000);
          setHeading(next);
          setError(false);
        }
      };
      window.addEventListener('deviceorientationabsolute', listener);
      window.addEventListener('deviceorientation', listener);
      const timeout = window.setTimeout(() => {
        if (token === generation.current) setError(true);
      }, 10000);
      cleanup.current = () => {
        window.clearTimeout(expiry);
        window.clearTimeout(timeout);
        window.removeEventListener('deviceorientationabsolute', listener);
        window.removeEventListener('deviceorientation', listener);
      };
      setActive(true);
    } catch {
      if (token === generation.current) {
        setError(true);
        setActive(false);
      }
    }
  }, [stop]);
  useEffect(
    () => () => {
      generation.current++;
      cleanup.current();
    },
    [],
  );
  return { heading, active, error, start, stop, manual };
}
