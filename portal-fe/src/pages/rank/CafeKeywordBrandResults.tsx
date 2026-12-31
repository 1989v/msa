import type { ComponentProps } from 'react';
import CafeCompactRows from './CafeCompactRows';
import CafeBrandCarousel from './CafeBrandCarousel';
import CafeBrandMenuCards from './CafeBrandMenuCards';

type Props = Omit<ComponentProps<typeof CafeCompactRows>, 'renderCards'> & { page: number; size: number; onPage: (page: number) => void };

export default function CafeKeywordBrandResults({ page: requestedPage, size, onPage, ...props }: Props) {
  return <div className="cafe-keyword-brand-results">
    <CafeCompactRows {...props} tradeoffRows={props.rows.slice(0, size)} renderCards={cards => {
      // Insertion order retains each brand's first match in the globally sorted results.
      const brands = new Map<string, typeof cards>();
      cards.forEach(card => brands.set(card.entry.brandSlug, [...(brands.get(card.entry.brandSlug) ?? []), card]));
      const all = [...brands];
      const pages = Math.ceil(all.length / size);
      const page = Math.min(requestedPage, Math.max(0, pages - 1));
      return <>
        {all.slice(page * size, (page + 1) * size).map(([slug, drinks]) => {
          const name = drinks[0].entry.brandName;
          const menus = new Map<string, typeof cards>();
          drinks.forEach(card => {
            const menu = card.entry.drink?.menuName ?? slug;
            menus.set(menu, [...(menus.get(menu) ?? []), card]);
          });
          return <section className="cafe-keyword-brand-section" key={slug} aria-label={`${name} 검색 결과`}>
            <CafeBrandCarousel section="keyword" name={name} slug={slug} count={menus.size}>
              {shown => <CafeBrandMenuCards slug={slug} name={name} menus={menus} limit={shown} />}
            </CafeBrandCarousel>
          </section>;
        })}
        {pages > 1 && <nav className="cafe-pagination" aria-label="브랜드 페이지">
          <button disabled={page === 0} onClick={() => onPage(page - 1)}>이전</button><span>{page + 1} / {pages}</span><button disabled={page + 1 >= pages} onClick={() => onPage(page + 1)}>다음</button>
        </nav>}
      </>;
    }} />
  </div>;
}
