/** Exact TourAPI codes: https://www.data.go.kr/data/15101578/openapi.do */
export interface PhotoRights {
  source: 'kto' | 'unknown';
  /** All distinct nonempty source assertions, including unrecognized codes. */
  codes: string[];
}

export function photoRights(url: string, source: string | null | undefined, code: unknown): PhotoRights {
  let official = false;
  try { const parsed = new URL(url); official = ['http:', 'https:'].includes(parsed.protocol) && parsed.hostname === 'tong.visitkorea.or.kr'; } catch { /* unknown source */ }
  return { source: source === 'TOURAPI' && official ? 'kto' : 'unknown',
    codes: typeof code === 'string' && code.trim() ? [code.trim()] : [] };
}

export function photoLicense(rights?: PhotoRights): 'Type1' | 'Type3' | undefined {
  if (rights?.source !== 'kto' || rights.codes.length !== 1) return undefined;
  const code = rights.codes[0];
  return code === 'Type1' || code === 'Type3' ? code : undefined;
}

export function canDecoratePhoto(rights?: PhotoRights): boolean {
  return photoLicense(rights) === 'Type1';
}

export const PHOTO_LICENSES = {
  Type1: { url: 'https://www.kogl.or.kr/info/licenseType1.do',
    ko: '공공누리 제1유형 · 출처표시', en: 'KOGL Type 1 · Attribution' },
  Type3: { url: 'https://www.kogl.or.kr/info/licenseType3.do',
    ko: '공공누리 제3유형 · 출처표시 · 변경금지', en: 'KOGL Type 3 · Attribution · No modifications' },
} as const;
