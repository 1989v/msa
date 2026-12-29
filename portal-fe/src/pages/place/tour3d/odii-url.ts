export function odiiWidgetUrl(value: string | undefined, language: boolean | 'ko' | 'en' | 'ja' | 'zh-CN'): string | null {
  try {
    const u = new URL(value ?? '');
    const t = u.searchParams.get('tlid'), s = u.searchParams.get('slid'), l = typeof language === 'boolean' ? (language ? 'en' : 'ko') : language === 'ja' ? 'ja' : language === 'zh-CN' ? 'chs' : language;
    return u.origin === 'https://www.odii.kr' && !u.username && !u.password && u.pathname === '/smarttour_web/story/detail' && t && s && /^\d+$/.test(t) && /^\d+$/.test(s) && u.searchParams.get('lang') === l ? `https://www.odii.kr/smarttour_web/theme/widget?tlid=${t}&slid=${s}&lang=${l}` : null;
  } catch { return null; }
}
