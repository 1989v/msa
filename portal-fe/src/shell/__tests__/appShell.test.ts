import { describe, expect, it } from "vitest";
import { shellTabsFor } from "../appShell";

/**
 * 호스트별 탭 구성 고정 (ADR-0080).
 *
 * place 는 셸이 아예 없어서 **관광지를 찜할 수는 있는데 목록으로 갈 길이 없었다** —
 * 라우트도 화면도 준비돼 있는데 진입점만 빠져 있었고, 화면을 만든 사람과 셸을 만든
 * 사람이 달라 아무도 눈치채지 못했다. 그 조합을 여기서 못 박는다.
 */
describe("shellTabsFor — 호스트별 탭", () => {
  const keys = (host: string, path = "/") =>
    (shellTabsFor(host, path) ?? []).map((t) => t.key);

  it("place 는 지도·내 찜·서비스를 갖는다", () => {
    expect(keys("place.1989v.com")).toEqual(["map", "favorites", "services"]);
  });

  it("place 관광지 상세는 탭바가 없다 — 하단 행동 바가 그 자리를 쓴다", () => {
    expect(shellTabsFor("place.1989v.com", "/attractions/126508")).toBeNull();
    expect(shellTabsFor("place.1989v.com", "/en/attractions/2001")).toBeNull();
  });

  it("place 허브·지역·가이드는 탭바가 그대로다", () => {
    for (const path of [
      "/",
      "/en",
      "/regions/11",
      "/en/regions/11",
      "/regions/11/parking",
      "/guides",
    ]) {
      expect(keys("place.1989v.com", path), path).toEqual([
        "map",
        "favorites",
        "services",
      ]);
    }
  });

  it("game 은 홈·게임 찾기·랜덤 게임·내 게임·기록을 갖는다", () => {
    expect(keys("game.1989v.com")).toEqual([
      "home",
      "browse",
      "random",
      "favorites",
      "history",
    ]);
  });

  it("game 탭은 지금 있는 곳 하나만 켜진다", () => {
    const active = (path: string) =>
      (shellTabsFor("game.1989v.com", path) ?? [])
        .filter((t) => t.isActive(path))
        .map((t) => t.key);
    expect(active("/")).toEqual(["home"]);
    expect(active("/en")).toEqual(["home"]);
    expect(active("/games")).toEqual(["browse"]);
    expect(active("/games/genre/puzzle")).toEqual(["browse"]);
    expect(active("/games/genre/decider")).toEqual(["random"]);
    expect(active("/draw")).toEqual(["random"]);
    expect(active("/party/ABCD")).toEqual(["random"]);
    expect(active("/favorites")).toEqual(["favorites"]);
    expect(active("/en/history")).toEqual(["history"]);
  });

  it("game 탭은 보고 있는 언어의 주소로 간다", () => {
    const to = (path: string) =>
      (shellTabsFor("game.1989v.com", path) ?? []).map((t) => t.to);
    expect(to("/")).toEqual(["/", "/games", "/games/genre/decider", "/favorites", "/history"]);
    expect(to("/en/games")).toEqual(["/en", "/en/games", "/en/games/genre/decider", "/en/favorites", "/en/history"]);
  });

  it("찜을 쓰는 호스트에는 모두 찜 탭이 있다", () => {
    // 찜 버튼이 뜨는 호스트와 찜 목록으로 가는 길이 있는 호스트는 같아야 한다
    for (const host of [
      "1989v.com",
      "game.1989v.com",
      "place.1989v.com",
      "blog.1989v.com",
    ]) {
      expect(keys(host), host).toContain("favorites");
    }
  });

  it("resume·deal 은 셸이 없다", () => {
    // 문서·단일 목록 성격이라 탭바가 소음이다 (찜 대상도 아니다)
    expect(shellTabsFor("resume.1989v.com", "/")).toBeNull();
    expect(shellTabsFor("deal.1989v.com", "/")).toBeNull();
  });

  it("게임 플레이 화면과 로그인 화면은 탭바를 숨긴다", () => {
    // 게임: rAF 경합 + 몰입 / 로그인: 일회성 중단 화면
    expect(shellTabsFor("game.1989v.com", "/games/sum-trail")).toBeNull();
    expect(shellTabsFor("1989v.com", "/login")).toBeNull();
    expect(shellTabsFor("1989v.com", "/oauth/callback")).toBeNull();
  });

  it("게임 허브·장르는 플레이 화면이 아니므로 탭바를 유지한다", () => {
    expect(shellTabsFor("game.1989v.com", "/games")).not.toBeNull();
    expect(
      shellTabsFor("game.1989v.com", "/games/genre/puzzle"),
    ).not.toBeNull();
  });
});

it("uses five real café destinations on home and back headers on inner screens", () => {
  expect(shellTabsFor("1989v.com", "/cafe")?.map((tab) => tab.key)).toEqual([
    "cafe-home",
    "cafe-compare",
    "cafe-nearby",
    "cafe-saved",
    "cafe-my",
  ]);
  for (const [path, search] of [
    ["/cafe", "?view=saved"],
    ["/cafe", "?view=nearby"],
    ["/cafe", "?q=연유라떼"],
    ["/cafe/drinks/key", ""],
    ["/cafe/filter", ""],
  ])
    expect(shellTabsFor("1989v.com", path, search)).toBeNull();
  expect(
    shellTabsFor("1989v.com", "/cafe")?.find((tab) => tab.key === "cafe-my")
      ?.to,
  ).toContain("view=my");
});


it('discovers events on rank mobile with an active tab and rank home destination', () => {
  for (const path of ['/', '/events', '/prompts', '/boards/gas']) {
    const tabs = shellTabsFor('rank.1989v.com', path)!;
    expect(tabs.map(tab => tab.key)).toEqual(['rank-home', 'events', 'services']);
    expect(tabs.find(tab => tab.key === 'events')?.to).toBe('/events');
    expect(tabs.find(tab => tab.key === 'events')?.isActive(path)).toBe(path === '/events');
    expect(tabs[0].to).toBe('/');
  }
  expect(shellTabsFor('localhost', '/events')?.[0].to).toBe('/rank');
});
