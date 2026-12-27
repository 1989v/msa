import type { CafeBrand } from '../../api/rankingApi';

const WITHHELD = [
  { slug: 'starbucks', name: '스타벅스', words: ['스타벅스', '스벅', 'starbucks'] },
  { slug: 'dalkomm', name: '달콤커피', words: ['달콤커피', 'dalkomm'] },
  { slug: 'yogerpresso', name: '요거프레소', words: ['요거프레소', 'yogerpresso'] },
];

/** The brand a visitor asked for whose drinks are not published; none once its drinks are listed again. */
export function withheldCafeBrand(query: string | undefined, slugs: string[] | undefined, published: CafeBrand[] | undefined): string | undefined {
  if (!published?.length) return undefined;
  const text = (query ?? '').replace(/\s/g, '').toLowerCase();
  return WITHHELD.find(brand => !published.some(row => row.brandSlug === brand.slug)
    && (slugs?.includes(brand.slug) || brand.words.some(word => text.includes(word))))?.name;
}
