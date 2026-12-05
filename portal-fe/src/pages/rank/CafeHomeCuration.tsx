import type { CafeFilters, CafeShortcutEntry } from '../../api/rankingApi';
import { CafeCup, CafeConditionIcon } from './CafeArt';
import { cafeCategories, selectCafeCategory } from './cafeCategories';

const artwork: Record<string,string> = { coffee:'아메리카노','coffee-latte':'카페라떼','non-coffee':'고구마라떼',tea:'녹차',ade:'레몬에이드',blended:'딸기스무디',juice:'오렌지주스',decaf:'디카페인 아메리카노',etc:'우유' };
export default function CafeHomeCuration({ entries, observed, choose, filter }: { entries:CafeShortcutEntry[]; observed:boolean; choose:(query:string)=>void; filter:(filters:CafeFilters)=>void }) {
  return <div className="cafe-home-curation" aria-label="음료 둘러보기">
    <section><h2>어떤 음료가 좋으세요?</h2><nav className="cafe-curation-types" aria-label="음료 유형">{cafeCategories.filter(category=>['coffee','coffee-latte','non-coffee','tea'].includes(category.slug)).map(category=><button key={category.slug} onClick={()=>filter(selectCafeCategory({},category.slug))}><CafeCup name={artwork[category.slug]} /><strong>{category.label}</strong></button>)}</nav></section>
    <section><h2>{observed?'전날 많이 찾은 메뉴':'추천 메뉴'}</h2><nav className="cafe-curation-menus" aria-label="추천 메뉴 둘러보기">{entries.slice(0,3).map(term=><button key={term.key} onClick={()=>choose(term.query)}><CafeCup name={term.query} /><strong>{term.label}</strong></button>)}</nav></section>
    <section><h2>내게 맞는 조건</h2><div className="cafe-curation-conditions">{([
      {name:'당류 낮은 음료',caption:'10g 이하',patch:{maxSugar:10},icon:'sugar'},
      {name:'저카페인 음료',caption:'50mg 이하',patch:{maxCaffeine:50},icon:'caffeine'},
      {name:'저칼로리 음료',caption:'200kcal 이하',patch:{maxKcal:200},icon:'kcal'},
    ] as const).map(item=><button key={item.name} onClick={()=>filter(item.patch)}><CafeConditionIcon kind={item.icon}/><span><strong>{item.name}</strong><small>{item.caption}</small></span></button>)}</div></section>
  </div>;
}
