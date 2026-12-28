import { describe, expect, it } from 'vitest';
import { koreaSeason } from './season';

describe('Korea destination season', () => {
  it('covers all twelve calendar months', () => {
    [3, 3, 0, 0, 0, 1, 1, 1, 2, 2, 2, 3].forEach((expected, index) => {
      expect(koreaSeason(new Date(Date.UTC(2026, index, 15)))).toBe(expected);
    });
  });
  it('switches at Korean midnight, independent of the visitor offset', () => {
    expect(koreaSeason(new Date('2026-02-28T14:59:59Z'))).toBe(3);
    expect(koreaSeason(new Date('2026-02-28T15:00:00Z'))).toBe(0);
    expect(koreaSeason(new Date('2026-02-28T07:00:00-08:00'))).toBe(0);
    expect(koreaSeason(new Date('2026-11-30T15:00:00Z'))).toBe(3);
  });
});
