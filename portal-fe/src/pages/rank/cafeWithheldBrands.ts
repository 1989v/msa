import type { CafeBrand, CafeDrink } from '../../api/rankingApi';
import { cafeSurveyDate, isCafePublicData } from './cafeSource';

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

/** Brands listed only from the public survey, so a visitor asking for one is told what is missing. */
export function surveyOnlyCoverage(query: string | undefined, slugs: string[] | undefined, published: CafeBrand[] | undefined, rows: Pick<CafeDrink, 'brandSlug' | 'notes'>[]): string | undefined {
  const text = (query ?? '').replace(/\s/g, '').toLowerCase();
  const asked = (published ?? []).filter(brand => brand.sourceUrls.length > 0 && brand.sourceUrls.every(isCafePublicData) && (
    !!slugs?.includes(brand.brandSlug) || (!!text && text.includes(brand.brandName.replace(/\s/g, '').toLowerCase())) ||
    WITHHELD.some(known => known.slug === brand.brandSlug && known.words.some(word => text.includes(word)))));
  if (!asked.length) return undefined;
  const names = asked.map(brand => brand.brandName).join(', ');
  const latest = asked.length === 1 ? rows.filter(row => row.brandSlug === asked[0].brandSlug).map(row => cafeSurveyDate(row.notes)).filter(date => !!date).sort().at(-1) : undefined;
  const scope = latest ? `식약처가 공개한 ${Number(latest.slice(0, 4))}년 ${Number(latest.slice(5, 7))}월 자료` : '식약처가 공개한 자료';
  return `${names} 메뉴는 ${scope}만 보여 드립니다. 신메뉴나 최근에 바뀐 영양정보는 ${asked.length === 1 ? names : '각 브랜드'} 홈페이지에서 확인해 주세요.`;
}
