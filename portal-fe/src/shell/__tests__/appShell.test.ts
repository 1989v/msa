import { describe, expect, it } from 'vitest';
import { shellTabsFor } from '../appShell';

/**
 * 호스트별 탭 구성 고정 (ADR-0080).
 *
 * place 는 셸이 아예 없어서 **관광지를 찜할 수는 있는데 목록으로 갈 길이 없었다** —
 * 라우트도 화면도 준비돼 있는데 진입점만 빠져 있었고, 화면을 만든 사람과 셸을 만든
 * 사람이 달라 아무도 눈치채지 못했다. 그 조합을 여기서 못 박는다.
 */
describe('shellTabsFor — 호스트별 탭', () => {
  const keys = (host: string, path = '/') => (shellTabsFor(host, path) ?? []).map((t) => t.key);

  it('place 는 지도·내 찜·서비스를 갖는다', () => {
    expect(keys('place.1989v.com')).toEqual(['map', 'favorites', 'services']);
  });

  it('place 관광지 상세는 탭바가 없다 — 하단 행동 바가 그 자리를 쓴다', () => {
    expect(shellTabsFor('place.1989v.com', '/attractions/126508')).toBeNull();
    expect(shellTabsFor('place.1989v.com', '/en/attractions/2001')).toBeNull();
  });

  it('place 허브·지역·가이드는 탭바가 그대로다', () => {
    for (const path of ['/', '/en', '/regions/11', '/en/regions/11', '/regions/11/parking', '/guides']) {
      expect(keys('place.1989v.com', path), path).toEqual(['map', 'favorites', 'services']);
    }
  });

  it('game 은 로비·장르·내 찜·서비스를 갖는다', () => {
    expect(keys('game.1989v.com')).toEqual(['lobby', 'genres', 'favorites', 'services']);
  });

  it('찜을 쓰는 호스트에는 모두 찜 탭이 있다', () => {
    // 찜 버튼이 뜨는 호스트와 찜 목록으로 가는 길이 있는 호스트는 같아야 한다
    for (const host of ['1989v.com', 'game.1989v.com', 'place.1989v.com', 'blog.1989v.com']) {
      expect(keys(host), host).toContain('favorites');
    }
  });

  it('resume·deal 은 셸이 없다', () => {
    // 문서·단일 목록 성격이라 탭바가 소음이다 (찜 대상도 아니다)
    expect(shellTabsFor('resume.1989v.com', '/')).toBeNull();
    expect(shellTabsFor('deal.1989v.com', '/')).toBeNull();
  });

  it('게임 플레이 화면과 로그인 화면은 탭바를 숨긴다', () => {
    // 게임: rAF 경합 + 몰입 / 로그인: 일회성 중단 화면
    expect(shellTabsFor('game.1989v.com', '/games/sum-trail')).toBeNull();
    expect(shellTabsFor('1989v.com', '/login')).toBeNull();
    expect(shellTabsFor('1989v.com', '/oauth/callback')).toBeNull();
  });

  it('게임 허브·장르는 플레이 화면이 아니므로 탭바를 유지한다', () => {
    expect(shellTabsFor('game.1989v.com', '/games')).not.toBeNull();
    expect(shellTabsFor('game.1989v.com', '/games/genre/puzzle')).not.toBeNull();
  });
});

it('uses café navigation only inside café while retaining portal and services', () => {
  expect(shellTabsFor('1989v.com','/cafe')?.map(tab=>tab.key)).toEqual(['cafe-home','cafe-compare','cafe-nearby','cafe-saved','services']);
  const tabs = shellTabsFor('1989v.com','/cafe','?view=saved')!;
  expect(tabs.filter(tab=>tab.isActive('/cafe')).map(tab=>tab.key)).toEqual(['cafe-saved']);
});

 it('preserves cafe search criteria while moving between compare and nearby', () => {
  const tabs=shellTabsFor('1989v.com','/cafe','?q=연유라떼&temperature=ICE&basis=100ml&view=nearby')!;
  expect(tabs.filter(tab=>tab.isActive('/cafe')).map(tab=>tab.key)).toEqual(['cafe-nearby']);
  for(const key of ['cafe-compare','cafe-nearby']) {
    const tab=tabs.find(tab=>tab.key===key)!;const query=new URL(tab.to!,'https://example.test').searchParams;
    expect(query.get('q')).toBe('연유라떼');expect(query.get('temperature')).toBe('ICE');expect(query.get('basis')).toBe('100ml');
    expect(query.get('view')).toBe(key==='cafe-nearby'?'nearby':'compare');
  }
  expect(tabs.find(tab=>tab.key==='cafe-home')?.to).toBe('/cafe?view=home');
 });
