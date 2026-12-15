import type { Capabilities, TextLimits, WriteLimits } from './api';
import { categories } from './targets';

export const normalLimits: Record<string, TextLimits> = {
  BUG: { titleMax: 80, bodyMax: 2000 },
  IMPROVEMENT: { titleMax: 80, bodyMax: 1000 },
  USAGE: { titleMax: 80, bodyMax: 1000 },
  ADVERTISING: { titleMax: 100, bodyMax: 2000 },
  PARTNERSHIP: { titleMax: 100, bodyMax: 2000 },
};
export const normalWriteLimits: WriteLimits = { minute: 1, hour: 3, day: 5 };
export const textCount = (value: string) => Array.from(value.trim()).length;
function graphemes(value: string): string[] {
  if (typeof Intl !== 'undefined' && typeof Intl.Segmenter === 'function') {
    return Array.from(new Intl.Segmenter('ko', { granularity: 'grapheme' }).segment(value), item => item.segment);
  }
  // Older browsers: keep emoji joins, flags, modifiers and combining marks together.
  const parts: string[] = [];
  let regionalCount = 0;
  for (const point of value) {
    const code = point.codePointAt(0)!;
    const regional = code >= 0x1f1e6 && code <= 0x1f1ff;
    const last = parts[parts.length - 1];
    const joins = /\p{Mark}/u.test(point) || code === 0x200d || last?.endsWith('\u200d') ||
      code >= 0x1f3fb && code <= 0x1f3ff || code >= 0xe0020 && code <= 0xe007f ||
      regional && regionalCount % 2 === 1 || code >= 0x1100 && code <= 0x11ff && !!last && /[\u1100-\u11ff]$/.test(last);
    if (last && joins) parts[parts.length - 1] += point; else parts.push(point);
    regionalCount = regional ? regionalCount + 1 : 0;
  }
  return parts;
}

function boundRaw(value: string, maximum: number): string {
  if (value.length <= maximum) return value;
  // Only scan a bounded prefix; drop its last cluster because it may continue beyond the cut.
  const parts = graphemes(value.slice(0, maximum));
  parts.pop();
  return parts.join('');
}

type TextStats = { length: number; leading: number; trailing: number };
const stats = (value: string): TextStats => ({
  length: Array.from(value).length,
  leading: Array.from(/^\s*/u.exec(value)![0]).length,
  trailing: Array.from(/\s*$/u.exec(value)![0]).length,
});
function joinStats(left: TextStats, right: TextStats): TextStats {
  return {
    length: left.length + right.length,
    leading: left.leading === left.length ? left.length + right.leading : left.leading,
    trailing: right.trailing === right.length ? right.length + left.trailing : right.trailing,
  };
}

/** Keep existing text around an insertion; never cut a surrogate pair or emoji cluster. */
export function limitTextEdit(previous: string, next: string, maximum: number): string {
  // Never scan megabytes of pasted whitespace. Keep enough raw room for formatting and emoji.
  next = boundRaw(next, Math.max(previous.length, maximum * 4 + 256));
  const nextCount = textCount(next);
  if (nextCount <= maximum || nextCount < textCount(previous)) return next;
  if (textCount(previous) > maximum) return previous;
  const oldParts = graphemes(previous);
  const newParts = graphemes(next);
  let start = 0;
  while (start < oldParts.length && start < newParts.length && oldParts[start] === newParts[start]) start++;
  let end = 0;
  while (end < oldParts.length - start && end < newParts.length - start && oldParts[oldParts.length - 1 - end] === newParts[newParts.length - 1 - end]) end++;
  const prefix = newParts.slice(0, start).join('');
  const suffix = end ? newParts.slice(-end).join('') : '';
  const prefixStats = stats(prefix);
  const suffixStats = stats(suffix);
  let insertedStats = stats('');
  const inserted: string[] = [];
  for (const part of newParts.slice(start, end ? -end : undefined)) {
    const candidateStats = joinStats(insertedStats, stats(part));
    const total = joinStats(joinStats(prefixStats, candidateStats), suffixStats);
    if (Math.max(0, total.length - total.leading - total.trailing) > maximum) break;
    inserted.push(part);
    insertedStats = candidateStats;
  }
  if (!inserted.length && newParts.length > start + end) return previous;
  return prefix + inserted.join('') + suffix;
}

/** Bound temporary IME state without breaking its current composing cluster. */
export function boundComposition(value: string, previous: string, maximum: number): string {
  return boundRaw(value, Math.max(previous.length, maximum * 4 + 256));
}

export function waitDuration(seconds: number): string {
  if (seconds >= 86400) return `${Math.ceil(seconds / 86400)}일`;
  if (seconds >= 3600) return `${Math.ceil(seconds / 3600)}시간`;
  if (seconds >= 60) return `${Math.ceil(seconds / 60)}분`;
  return `${seconds}초`;
}

/** Malformed/missing server policy never grants permission to submit or elevate limits. */
export function checkedPolicy(value: Capabilities): boolean {
  if (typeof value?.textEnabled !== 'boolean' || !value.limits || !value.writeLimits) return false;
  const validNumber = (number: unknown, min: number, max: number) => typeof number === 'number' && Number.isSafeInteger(number) && number >= min && number <= max;
  return Object.keys(categories).every(category => {
    const limit = value.limits?.[category];
    return !!limit && validNumber(limit.titleMax, 5, 100) && validNumber(limit.bodyMax, 10, 5000);
  }) && validNumber(value.writeLimits.minute, 1, 5) && validNumber(value.writeLimits.hour, 1, 20) && validNumber(value.writeLimits.day, 1, 50);
}

export function retryAfterSeconds(error: unknown, now = Date.now()): number | null {
  const headers = (error as { response?: { headers?: Record<string, unknown> & { get?: (key: string) => unknown } } })?.response?.headers;
  const raw = (typeof headers?.get === 'function' ? headers.get('retry-after') : undefined) ?? headers?.['retry-after'] ?? headers?.['Retry-After'];
  if (typeof raw !== 'string' && typeof raw !== 'number') return null;
  const text = String(raw).trim();
  const seconds = /^\d+$/.test(text) ? Number(text) : Math.ceil((Date.parse(text) - now) / 1000);
  return Number.isSafeInteger(seconds) && seconds > 0 && seconds <= 31_536_000 ? seconds : null;
}
