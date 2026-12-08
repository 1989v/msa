/** Retired service URLs retain every filter and fragment when opening the rank feature. */
export function todayEventsRedirect(hostname: string, search = '', hash = ''): string | null {
  const production = hostname === '1989v.com' || hostname.endsWith('.1989v.com');
  return production && hostname !== 'rank.1989v.com'
    ? `https://rank.1989v.com/events${search}${hash}`
    : null;
}
