import type { CafeDrink } from '../../api/rankingApi';

/** Display only server-provided provenance; query substrings cannot prove an alias. */
export function cafeSearchMatchLabel(row: Pick<CafeDrink, 'matchType' | 'matchReason'>): string | null {
  if (row.matchReason) return { EXACT_NAME: '이름 일치', REGISTERED_ALIAS: '등록 별칭 일치', SIMILAR: '유사 메뉴', RELATED: '연관 메뉴' }[row.matchReason];
  return row.matchType ? { EXACT: '정확히 일치', SIMILAR: '유사', RELATED: '연관' }[row.matchType] : null;
}

/** Result cards explain only why a differently named menu is listed; an exact name needs no label. */
export function cafeResultMatchLabel(row: Pick<CafeDrink, 'matchType' | 'matchReason'>): string | null {
  return row.matchReason === 'EXACT_NAME' || (!row.matchReason && row.matchType === 'EXACT') ? null : cafeSearchMatchLabel(row);
}
