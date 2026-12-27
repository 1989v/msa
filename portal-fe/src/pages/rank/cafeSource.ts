const PUBLIC_DATA_HOST = /(^|\.)data\.go\.kr$/;

/** Names who published the numbers: the government dataset or the brand's own site. */
export function cafeSourceName(brandName: string, url: string): string {
  let host = '';
  try { host = new URL(url).hostname; } catch { /* an unreadable address cannot be the public dataset */ }
  return PUBLIC_DATA_HOST.test(host) ? '식약처 식품영양성분 공공데이터' : `${brandName} 공식 홈페이지`;
}
