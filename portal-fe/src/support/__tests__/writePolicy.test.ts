import { describe, expect, it, vi } from 'vitest';
import { boundComposition, checkedPolicy, limitTextEdit, normalLimits, normalWriteLimits, retryAfterSeconds, textCount, waitDuration } from '../writePolicy';
import { supportError } from '../errors';

describe('grapheme-safe bounded edits', () => {
  it('limits code points without cutting astral emoji, flags, modifiers or joined families', () => {
    expect(limitTextEdit('', '😀'.repeat(81), 80)).toBe('😀'.repeat(80));
    for (const cluster of ['🇰🇷', '👍🏽', '👨‍👩‍👧‍👦', '한']) {
      const size = textCount(cluster);
      expect(limitTextEdit('', cluster, size - 1)).toBe('');
      expect(limitTextEdit('', cluster.repeat(2), size)).toBe(cluster);
    }
    expect(limitTextEdit('a', 'a\u0301', 1)).toBe('a');
  });
  it('retains existing text surrounding a paste and permits replacing a selection at the limit', () => {
    expect(limitTextEdit('abcd', 'abXYZcd', 5)).toBe('abXcd');
    expect(limitTextEdit('abcd', 'ab😀d', 4)).toBe('ab😀d');
    expect(limitTextEdit('abcde', 'abcdeZ', 5)).toBe('abcde');
  });
  it('uses trimmed Unicode counts and preserves oversized drafts until edits shrink them', () => {
    expect(textCount('  😀가\n')).toBe(2);
    expect(limitTextEdit('', '  😀가나다  ', 3).trim()).toBe('😀가나');
    expect(limitTextEdit('abcdef', 'abcdefg', 3)).toBe('abcdef');
    expect(limitTextEdit('abcdef', 'abcde', 3)).toBe('abcde');
    expect(limitTextEdit('abcdef', 'abXYef', 3)).toBe('abcdef');
  });
});

describe('server policy and cooldown feedback', () => {
  it('requires a complete bounded server contract without inventing elevation', () => {
    expect(checkedPolicy({ textEnabled: true, limits: normalLimits, writeLimits: normalWriteLimits })).toBe(true);
    expect(checkedPolicy({ textEnabled: true })).toBe(false);
    expect(checkedPolicy({ textEnabled: true, limits: { BUG: normalLimits.BUG }, writeLimits: normalWriteLimits })).toBe(false);
    expect(checkedPolicy({ textEnabled: true, limits: normalLimits, writeLimits: { minute: 6, hour: 20, day: 50 } })).toBe(false);
    expect(checkedPolicy({ textEnabled: true, limits: { ...normalLimits, BUG: { titleMax: 80, bodyMax: NaN } }, writeLimits: normalWriteLimits })).toBe(false);
  });
  it('reads retry seconds or HTTP dates without displaying arbitrary header text', () => {
    expect(retryAfterSeconds({ response: { headers: { 'retry-after': '60' } } })).toBe(60);
    expect(retryAfterSeconds({ response: { headers: { 'Retry-After': 'Tue, 01 Jan 2030 00:01:00 GMT' } } }, Date.parse('2030-01-01T00:00:00Z'))).toBe(60);
    expect(retryAfterSeconds({ response: { headers: { 'retry-after': '<script>private</script>' } } })).toBeNull();
    expect(retryAfterSeconds({ response: { headers: { 'retry-after': '-1' } } })).toBeNull();
  });
  it('distinguishes write suspension from ordinary quota limits, retaining generic safe errors', () => {
    expect(supportError({ response: { status: 429, headers: { 'retry-after': '60' }, data: { error: { code: 'SUPPORT_WRITE_SUSPENDED', message: 'private' } } } })).toContain('반복된 접수');
    expect(supportError({ response: { status: 429, headers: { 'Retry-After': '90' }, data: { error: { code: 'SUPPORT_RATE_LIMIT' } } } })).toContain('2분');
    expect(supportError({ response: { status: 500, data: { error: { message: '<html>private</html>' } } } })).not.toContain('private');
  });
});

it('bounds giant whitespace pastes and temporary IME work before scanning', () => {
  const paste = ' '.repeat(1_000_000) + 'private';
  expect(limitTextEdit('', paste, 80).length).toBeLessThanOrEqual(576);
  expect(boundComposition(paste, '', 5000).length).toBeLessThanOrEqual(20256);
});

it('keeps emoji clusters intact in browsers without Intl.Segmenter', () => {
  vi.stubGlobal('Intl', undefined);
  try {
    for (const emoji of ['👍🏽', '🇰🇷', '👨‍👩‍👧‍👦', '1️⃣']) {
      expect(limitTextEdit('', emoji, textCount(emoji) - 1)).toBe('');
      expect(limitTextEdit('', emoji.repeat(2), textCount(emoji))).toBe(emoji);
    }
  } finally { vi.unstubAllGlobals(); }
});

it('uses human-readable retry durations', () => {
  expect(waitDuration(30)).toBe('30초');
  expect(waitDuration(90)).toBe('2분');
  expect(waitDuration(3600)).toBe('1시간');
  expect(waitDuration(86400)).toBe('1일');
});

it('keeps the bounded editor readable and wrapping on mobile without changing heritage tokens', async () => {
  const { readFileSync } = await import('node:fs');
  const css = readFileSync('src/support/support.css', 'utf8');
  const mobile = css.slice(css.indexOf('@media (max-width: 760px)'));
  expect(mobile).toMatch(/\.support-page \.support-writing textarea\s*\{[^}]*font-size:\s*16px/);
  expect(mobile).toMatch(/\.support-page select\s*\{[^}]*font-size:\s*16px/);
  expect(mobile).toMatch(/\.support-field-heading\s*\{[^}]*flex-wrap:\s*wrap/);
  expect(css).toMatch(/\.support-write-limits[^}]*font-size:\s*13px/);
  expect(css).not.toMatch(/#[0-9a-f]{3,8}\b/i);
});
