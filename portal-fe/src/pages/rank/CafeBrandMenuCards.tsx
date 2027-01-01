import { cloneElement, isValidElement, useState, type ComponentProps } from 'react';
import type CafeCompactRows from './CafeCompactRows';
import { cafeMenuName, volumeLabel } from './cafeView';

type Card = Parameters<NonNullable<ComponentProps<typeof CafeCompactRows>['renderCards']>>[0][number];
const menuVariants = new Map<string, string>();

/** One card per menu as grouped by the caller; size, temperature and decaf variants remain selectable. */
export default function CafeBrandMenuCards({ slug, name, menus, limit }: { slug: string; name: string; menus: Map<string, Card[]>; /** 앞에서부터 그릴 메뉴 수. 없으면 전부 그린다. */ limit?: number }) {
  const [variants, setVariants] = useState<Record<string, string>>({});
  return <>{[...menus].slice(0, limit).map(([menuName, recipes]) => {
    const key = JSON.stringify([slug, menuName]);
    const variantKey = (card: typeof recipes[number]) => card.entry.temperatureCard?.key ?? card.entry.drink?.drinkKey ?? slug;
    const selected = recipes.find(card => variantKey(card) === (variants[key] ?? menuVariants.get(key))) ?? recipes[0];
    const card = selected.withControls(recipes.length > 1 ? <label>크기·온도
      <select aria-label={`${name} ${selected.entry.drink ? cafeMenuName(selected.entry.drink) : menuName} 레시피 선택`} value={variantKey(selected)} onChange={event => {
        menuVariants.set(key, event.target.value);
        setVariants(previous => ({ ...previous, [key]: event.target.value }));
      }}>{recipes.map(card => <option key={variantKey(card)} value={variantKey(card)}>{card.entry.drink ? [card.entry.temperatureCard?.recipes.map(recipe => recipe.temperature).filter(Boolean).join('/') || card.entry.drink.temperature, volumeLabel(card.entry.drink), card.entry.drink.caffeineStatus === 'DECAF' ? '디카페인' : undefined].filter(Boolean).join(' · ') : '음료 선택 필요'}</option>)}</select>
    </label> : null);
    // 고른 레시피가 바뀌어도 같은 카드로 남긴다. 카드를 새로 그리면 선택 상자에 있던 초점이 사라진다.
    return isValidElement(card) ? cloneElement(card, { key }) : card;
  })}</>;
}
