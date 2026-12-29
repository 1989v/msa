/** Only explicit activity searches infer a region. Ambiguous names stay keywords. */
export function activityRegion(query: string): string | null {
  if (!/(아이|가족|실내|비\s*오는|우천|야경|야간|\d+\s*박|\d+\s*일|일정|코스)/.test(query)) return null;
  const match = query.trim().match(/^(서울|부산|경주|제주)(?:\s|$)/);
  return match?.[1] ?? null;
}
export const itineraryIntent = (query: string) => /(?:^|\s)(?:[1-9]\s*박\s*(?:[1-9]|[12]\d|30)\s*일|여행\s*코스|일정)(?=\s|$)/.test(query);

/** Entire query must describe a regional itinerary, not a named stop. */
export function itineraryRegion(query: string): string | null {
  const match = query.trim().match(/^(서울|부산|경주|제주|인천|대전|대구|광주|울산|세종|경기|경기도|강원|강원도|충북|충청북도|충남|충청남도|전북|전라북도|전남|전라남도|경북|경상북도|경남|경상남도|강릉|속초|춘천|여수|순천|전주|목포|공주|부여|수원|통영|거제|포항|안동)\s+(?:([1-9])\s*박\s*([1-9]|[12]\d|30)\s*일|당일(?:치기)?|여행\s*코스|일정)$/);
  return match?.[1] ?? null;
}
export function requestedDuration(query: string): string | null {
  if (/(?:^|\s)당일(?:치기)?$/.test(query.trim())) return '당일';
  const match = query.match(/(?:^|\s)([1-9])\s*박\s*([1-9]|[12]\d|30)\s*일(?=\s|$)/);
  return match ? `${match[1]}박${match[2]}일` : null;
}

/** Legal province/district codes only for unambiguous Korean names. */
export function itineraryArea(query: string): { sidoCode: string; sigunguCode?: string } | null {
  const name = itineraryRegion(query);
  if (!name) return null;
  const groups: [string, string[]][] = [
    ['11',['서울']],['26',['부산']],['28',['인천']],['30',['대전']],['27',['대구']],['31',['울산']],['36',['세종']],
    ['41',['경기','경기도']],['51',['강원','강원도']],['43',['충북','충청북도']],['44',['충남','충청남도']],
    ['52',['전북','전라북도']],['12',['전남','전라남도']],['47',['경북','경상북도']],['48',['경남','경상남도']],['50',['제주']],
  ];
  const province = groups.find(([, names]) => names.includes(name));
  if (province) return { sidoCode: province[0] };
  const cities: Record<string, [string,string]> = { 경주:['47','130'], 강릉:['51','150'], 속초:['51','210'], 춘천:['51','110'], 여수:['12','130'], 순천:['12','150'], 목포:['12','110'], 공주:['44','150'], 부여:['44','760'], 통영:['48','220'], 거제:['48','310'], 안동:['47','170'] };
  return cities[name] ? { sidoCode: cities[name][0], sigunguCode: cities[name][1] } : null;
}
