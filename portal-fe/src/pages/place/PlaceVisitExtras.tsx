import PlaceAmenities from './PlaceAmenities';
import { useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import type { Attraction, PlaceLang } from "../../api/placeApi";
import { matchingSite } from "./tour3d/catalogue";
import {
  nearestParking,
  projectVisitRoute,
  parkingShardKeys,
  validVisitCoordinate,
  freshSeoulSnapshot,
  type ParkingRow,
} from "./PlaceVisitExtrasData";
import "./PlaceVisitExtras.css";
import snapshots from "./PlaceVisitExtrasSnapshots.json";
type Trail = {
  id: string;
  name: string;
  region: string;
  km: string;
  minutes: string;
  gpx: string;
  updated: string;
};
type Area = { code: string; name: string; candidates: string[] };
async function local<T>(path: string): Promise<T> {
  const r = await fetch(`/place-visit/${path}`);
  if (!r.ok) throw new Error("Local visit data unavailable");
  return r.json();
}
export default function PlaceVisitExtras({
  attraction,
  lang,
}: {
  attraction: Attraction;
  lang: PlaceLang;
}) {
  const en = lang === "en",
    y = attraction.latitude,
    x = attraction.longitude;
  const [parkingOpen, setParkingOpen] = useState(false);
  const parking = useQuery({
    queryKey: ["public-parking", y, x],
    enabled: parkingOpen && validVisitCoordinate(y, x),
    staleTime: Infinity,
    retry: false,
    queryFn: async () => {
      const m = await local<{ parkingShards: string[] }>("manifest.json");
      const keys = parkingShardKeys(y!, x!).filter((k) =>
        m.parkingShards.includes(k),
      );
      return nearestParking(
        (
          await Promise.all(
            keys.map((k) => local<ParkingRow[]>(`parking/${k}.json`)),
          )
        ).flat(),
        y!,
        x!,
      );
    },
  });
  const site = matchingSite(attraction);
  const areas = useQuery({
    queryKey: ["seoul-visit-areas"],
    enabled: !!site && snapshots.length > 0,
    staleTime: Infinity,
    retry: false,
    queryFn: () => local<Record<string, Area>>("seoul-areas.json"),
  });
  const area = site && areas.data?.[site.title];
  const [now, setNow] = useState(Date.now);
  useEffect(() => {
    if (snapshots.length === 0) return;
    const timer = window.setInterval(() => setNow(Date.now()), 30_000);
    return () => window.clearInterval(timer);
  }, []);
  const observation =
    area &&
    snapshots.map((v) => freshSeoulSnapshot(v, area.code, now)).find(Boolean);
  const [open, setOpen] = useState(false),
    [query, setQuery] = useState("");
  const trails = useQuery({
    queryKey: ["duru-local-trails"],
    enabled: open,
    staleTime: Infinity,
    retry: false,
    queryFn: () => local<Trail[]>("trails.json"),
  });
  const [shown, setShown] = useState(12);
  const [activeRoute, setActiveRoute] = useState<string | null>(null);
  const found = trails.data?.filter((t) =>
    `${t.region} ${t.name}`.includes(query.trim()),
  );
  return (
    <section
      className="place-visit-extras"
      aria-label={en ? "Plan your visit" : "방문 전 확인"}
    >
      <PlaceAmenities lang={lang} lat={y} lon={x} />
      <details>
        <summary className="place-visit-extras-title">
          {en ? "Plan your visit" : "방문 전 확인"}
        </summary>
        {validVisitCoordinate(y, x) && (
          <div>
            <h3>{en ? "Nearby public parking" : "주변 공영주차장"}</h3>
            {parkingOpen && (
              <p>
                {en
                  ? "Within 1 km in a straight line. Entrances, vehicle access and available spaces are unverified. Source text is in Korean."
                  : "직선거리 1km 이내입니다. 출입구와 진입 경로, 빈자리는 확인되지 않았습니다."}
              </p>
            )}
            {!parkingOpen && (
              <button
                type="button"
                className="place-btn"
                onClick={() => setParkingOpen(true)}
              >
                {en ? "Find nearby parking" : "주변 주차장 찾기"}
              </button>
            )}
            {parkingOpen && parking.isPending && (
              <p role="status">
                {en ? "Loading parking…" : "주차장을 불러오는 중…"}
              </p>
            )}
            {parking.isError && (
              <p>
                {en
                  ? "Parking information is unavailable."
                  : "주차장 정보를 불러오지 못했습니다."}
              </p>
            )}
            {parking.data?.length === 0 && (
              <p>
                {en
                  ? "No public parking records within 1 km."
                  : "직선거리 1km 안에 공영주차장 자료가 없습니다."}
              </p>
            )}
            <ul>
              {parking.data?.map(({ p, distance }) => (
                <li key={p[0]}>
                  <strong>{p[3]}</strong> · {Math.round(distance)}m{" "}
                  {en ? "straight line" : "직선거리"}
                  <br />
                  {p[4] || p[5]}
                  <br />
                  {en ? "Fee" : "요금"}:{" "}
                  {p[6] || (en ? "Unconfirmed" : "미확인")}
                  {p[7] && p[8] && ` · ${p[7]}${en ? " min" : "분"} / ₩${p[8]}`}
                  {p[9] &&
                    p[10] &&
                    ` · +${p[9]}${en ? " min" : "분"} / ₩${p[10]}`}
                  <br />
                  {en ? "Operating days (source)" : "운영일(원문)"}:{" "}
                  {p[11] || "—"} · {en ? "Weekdays" : "평일"} {p[12] || "—"}–
                  {p[13] || "—"} · {en ? "Sat" : "토"} {p[14] || "—"}–
                  {p[15] || "—"} · {en ? "Holidays" : "공휴일"} {p[16] || "—"}–
                  {p[17] || "—"}
                  <br />
                  <small>
                    {en ? "Data as of" : "자료 기준일"} {p[18] || "—"} · {p[19]}
                  </small>
                </li>
              ))}
            </ul>
            <a
              href="https://www.data.go.kr/data/15012896/standard.do"
              target="_blank"
              rel="noreferrer"
            >
              {en ? "National public parking data" : "전국주차장정보표준데이터"}
            </a>
          </div>
        )}
        {area && observation && (
          <div>
            <h3>{en ? "Seoul area conditions" : "서울 방문 구역"}</h3>
            <p>{area.name}</p>
            <p>
              {observation
                ? `${en ? ({ 여유: "Quiet", 보통: "Moderate", "약간 붐빔": "Somewhat crowded", 붐빔: "Crowded" }[observation.level] ?? observation.level) : observation.level} · ${observation.observedAt}`
                : en
                  ? "No recent observation is available. See the congestion forecast below."
                  : "최근 관측 자료가 없습니다. 아래 혼잡도 예측을 참고하세요."}
            </p>
            <p>
              {en
                ? "This is a containing area, not occupancy at the attraction."
                : "명소 대표 위치가 포함된 구역입니다. 명소 안의 혼잡도와 다를 수 있습니다."}
            </p>
            <a
              href="https://data.seoul.go.kr/dataList/OA-21285/A/1/datasetView.do"
              target="_blank"
              rel="noreferrer"
            >
              {en
                ? "Seoul Open Data (area boundaries)"
                : "서울 열린데이터광장(구역 경계)"}
            </a>
          </div>
        )}
        <details onToggle={(e) => setOpen(e.currentTarget.open)}>
          <summary>
            {en ? "Find a walking trail by region" : "지역별 걷기길 찾기"}
          </summary>
          <p>
            {en
              ? "Durunubi long-distance trails. These are not routes inside the attraction. Names are in Korean."
              : "두루누비의 장거리 걷기길입니다. 이 관광지 안의 이동 경로가 아닙니다."}
          </p>
          <label>
            {en ? "Region or trail name (Korean)" : "지역 또는 걷기길 이름"}
            <input
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                setShown(12);
                setActiveRoute(null);
              }}
              placeholder={en ? "e.g. 부산" : "예: 부산, 해파랑길"}
            />
          </label>
          {trails.isPending && open && (
            <p role="status">
              {en ? "Loading trails…" : "걷기길을 불러오는 중…"}
            </p>
          )}
          {trails.isError && (
            <p>
              {en
                ? "Could not load walking trails."
                : "걷기길을 불러오지 못했습니다."}
            </p>
          )}
          {found?.length === 0 && (
            <p>
              {en
                ? "No matching trails. Try a Korean region name."
                : "일치하는 걷기길이 없습니다. 다른 지역 이름으로 찾아보세요."}
            </p>
          )}
          {found && found.length > 0 && (
            <p>{`${found.length}${en ? " trails" : "개 걷기길"}`}</p>
          )}
          <ul className="place-visit-trails">
            {found?.slice(0, shown).map((t) => (
              <li key={t.id}>
                <strong>{t.name}</strong> · {t.region} · {t.km}km ·{" "}
                {en ? "Source estimate" : "제공 예상 시간"} {t.minutes}
                {en ? " min" : "분"}
                <br />
                <a href={t.gpx} target="_blank" rel="noreferrer">
                  {en ? "Open official GPX" : "공식 GPX 열기"}
                </a>{" "}
                ·{" "}
                <small>
                  {en ? "Updated" : "수정일"} {t.updated.slice(0, 4)}-
                  {t.updated.slice(4, 6)}-{t.updated.slice(6, 8)}
                </small>
                <button
                  type="button"
                  className="place-btn"
                  aria-expanded={activeRoute === t.id}
                  onClick={() =>
                    setActiveRoute(activeRoute === t.id ? null : t.id)
                  }
                >
                  {activeRoute === t.id
                    ? en
                      ? "Close preview"
                      : "경로 닫기"
                    : en
                      ? "Preview route"
                      : "경로 미리 보기"}
                </button>
                {activeRoute === t.id && (
                  <RoutePreview key={t.id} id={t.id} en={en} />
                )}
              </li>
            ))}
          </ul>
          {found && shown < found.length && (
            <button
              type="button"
              className="place-btn"
              onClick={() => setShown(shown + 12)}
            >
              {en ? "Show more trails" : "걷기길 더 보기"}
            </button>
          )}
          <a
            href="https://www.data.go.kr/data/15101974/openapi.do"
            target="_blank"
            rel="noreferrer"
          >
            {en
              ? "Source: Korea Tourism Organization, Durunubi"
              : "출처: 한국관광공사 두루누비"}
          </a>
        </details>
      </details>
    </section>
  );
}

function RoutePreview({ id, en }: { id: string; en: boolean }) {
  const route = useQuery({
    queryKey: ["local-trail-route", id],
    staleTime: Infinity,
    retry: false,
    queryFn: () => local<[number, number][]>(`routes/${id}.json`),
  });
  const pts = route.data ? projectVisitRoute(route.data) : [];
  return (
    <div className="place-route-preview">
      {route.isPending && (
        <p role="status">{en ? "Loading route…" : "경로를 불러오는 중…"}</p>
      )}
      {(route.isError || (route.isSuccess && pts.length < 2)) && (
        <p>
          {en
            ? "No local preview. Open the official GPX above."
            : "경로 미리 보기가 없습니다. 위의 공식 GPX를 확인하세요."}
        </p>
      )}
      {pts.length > 1 && (
        <>
          <svg
            viewBox="0 0 300 160"
            role="img"
            aria-label={
              en ? "Simplified route, north up" : "간략한 경로, 위쪽이 북쪽"
            }
            style={{
              width: "100%",
              maxWidth: 400,
              color: "var(--ko-accent-text)",
            }}
          >
            <polyline
              points={pts.map((p) => p.join(",")).join(" ")}
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
            />
            <circle cx={pts[0][0]} cy={pts[0][1]} r="5" fill="currentColor" />
            <circle
              cx={pts[pts.length - 1][0]}
              cy={pts[pts.length - 1][1]}
              r="7"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
            />
            <text
              x={pts[0][0] + 9}
              y={pts[0][1] - 9}
              fontSize="12"
              fontWeight="700"
              fill="currentColor"
            >
              S
            </text>
            <text
              x={pts[pts.length - 1][0] - 9}
              y={pts[pts.length - 1][1] + 14}
              textAnchor="end"
              fontSize="12"
              fontWeight="700"
              fill="currentColor"
            >
              F
            </text>
            <text x="8" y="14" fontSize="11" fill="currentColor">
              {en ? "N ↑" : "북 ↑"}
            </text>
          </svg>
          <p>
            {en
              ? "S (filled): start; F (hollow): finish. Simplified GPX overview; not for navigation."
              : "S(채운 점)는 출발점, F(빈 점)는 도착점입니다. GPX를 간략히 표시한 참고용 경로입니다."}
          </p>
        </>
      )}
    </div>
  );
}
