/** Only explicit activity searches infer a region. Ambiguous names stay keywords. */
export function activityRegion(query: string): string | null {
  if (!/(아이|가족|실내|비\s*오는|우천|야경|야간|\d+\s*박|\d+\s*일|일정|코스)/.test(query)) return null;
  const match = query.trim().match(/^(서울|부산|경주|제주)(?:\s|$)/);
  return match?.[1] ?? null;
}
export const itineraryIntent = (query: string) => /(?:^|\s)(?:[1-9]\s*박\s*(?:[1-9]|[12]\d|30)\s*일|여행\s*코스|일정)(?=\s|$)/.test(query);

/** Entire query must describe a regional itinerary, not a named stop. */
export function itineraryRegion(query: string): string | null {
  const match = query.trim().match(/^(서울|부산|경주|제주)\s+(?:([1-9])\s*박\s*([1-9]|[12]\d|30)\s*일|당일치기|여행\s*코스|일정)$/);
  return match?.[1] ?? null;
}
export function requestedDuration(query: string): string | null {
  if (/(?:^|\s)당일(?:치기)?$/.test(query.trim())) return '당일';
  const match = query.match(/([1-9])\s*박\s*([1-9]|[12]\d|30)\s*일/);
  return match ? `${match[1]}박${match[2]}일` : null;
}
