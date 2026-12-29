import { expect, it } from 'vitest';
import { cafeResultMatchLabel, cafeSearchMatchLabel } from '../cafeSearchMatch';
it('distinguishes official matching provenance without inferring aliases from a tier', () => {
  expect(cafeSearchMatchLabel({ matchType: 'EXACT', matchReason: 'EXACT_NAME' })).toBe('이름 일치');
  expect(cafeSearchMatchLabel({ matchType: 'SIMILAR', matchReason: 'REGISTERED_ALIAS' })).toBe('등록 별칭 일치');
  expect(cafeSearchMatchLabel({ matchType: 'SIMILAR', matchReason: 'SIMILAR' })).toBe('유사 메뉴');
  expect(cafeSearchMatchLabel({ matchType: 'RELATED', matchReason: 'RELATED' })).toBe('연관 메뉴');
  expect(cafeSearchMatchLabel({ matchType: 'SIMILAR' })).toBe('유사');
  expect(cafeSearchMatchLabel({})).toBeNull();
});
it('labels a result card only when the listed menu is named differently from the search', () => {
  expect(cafeResultMatchLabel({ matchType: 'EXACT', matchReason: 'EXACT_NAME' })).toBeNull();
  expect(cafeResultMatchLabel({ matchType: 'EXACT' })).toBeNull();
  expect(cafeResultMatchLabel({ matchType: 'SIMILAR', matchReason: 'REGISTERED_ALIAS' })).toBe('등록 별칭 일치');
  expect(cafeResultMatchLabel({ matchType: 'SIMILAR', matchReason: 'SIMILAR' })).toBe('유사 메뉴');
  expect(cafeResultMatchLabel({})).toBeNull();
});
