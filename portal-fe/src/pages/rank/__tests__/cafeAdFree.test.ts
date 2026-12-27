import { expect, it } from 'vitest';
import { ADSENSE_HOSTS, RANK_ORIGIN } from '../../../seo/copy.mjs';

const sources = import.meta.glob<string>(['../**/*.{ts,tsx}', '!../**/__tests__/**'], { query: '?raw', import: 'default', eager: true });

/** 커피빈·던킨·파리바게뜨는 약관이 영리 목적 이용을 제한한다. 광고를 붙이려면 먼저 허락을 받거나 세 브랜드를 내린다. */
it('카페 화면이 있는 랭킹 서비스에는 광고를 두지 않는다', () => {
  expect(Object.keys(sources).some(path => path.endsWith('/CafePage.tsx'))).toBe(true);
  expect(ADSENSE_HOSTS).not.toContain(new URL(RANK_ORIGIN).host);
  expect(Object.entries(sources).filter(([, code]) => /components\/ads\//.test(code)).map(([path]) => path)).toEqual([]);
});
