import { useRef, useState } from "react";
import { CheckCircle2, Circle, ChevronDown } from "lucide-react";
import type { CafeFilters } from "../../api/rankingApi";
import { metricNames } from "./cafeView";
import CafeSheet from "./CafeSheet";
const nutrients = (["asc", "desc"] as const).flatMap((direction) =>
  (["sugar", "caffeine", "kcal"] as const).map((metric) => ({
    value: `${metric}:${direction}`,
    label: `${metricNames[metric]} ${direction === "asc" ? "낮은" : "높은"} 순`,
  })),
);
export default function CafeSortControls({
  filters,
  nearby,
  onChange,
  defaultRelevance = false,
  searching = true,
}: {
  filters: CafeFilters;
  nearby: boolean;
  defaultRelevance?: boolean;
  /** 음료 이름으로 찾는 중인지. 아니면 「검색 관련도」가 없으므로 기본 순서인 당류 낮은 순을 적는다. */
  searching?: boolean;
  onChange: (patch: Partial<CafeFilters>) => void;
}) {
  const trigger = useRef<HTMLButtonElement>(null);
  const dismiss = () => { setOpen(false); requestAnimationFrame(() => trigger.current?.focus()); };
  const [open, setOpen] = useState(false);
  const priorities = (filters.priorities ?? []).filter(
    (value) => nearby || !value.startsWith("distance:"),
  );
  const metric = filters.sort === "sugarPer100ml" ? "sugar" : filters.sort;
  const selected = priorities.length
    ? priorities
    : metric
      ? [`${metric}:${filters.direction ?? "asc"}`]
      : nearby && filters.nearbySort === "distance" ? ["distance:asc"] : [];
  const relevance = nearby || searching;
  const first = selected[0] ?? (nearby && !defaultRelevance ? "distance:asc" : relevance ? "relevance" : "sugar:asc");
  const options = [
    ...(relevance ? [{ value: "relevance", label: "검색 관련도 순" }] : []),
    ...(nearby ? [{ value: "distance:asc", label: "가까운 순" }] : []),
    ...nutrients,
  ];
  function apply(values: string[]) {
    const compact = values.filter((value) => value && value !== "relevance");
    const unique = compact.filter(
      (value, index) =>
        compact.findIndex(
          (item) => item.split(":")[0] === value.split(":")[0],
        ) === index,
    );
    const [metric, direction] = unique[0]?.split(":") ?? [];
    onChange({
      priorities: unique,
      nearbySort: metric === "distance" ? "distance" : undefined,
      sort:
        metric && metric !== "distance"
          ? (metric as CafeFilters["sort"])
          : undefined,
      direction: direction === "desc" ? "desc" : "asc",
    });
  }
  function choose(value: string) {
    apply(
      value === "relevance"
        ? []
        : [
            value,
            ...selected.filter(
              (item) => item.split(":")[0] !== value.split(":")[0],
            ),
          ],
    );
    dismiss();
  }
  return (
    <>
      <button
        ref={trigger}
        className="cafe-sort-trigger"
        aria-haspopup="dialog"
        onClick={() => setOpen(true)}
      >
        정렬:{" "}
        {options.find((option) => option.value === first)?.label ??
          "검색 관련도 순"}
        <ChevronDown size={16} />
      </button>
      {open && (
        <CafeSheet title="정렬 옵션" close={dismiss}>
          <div
            className="cafe-sort-options"
            role="radiogroup"
            aria-label="정렬"
          >
            {options.map((option, index) => (
              <button
                role="radio"
                aria-checked={first === option.value}
                key={option.value}
                tabIndex={first === option.value ? 0 : -1}
                onClick={() => choose(option.value)}
                onKeyDown={(event) => {
                  if (
                    ["ArrowDown", "ArrowUp", "Home", "End"].includes(event.key)
                  ) {
                    event.preventDefault();
                    const next =
                      event.key === "Home"
                        ? 0
                        : event.key === "End"
                          ? options.length - 1
                          : (index +
                              (event.key === "ArrowDown" ? 1 : -1) +
                              options.length) %
                            options.length;
                    const nextValue = options[next].value;
                    apply(nextValue === "relevance" ? [] : [nextValue, ...selected.filter(value => value.split(":")[0] !== nextValue.split(":")[0])]);
                    const radios = event.currentTarget.parentElement?.querySelectorAll<HTMLButtonElement>('[role="radio"]');
                    radios?.[next]?.focus();
                  }
                }}
              >
                {first === option.value ? (
                  <CheckCircle2 size={20} />
                ) : (
                  <Circle size={20} />
                )}
                <span>{option.label}</span>
              </button>
            ))}
          </div>
          <details className="cafe-sort-priorities">
            <summary>정렬 우선순위</summary>
            <p className="cafe-note">
              같은 수치라면 다음 우선순위를 비교합니다. 미공개 수치는
              마지막입니다.
            </p>
            {Array.from({ length: nearby ? 4 : 3 }, (_, index) => (
              <label key={index}>
                우선순위 {index + 1}
                <select
                  aria-label={`정렬 우선순위 ${index + 1}`}
                  value={selected[index] ?? ""}
                  onChange={(event) => {
                    if (index === 0 && !event.target.value) { apply([]); return; }
                    const next = [...selected];
                    if (event.target.value)
                      next[Math.min(index, next.length)] = event.target.value;
                    else next.splice(index, 1);
                    apply(next);
                  }}
                >
                  <option value="">{index === 0 ? nearby && !defaultRelevance ? "가까운 순" : relevance ? "검색 관련도 순" : "기본(당류 낮은 순)" : "조건 없음"}</option>
                  {options
                    .filter((option) => option.value !== "relevance")
                    .map((option) => (
                      <option
                        key={option.value}
                        value={option.value}
                        disabled={selected.some(
                          (value, position) =>
                            position !== index &&
                            value.split(":")[0] === option.value.split(":")[0],
                        )}
                      >
                        {option.label}
                      </option>
                    ))}
                </select>
              </label>
            ))}
            <button onClick={() => apply([])}>우선순위 초기화</button>
          </details>
        </CafeSheet>
      )}
    </>
  );
}
