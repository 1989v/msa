/** Spring=0, summer=1, autumn=2, winter=3, using the destination's calendar. */
export function koreaSeason(date = new Date()): number {
  const month = new Date(date.getTime() + 9 * 60 * 60 * 1000).getUTCMonth() + 1;
  return month >= 3 && month <= 5 ? 0 : month >= 6 && month <= 8 ? 1 : month >= 9 && month <= 11 ? 2 : 3;
}
