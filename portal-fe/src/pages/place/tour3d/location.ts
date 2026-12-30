import { useCallback, useEffect, useRef, useState } from 'react';
export interface Coordinate {
  lat: number;
  lon: number;
}
export interface LocationFix extends Coordinate {
  accuracy: number;
  timestamp: number;
}
/** A map may be centred on the sight itself while the site keeps the address the tourism data gives. */
export type MapOrigin = Coordinate & { center?: Coordinate };
export function localMeters(point: Coordinate, origin: MapOrigin) {
  const { lat, lon } = origin.center ?? origin;
  return {
    x: (point.lon - lon) * Math.cos((lat * Math.PI) / 180) * 111320,
    z: -(point.lat - lat) * 110574,
  };
}
export function distanceBearing(from: Coordinate, to: Coordinate) {
  const rad = Math.PI / 180;
  const p1 = from.lat * rad,
    p2 = to.lat * rad,
    dl = (to.lon - from.lon) * rad;
  const a = Math.sin((p2 - p1) / 2) ** 2 + Math.cos(p1) * Math.cos(p2) * Math.sin(dl / 2) ** 2;
  return {
    distance: 6371000 * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(Math.max(0, 1 - a))),
    bearing:
      (Math.atan2(
        Math.sin(dl) * Math.cos(p2),
        Math.cos(p1) * Math.sin(p2) - Math.sin(p1) * Math.cos(p2) * Math.cos(dl),
      ) /
        rad +
        360) %
      360,
  };
}
export function validFix(position: GeolocationPosition): LocationFix | null {
  const { latitude: lat, longitude: lon, accuracy } = position.coords;
  return Number.isFinite(lat) &&
    Math.abs(lat) <= 90 &&
    Number.isFinite(lon) &&
    Math.abs(lon) <= 180 &&
    Number.isFinite(accuracy) &&
    accuracy >= 0 && Number.isFinite(position.timestamp)
    ? { lat, lon, accuracy, timestamp: position.timestamp }
    : null;
}
export function useLiveLocation() {
  const [fix, setFix] = useState<LocationFix | null>(null);
  const [error, setError] = useState<number | null>(null);
  const [active, setActive] = useState(false);
  const watch = useRef<number | null>(null);
  const generation = useRef(0);
  const stop = useCallback(() => {
    generation.current++;
    if (watch.current !== null) navigator.geolocation?.clearWatch(watch.current);
    watch.current = null;
    setActive(false);
    setFix(null);
    setError(null);
  }, []);
  const start = useCallback(() => {
    stop();
    if (!navigator.geolocation) {
      setError(0);
      return;
    }
    setActive(true);
    const token = generation.current;
    watch.current = navigator.geolocation.watchPosition(
      (position) => {
        if (token !== generation.current) return;
        const next = validFix(position);
        if (next) {
          setFix(next);
          setError(null);
        } else {
          setFix(null);
          setError(2);
        }
      },
      (failure) => {
        if (token !== generation.current) return;
        if (watch.current !== null) navigator.geolocation.clearWatch(watch.current);
        watch.current = null;
        generation.current++;
        setActive(false);
        setFix(null);
        setError(failure.code);
      },
      { enableHighAccuracy: true, maximumAge: 0, timeout: 20000 },
    );
  }, [stop]);
  useEffect(
    () => () => {
      generation.current++;
      if (watch.current !== null) navigator.geolocation?.clearWatch(watch.current);
    },
    [],
  );
  useEffect(() => {
    const hide = () => { if (document.visibilityState === 'hidden') stop(); };
    document.addEventListener('visibilitychange', hide);
    return () => document.removeEventListener('visibilitychange', hide);
  }, [stop]);
  return { fix, error, active, start, stop };
}

/** radius is the half-width of the square data crop, in local metres. */
export function insideMap(point: Coordinate, site: MapOrigin & { radius: number }) {
  const local = localMeters(point, site);
  return Math.abs(local.x) <= site.radius && Math.abs(local.z) <= site.radius;
}
