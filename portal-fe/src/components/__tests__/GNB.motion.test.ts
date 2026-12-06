import { expect, it } from 'vitest';
import css from '../GNB.css?raw';

// jsdom cannot run CSS transitions. Inspect the shipped stylesheet's motion
// contract here; viewport position and in-between animation frames need browser QA.
function rules() {
  const style = document.createElement('style');
  style.textContent = css;
  document.head.append(style);
  const sheet = style.sheet!;
  const desktop = Array.from(sheet.cssRules).find(rule => rule instanceof CSSMediaRule && rule.conditionText === '(min-width: 768px)') as CSSMediaRule;
  const reduced = Array.from(sheet.cssRules).find(rule => rule instanceof CSSMediaRule && rule.conditionText === '(prefers-reduced-motion: reduce)') as CSSMediaRule;
  const declaration = (group: CSSMediaRule, selector: string) => (Array.from(group.cssRules).find(rule => rule instanceof CSSStyleRule && rule.selectorText === selector) as CSSStyleRule).style;
  return { style, desktop, reduced, declaration };
}

it('uses reversible compositor transitions with a faster tuck and preserves final geometry under reduced motion', () => {
  const { style, desktop, reduced, declaration } = rules();
  try {
    const reveal = declaration(desktop, '.gnb--motion-ready .gnb-chrome');
    const tuck = declaration(desktop, '.gnb--scrolled .gnb-chrome');
    expect(reveal.getPropertyValue('transition')).toBe('transform var(--ko-duration-slow) var(--kh-ease-enter)');
    expect(tuck.getPropertyValue('transition-duration')).toBe('');
    expect(declaration(desktop, '.gnb--motion-ready.gnb--scrolled .gnb-chrome').getPropertyValue('transition-duration')).toBe('var(--ko-duration-normal)');
    expect(tuck.getPropertyValue('transform')).toContain('--gnb-global-height');
    expect(declaration(desktop, '.gnb-chrome').getPropertyValue('transform')).toBe('translateY(0)');
    const reducedStyle = declaration(reduced, '.gnb--motion-ready .gnb-chrome');
    expect(reducedStyle.getPropertyValue('transition')).toBe('none');
    expect(reducedStyle.getPropertyValue('transform')).toBe('');
    // Early visibility changes would erase the slide, especially on info/install pages.
    expect(css).not.toMatch(/visibility\s*:\s*hidden/);
    expect(css).not.toMatch(/@keyframes|animation\s*:/);
  } finally { style.remove(); }
});
