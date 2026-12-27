import type { CafeBrand, CafeDrink } from '../../api/rankingApi';
import { cafeSurveyDate } from './cafeSource';

const WITHHELD = [
  { slug: 'starbucks', name: '스타벅스', words: ['스타벅스', '스벅', 'starbucks'] },
  { slug: 'dalkomm', name: '달콤커피', words: ['달콤커피', 'dalkomm'] },
  { slug: 'yogerpresso', name: '요거프레소', words: ['요거프레소', 'yogerpresso'] },
];

/** The brand a visitor asked for whose drinks are not published; none once its drinks are listed again. */
export function withheldCafeBrand(query: string | undefined, slugs: string[] | undefined, published: CafeBrand[] | undefined): string | undefined {
  if (!published?.length) return undefined;
  return WITHHELD.find(brand => !published.some(row => row.brandSlug === brand.slug) && asksFor(brand, query, slugs))?.name;
}

function asksFor(brand: (typeof WITHHELD)[number], query: string | undefined, slugs: string[] | undefined): boolean {
  const text = (query ?? '').replace(/\s/g, '').toLowerCase();
  return !!slugs?.includes(brand.slug) || brand.words.some(word => text.includes(word));
}

/** Starbucks is listed from one old public survey, so a visitor asking for it is told what is missing. */
export function starbucksCoverage(query: string | undefined, slugs: string[] | undefined, published: CafeBrand[] | undefined, rows: Pick<CafeDrink, 'brandSlug' | 'notes'>[]): string | undefined {
  if (!published?.some(row => row.brandSlug === 'starbucks') || !asksFor(WITHHELD[0], query, slugs)) return undefined;
  const latest = rows.filter(row => row.brandSlug === 'starbucks').map(row => cafeSurveyDate(row.notes)).filter(date => !!date).sort().at(-1);
  const scope = latest ? `식약처가 공개한 ${Number(latest.slice(0, 4))}년 ${Number(latest.slice(5, 7))}월 자료` : '식약처가 공개한 자료';
  return `스타벅스는 ${scope}만 보여 드립니다. 신메뉴나 최근에 바뀐 영양정보는 스타벅스 홈페이지에서 확인해 주세요.`;
}
