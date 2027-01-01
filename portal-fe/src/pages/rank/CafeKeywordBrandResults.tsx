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
            // 같은 음료는 한 카드에서 크기·온도를 고른다. 이름에 크기·온도가 들어 있는 브랜드도 서버가 붙인 음료 이름으로 묶인다.
            // 디카페인은 카페인이 다른 메뉴라 따로 둔다.
            const drink = card.entry.drink;
            const menu = drink ? `${drink.drinkName || drink.menuName}${drink.caffeineStatus === 'DECAF' ? ' · 디카페인' : ''}` : slug;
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
