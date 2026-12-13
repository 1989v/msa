import type { CafeFilters, CafeShortcutEntry } from "../../api/rankingApi";
import { CafeCup, CafeConditionIcon } from "./CafeArt";
import { cafeCategories, selectCafeCategory } from "./cafeCategories";

const artwork: Record<string, string> = {
  coffee: "아메리카노",
  "coffee-latte": "카페라떼",
  "non-coffee": "고구마라떼",
  tea: "녹차",
  ade: "레몬에이드",
  blended: "딸기스무디",
  juice: "오렌지주스",
  decaf: "디카페인 아메리카노",
  etc: "우유",
};
export default function CafeHomeCuration({
  filter,
}: {
  entries: CafeShortcutEntry[];
  observed: boolean;
  choose: (query: string) => void;
  filter: (filters: CafeFilters) => void;
}) {
  return (
    <div className="cafe-home-curation" aria-label="음료 둘러보기">
      <section aria-label="낮은 영양 조건">
        <div className="cafe-curation-conditions">
          {(
            [
              {
                name: "당류 낮은 음료",
                patch: { sort: "sugar", direction: "asc", priorities: ["sugar:asc"] },
                icon: "sugar",
              },
              {
                name: "카페인 낮은 음료",
                patch: { sort: "caffeine", direction: "asc", priorities: ["caffeine:asc"] },
                icon: "caffeine",
              },
              {
                name: "칼로리 낮은 음료",
                patch: { sort: "kcal", direction: "asc", priorities: ["kcal:asc"] },
                icon: "kcal",
              },
            ] as const
          ).map((item) => (
            <button key={item.name} onClick={() => filter({ ...item.patch, priorities: [...item.patch.priorities] })}>
              <CafeConditionIcon kind={item.icon} />
              <span>
                <strong>
                  {item.name.split(" ")[0]}{" "}
                  <span>낮은 음료</span>
                </strong>
              </span>
            </button>
          ))}
        </div>
      </section>
      <nav className="cafe-quick-chips" aria-label="빠른 음료 조건"><button onClick={() => filter({ caffeine: "decaf" })}>디카페인</button><button onClick={() => filter({ maxSugar: 10 })}>당류 10g 이하</button><button onClick={() => filter({ verifiedAlternativeMilk: true })}>대체유 음료 찾기</button></nav>
      <details className="cafe-browse-more">
        <summary>음료 종류로 둘러보기</summary>
        <nav className="cafe-curation-types" aria-label="음료 유형">
          {cafeCategories.map((category) => (
            <button
              key={category.slug}
              onClick={() => filter(selectCafeCategory({}, category.slug))}
            >
              <CafeCup name={artwork[category.slug]} />
              <strong>{category.label}</strong>
            </button>
          ))}
        </nav>
      </details>
    </div>
  );
}
