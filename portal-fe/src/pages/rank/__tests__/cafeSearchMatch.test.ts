import { expect, it } from 'vitest';
import { cafeSearchMatchLabel } from '../cafeSearchMatch';
it('distinguishes official matching provenance without inferring aliases from a tier', () => {
  expect(cafeSearchMatchLabel({ matchType: 'EXACT', matchReason: 'EXACT_NAME' })).toBe('이름 일치');
  expect(cafeSearchMatchLabel({ matchType: 'SIMILAR', matchReason: 'REGISTERED_ALIAS' })).toBe('등록 별칭 일치');
  expect(cafeSearchMatchLabel({ matchType: 'SIMILAR', matchReason: 'SIMILAR' })).toBe('유사 메뉴');
  expect(cafeSearchMatchLabel({ matchType: 'RELATED', matchReason: 'RELATED' })).toBe('연관 메뉴');
  expect(cafeSearchMatchLabel({ matchType: 'SIMILAR' })).toBe('유사');
  expect(cafeSearchMatchLabel({})).toBeNull();
});
