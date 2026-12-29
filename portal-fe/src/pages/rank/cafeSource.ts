const PUBLIC_DATA_HOST = /(^|\.)data\.go\.kr$/;

/** Whether a source address belongs to the government dataset rather than the brand's own site. */
export function isCafePublicData(url: string): boolean {
  let host = '';
  try { host = new URL(url).hostname; } catch { /* an unreadable address cannot be the public dataset */ }
  return PUBLIC_DATA_HOST.test(host);
}

/** Names who published the numbers: the government dataset or the brand's own site. */
export function cafeSourceName(brandName: string, url: string): string {
  return isCafePublicData(url) ? '식약처 식품영양성분 공공데이터' : `${brandName} 공식 홈페이지`;
}

/** Survey date the public dataset states for a row, kept in its notes; other rows have none. */
export function cafeSurveyDate(notes: string | null | undefined): string | undefined {
  return notes?.match(/^자료 기준일 (\d{4}-\d{2}-\d{2})$/)?.[1];
}
