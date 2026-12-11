import { existsSync, readFileSync } from 'node:fs';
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

it.each(['ko', 'en'] as const)('verified editorial fixtures share complete initial/live instructions and unique titles: %s', (lang) => {
  expect(catalog).toHaveLength(85);
  const titles = catalog.map(game => detailMeta(lang, game).title);
  expect(new Set(titles).size).toBe(85);
  expect(gameSelectionGuide(lang).picks.map(pick => pick.slug)).toEqual(['marble-race', 'block-burst', 'mine-pioneer', 'seven-seconds', 'circle-trace', 'rift-front']);
  for (const item of catalog) {
    expect(gameDetailLastmod(item)).toBe(item.slug === 'bankshot' ? '2026-12-11' : item.slug === 'sheath-watch' ? '2026-12-01' : item.slug === 'last-lift' ? '2026-11-29' : '2026-10-15');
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

it('describes the 32-weapon collection, permanent growth and boss countermove loop', () => {
  expect(catalog.find(item => item.slug === 'sheath-watch')!.genre).toBe('ACTION');
  const metadata = JSON.parse(readFileSync(resolve(__dirname, '../../../public/games/sheath-watch/metadata.json'), 'utf8'));
  expect(gamePlayGuide('sheath-watch', 'ko')![0].text).toBe(metadata.description);
  expect(gamePlayGuide('sheath-watch', 'en')![0].text).toBe(metadata.descriptionEn);
  const ko = gamePlayGuide('sheath-watch', 'ko')!.map(line => line.text).join(' ');
  const en = gamePlayGuide('sheath-watch', 'en')!.map(line => line.text).join(' ');
  for (const mechanic of ['32종', '숙련 동전', '특수 효과 동전', '브라우저', '이번 판 동전', '가드', '약점', '새로 베어야', '두 박자 룬', '번호 순서 봉인 해제', '진짜 착지', '16–33마리', '대각선', '방향 → 봉인 ①② → 두 박자 룬', '420', '보스 연전', '12% → 20% → 30%', '6초 대기', '되긋기']) expect(ko).toContain(mechanic);
  for (const mechanic of ['32 weapons', 'mastery coins', 'effect coins', 'this browser', 'run coins', 'Guarded', 'weak spot', 'fresh slash', 'two rune beats', 'numbered seals', 'real landing', '16–33 creatures', 'diagonally', 'direction → seals 1–2 → paired runes', '420 world units', 'Boss Rush', 'six-second cooldown']) expect(en).toContain(mechanic);
  expect(ko).not.toContain('이번 판에만 남습니다');
  expect(en).not.toContain('resetting each run');
});
