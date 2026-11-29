import { existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { expect, it } from 'vitest';
import catalog from './fixtures/game-catalog-20261015.json';
import { gameGuideSources, gamePlayGuide, gameSelectionGuide } from '../gameGuide.mjs';
import { gameDetailLastmod } from '../gameContentDates.mjs';
import { detailMeta, videoGameJsonLd } from '../copy.mjs';
import { renderDetail } from '../../../scripts/prerender-seo.mjs';
import { GameAboutPanel } from '../../pages/games/GameDetailPanels';
import { displayTitle, type GameDetail } from '../../api/gameApi';

const shell = '<html><head><!--seo:start--><!--seo:end--></head><body><div id="root"></div></body></html>';

it.each(['ko', 'en'] as const)('all catalog games share complete initial/live instructions and unique titles: %s', (lang) => {
  expect(catalog).toHaveLength(84);
  const titles = catalog.map(game => detailMeta(lang, game).title);
  expect(new Set(titles).size).toBe(84);
  expect(gameSelectionGuide(lang).picks.map(pick => pick.slug)).toEqual(['marble-race', 'block-burst', 'mine-pioneer', 'seven-seconds', 'circle-trace', 'rift-front']);
  for (const item of catalog) {
    expect(gameDetailLastmod(item)).toBe(['last-lift', 'sheath-watch'].includes(item.slug) ? '2026-11-29' : '2026-10-15');
    const game = { ...item, description: '게임 소개', descriptionEn: 'Game introduction', ratingCount: 0 } as GameDetail;
    const guide = gamePlayGuide(game.slug, lang)!;
    expect(guide.length, game.slug).toBeGreaterThanOrEqual(3);
    for (const source of gameGuideSources(game.slug)) {
      expect(existsSync(resolve(__dirname, '../../../public/games', source)), source).toBe(true);
    }
    expect(gameGuideSources(game.slug).length).toBeGreaterThan(0);
    const html = new DOMParser().parseFromString(renderDetail(shell, lang, game, [game]), 'text/html');
    const live = render(<MemoryRouter><GameAboutPanel game={game} lang={lang} favorites={null} /></MemoryRouter>);
    for (const line of guide) {
      expect(line.text.trim().length).toBeGreaterThan(12);
      if (lang === 'en') expect(line.text).not.toMatch(/[가-힣]/u);
      expect(html.querySelector('.game-play-guide')?.textContent).toContain(line.text);
      expect(live.container.querySelector('.game-play-guide')?.textContent).toContain(line.text);
    }
    expect(html.querySelector('h1')?.textContent).toBe(detailMeta(lang, game).heading);
    live.unmount();
  }
});

it.each(['ko', 'en'])('distinguishes the two archer games in heading and schema: %s', (lang) => {
  const games = catalog.filter(game => ['marine-command', 'archer-outbreak'].includes(game.slug));
  expect(new Set(games.map(game => detailMeta(lang, game).heading)).size).toBe(2);
  for (const game of games) {
    expect(videoGameJsonLd(lang, game).name).toBe(detailMeta(lang, game).heading);
    expect(displayTitle(game, lang as 'ko' | 'en')).toBe(detailMeta(lang, game).heading);
  }
});

it('keeps the existing title-only display contract and English fallback', () => {
  expect(displayTitle({ title: '원래 이름', titleEn: null }, 'en')).toBe('원래 이름');
  expect(displayTitle({ title: '원래 이름', titleEn: 'Original' }, 'en')).toBe('Original');
  expect(displayTitle({ title: '원래 이름', titleEn: 'Original' }, 'ko')).toBe('원래 이름');
});

it('describes the free 2D sheath slash loop, branching upgrades and staged weapon pool', () => {
  expect(catalog.find(item => item.slug === 'sheath-watch')!.genre).toBe('ACTION');
  const ko = gamePlayGuide('sheath-watch', 'ko')!.map(line => line.text).join(' ');
  const en = gamePlayGuide('sheath-watch', 'en')!.map(line => line.text).join(' ');
  for (const mechanic of ['자유롭게 베세요', '손가락', '동전', '강화 공방', '뿅망치·말린 생선·녹슨 검', '6장 광선검', '장마다 한 번', '420', '손을 떼고', '연습', '일반 두 라운드', '전용 보스', '1-3 보스', '보스 연전', '공격 예고', '특수 효과 강화', '12% → 20% → 30%', '6초 대기', '되긋기']) expect(ko).toContain(mechanic);
  for (const mechanic of ['freely slash', 'press Space/J', 'coins', 'branching', 'Chapter one', 'chapters two through six', '420 world units', 'release and press again', 'once per chapter', 'two regular rounds', 'Boss Rush', 'attack warnings', 'six-second cooldown', '12% base chance', 'Special upgrades']) expect(en).toContain(mechanic);
  expect(ko).not.toContain('세 갈래');
  expect(en).not.toContain('three lanes');
  expect(ko).not.toMatch(/초 충전|안쪽 주머니/);
  expect(en).not.toMatch(/recharge|pocket skill/);
});
