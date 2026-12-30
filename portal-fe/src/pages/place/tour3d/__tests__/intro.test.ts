import { expect, it } from 'vitest';
import { guideIntroEn } from '../guide-intro-en';
import sites from '../sites.json';
it('covers every site without a matching English attraction record', () => {
  const missingEnglish = sites.filter(site => !site.alternateId);
  expect(missingEnglish).toHaveLength(103);
  expect(Object.keys(guideIntroEn).sort()).toEqual(missingEnglish.map(site => site.id).sort());
  for (const site of missingEnglish) {
    const intro = guideIntroEn[site.id];
    expect(intro.length).toBeGreaterThan(100);
    expect(intro.length).toBeLessThan(400);
    expect(intro).not.toMatch(/[<>]|Loading|not available|coming soon/i);
  }
  expect(new Set(Object.values(guideIntroEn)).size).toBe(missingEnglish.length);
});
