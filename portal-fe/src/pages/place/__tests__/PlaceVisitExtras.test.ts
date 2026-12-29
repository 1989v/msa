import { describe, it, expect } from "vitest";
import { readFileSync } from "node:fs";
import {
  freshSeoulSnapshot,
  nearestParking,
  parkingShardKeys,
  type ParkingRow,
} from "../PlaceVisitExtrasData";
const data = (p: string) =>
  JSON.parse(readFileSync(`public/place-visit/${p}`, "utf8"));
describe("offline visit data", () => {
  it("selects unique nearest records within 1km and rejects invalid coordinates", () => {
    const p: ParkingRow = ["one", 37.5, 127, "Parking"];
    const far: ParkingRow = ["far", 38, 128];
    expect(nearestParking([p, p, far], 37.5, 127)).toEqual([
      { p, distance: 0 },
    ]);
    expect(nearestParking([p], NaN, 127)).toEqual([]);
    expect(parkingShardKeys(37.5, 127)).toContain("374-1269");
    expect(parkingShardKeys(0, 0)).toEqual([]);
  });
  it("hides stale, future, wrong-area and timezone-less Seoul values", () => {
    const now = Date.parse("2026-12-29T12:00:00+09:00");
    const v = {
      areaCode: "POI009",
      level: "보통",
      observedAt: "2026-12-29T11:50:00+09:00",
    };
    expect(freshSeoulSnapshot(v, "POI009", now)).toEqual(v);
    expect(freshSeoulSnapshot(v, "POI008", now)).toBeNull();
    for (const observedAt of [
      "2026-12-29T11:40:00+09:00",
      "2026-12-29T12:01:00+09:00",
      "2026-12-29T11:50:00",
      "invalid",
    ])
      expect(
        freshSeoulSnapshot({ ...v, observedAt }, "POI009", now),
      ).toBeNull();
    expect(data("seoul-snapshots.json")).toEqual([]);
  });
  it("ships complete shards and trusted official trail links", () => {
    const m = data("manifest.json");
    let count = 0;
    for (const key of m.parkingShards) {
      const rows = data(`parking/${key}.json`);
      count += rows.length;
      for (const p of rows) expect(parkingShardKeys(p[1], p[2])).toContain(key);
    }
    expect(count).toBe(m.parkingCount);
    expect(count).toBeGreaterThan(16000);
    const trails = data("trails.json");
    expect(trails).toHaveLength(177);
    for (const t of trails)
      expect(new URL(t.gpx).hostname).toBe("www.durunubi.kr");
    const areas = data("seoul-areas.json");
    expect(Object.keys(areas)).toHaveLength(40);
    expect(areas["덕수궁"].code).toBe("POI009");
    expect(areas["광장시장"].code).toBe("POI060");
  });
});
