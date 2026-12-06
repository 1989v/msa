import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
const css = readFileSync(resolve(__dirname, '../CafePage.css'), 'utf8');
const tokens = (source: string) => Object.fromEntries([...source.matchAll(/--cafe-([\w-]+):\s*(#[\da-fA-F]+)/g)].map(match => [match[1], match[2]]));
const tokenAliases = (palette: Record<string, string>): Record<string, string> => ({ ...palette, 'caffeine-bg': palette['badge-bg'], 'caffeine-text': palette['badge-text'] });
const base = tokenAliases(tokens(css.split(":root[data-theme='dark']")[0]));
const dark = tokenAliases({ ...base, ...tokens(css.split(":root[data-theme='dark']")[1].split('}\n')[0]) });
function luminance(color: string) { return [1, 3, 5].map(index => parseInt(color.slice(index, index + 2), 16) / 255).reduce((total, value, index) => total + [0.2126, 0.7152, 0.0722][index] * (value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4), 0); }
const pairs = [['text', 'bg'], ['text', 'surface'], ['muted', 'bg'], ['muted', 'surface'], ['muted', 'soft'], ['on-cta', 'cta'], ['active-text', 'active'], ['sugar-text', 'sugar-bg'], ['caffeine-text', 'caffeine-bg'], ['kcal-text', 'kcal-bg'], ['banner-text', 'banner'], ['badge-text', 'badge-bg'], ...['green', 'blue', 'purple', 'brown', 'teal'].map(tone => ['brand-on-dark', `brand-${tone}`]), ['brand-on-yellow', 'brand-yellow']];
describe('cafe token guardrails', () => {
  it.each([['light', base], ['dark', dark]] as const)('%s text pairs meet WCAG 4.5:1', (_theme, palette) => {
    for (const [foreground, background] of pairs) {
      const values = [luminance(palette[foreground]), luminance(palette[background])].sort((a, b) => a - b);
      expect((values[1] + 0.05) / (values[0] + 0.05), `${foreground} on ${background}`).toBeGreaterThanOrEqual(4.5);
    }
  });
  it('confines literal colors to local token declarations and preserves 44px interaction targets', () => {
    expect(css.split('\n').filter(line => /#[\da-fA-F]{3,8}\b/.test(line) && !line.includes('--cafe-'))).toEqual([]);
    expect(css).toContain('.cafe-page button { min-width: 44px;');
    expect(css).toMatch(/\.cafe-page button, \.cafe-page summary, \.cafe-page select \{ min-height: 44px;/);
    expect(css).toContain('bottom: var(--kh-shell-bottom, 0px)');
    expect(css).toMatch(/\.cafe-groups \{[^}]*flex-wrap: nowrap;[^}]*overflow-x: auto;/);
    expect(css).toMatch(/\.cafe-groups a \{[^}]*flex-shrink: 0;[^}]*white-space: nowrap;/);
    expect(css).toContain('.cafe-groups::after');
    expect(css).toContain('::-webkit-slider-runnable-track');
    expect(css).toContain('::-moz-range-progress');
    expect(css).toContain('var(--cafe-range-progress)');
  });
});

it('keeps the inline scope on the left, focus-safe mobile input, and a single scroll/snap shortcut row', () => {
  expect(css).toMatch(/\.cafe-search--inline-scope input\s*\{[^}]*font-size:\s*16px/);
  expect(css).toMatch(/\.cafe-shortcut-rail\s*\{[^}]*flex-wrap:\s*nowrap;[^}]*overflow-x:\s*auto;[^}]*scroll-snap-type:\s*x proximity/);
  expect(css).toMatch(/\.cafe-search--inline-scope \.cafe-nearby-toggle\s*\{[^}]*min-height:\s*48px/);
  expect(css).toMatch(/\.cafe-page\s*\{[^}]*touch-action:\s*pan-x pan-y/);
});

it('keeps home grouping transparent on mobile and gives desktop chips, cards and actions bounded natural rows', () => {
  const desktop = readFileSync(resolve(__dirname, '../CafeDesktop.css'), 'utf8');
  expect(desktop).toContain('.cafe-home-popular, .cafe-home-actions { display: contents; }');
  expect(desktop).toMatch(/\.cafe-home-popular \.cafe-shortcut-rail\s*\{[^}]*grid-template-columns: repeat\(4, minmax\(0, 1fr\)\)/);
  expect(desktop).toMatch(/\.cafe-home-popular \.cafe-shortcut-rail > button\s*\{[^}]*padding: var\(--ko-space-2\) var\(--ko-space-3\)/);
  expect(desktop).toMatch(/\.cafe-home-curation\s*\{[^}]*display: grid;[^}]*gap: var\(--ko-space-4\)/);
  expect(desktop).toContain('.cafe-curation-conditions strong > span { display: inline; white-space: normal; }');
  expect(desktop).toMatch(/\.cafe-home-actions\s*\{[^}]*align-self: start;[^}]*gap: var\(--ko-space-3\)/);
  expect(desktop).toMatch(/\.cafe-home-actions \.cafe-brand-browse\s*\{[^}]*grid-column: auto; grid-row: auto/);
  expect(desktop).toContain('word-break: keep-all; overflow-wrap: anywhere;');
  expect(desktop).toContain('.cafe-quick-compare:has(> .cafe-suggestions) > .cafe-home-popular { grid-row: 4; }');
});
