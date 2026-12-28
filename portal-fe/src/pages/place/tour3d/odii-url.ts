export function odiiWidgetUrl(value: string | undefined, en: boolean): string | null {
  try {
    const u = new URL(value ?? '');
    const t = u.searchParams.get('tlid'), s = u.searchParams.get('slid'), l = en ? 'en' : 'ko';
    return u.origin === 'https://www.odii.kr' && !u.username && !u.password && u.pathname === '/smarttour_web/story/detail' && t && s && /^\d+$/.test(t) && /^\d+$/.test(s) && u.searchParams.get('lang') === l ? `https://www.odii.kr/smarttour_web/theme/widget?tlid=${t}&slid=${s}&lang=${l}` : null;
  } catch { return null; }
}
