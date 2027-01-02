import type { CafeDrink, CaffeineStatus } from '../../api/rankingApi';

export const isCaffeineNone = (status: CaffeineStatus): boolean => status === 'ZERO' || status === 'DECAF';
export const caffeineLabel = (drink: Pick<CafeDrink, 'caffeineMg' | 'caffeineStatus'>): string => {
  if (drink.caffeineStatus === 'UNDISCLOSED') return '미공개';
  const amount = drink.caffeineMg == null || !Number.isFinite(drink.caffeineMg) ? '수치 미확정' : `${drink.caffeineMg} mg`;
  return drink.caffeineStatus === 'DECAF' ? `디카페인 · ${amount}` : amount;
};

export const volumeExplanation = '공식 브랜드 사이즈표 기준 컵 용량입니다. 실제 음료량은 다를 수 있습니다.';
export const weightEstimateNote = '공식 자료에 컵 용량(ml)이 없어 100ml 기준 수치를 계산하지 못했습니다. 중량(g)은 용량으로 바꿔 계산하지 않습니다.';
export const verifiedCafeVolume = (drink: Pick<CafeDrink, 'cupVolumeMl'> & Partial<Pick<CafeDrink, 'volumeSource' | 'volumeMl'>>) => ((drink.volumeSource === undefined && drink.volumeMl === drink.cupVolumeMl) || drink.volumeSource === 'ROW' || drink.volumeSource === 'ADMIN_VERIFIED') && drink.cupVolumeMl != null && Number.isFinite(drink.cupVolumeMl) && drink.cupVolumeMl > 0;
export const volumeLabel = (drink: Pick<CafeDrink, 'sizeLabel' | 'cupVolumeMl' | 'servingBasis'> & Partial<Pick<CafeDrink, 'volumeSource' | 'volumeMl'>>): string => {
  const weight = drink.servingBasis?.match(/제공량\s*\(g\)\s*(\d+(?:\.\d+)?)/i)?.[1] ?? drink.servingBasis?.match(/(?:^|[^\d.])(\d+(?:\.\d+)?)\s*g(?:$|[^a-z])/i)?.[1];
  const amount = verifiedCafeVolume(drink) ? `${drink.cupVolumeMl}ml` : weight ? `${weight}g` : '용량 미표시';
  return drink.sizeLabel && drink.sizeLabel !== amount ? `${drink.sizeLabel} · ${amount}` : amount;
};
/** 이름 앞의 크기·온도 표시가 같은 줄에 따로 나오는 크기·온도와 같으면 이름에서는 뺀다. */
export const cafeMenuName = (drink: Pick<CafeDrink, 'menuName'> & { sizeLabel?: string | null; temperature?: string | null }): string => {
  let name = drink.menuName.trim();
  if (drink.sizeLabel && name.toUpperCase().startsWith(`(${drink.sizeLabel.toUpperCase()})`)) name = name.slice(drink.sizeLabel.length + 2).trim();
  const temperature = drink.temperature === 'HOT' ? /^HOT\s+/i : drink.temperature === 'ICE' ? /^(?:ICED|ICE)\s+/i : null;
  if (temperature) name = name.replace(temperature, '');
  return name || drink.menuName;
};
/** 한 카드로 묶는 음료 이름. 크기와 온도는 이 이름 아래에서 고르고, 디카페인은 카페인이 다른 메뉴라 따로 둔다. */
export const cafeMenuLabel = (drink: Pick<CafeDrink, 'drinkName' | 'menuName' | 'caffeineStatus'>): string => `${drink.drinkName || drink.menuName}${drink.caffeineStatus === 'DECAF' ? ' · 디카페인' : ''}`;
export const cafeMenuKey = (drink: Pick<CafeDrink, 'brandSlug' | 'drinkName' | 'menuName' | 'caffeineStatus'>): string => JSON.stringify([drink.brandSlug, cafeMenuLabel(drink)]);
/** 정렬된 레시피를 브랜드의 음료별로 묶는다. 묶음의 자리와 첫 레시피는 정렬에서 먼저 나온 것을 따른다. */
export function cafeMenuGroups(rows: CafeDrink[]): CafeDrink[][] {
  const groups = new Map<string, CafeDrink[]>();
  for (const row of rows) {
    const key = cafeMenuKey(row);
    const group = groups.get(key);
    if (group) group.push(row); else groups.set(key, [row]);
  }
  return [...groups.values()];
}
/** Comparison rows carry no serving weight, so a weight-based recipe shows only its size name here. */
export const recipeSize = (row: Parameters<typeof volumeLabel>[0]) => row.volumeSource === 'WEIGHT_ESTIMATE' ? row.sizeLabel : volumeLabel(row);


export type CafeMetric = 'sugar' | 'caffeine' | 'kcal';
export const metricNames = { sugar: '당류', caffeine: '카페인', kcal: '칼로리' };
export const metricUnits = { sugar: 'g', caffeine: 'mg', kcal: 'kcal' };
export const formatCafeNumber = (value: number): string => value > 0 && value < 0.05 ? '<0.1' : Number(value.toFixed(1)).toString();
export function cafeMetric(drink: CafeDrink, metric: CafeMetric, basis: 'serving' | '100ml'): { amount: string; unit?: string; status?: string } {
  if (metric === 'caffeine' && drink.caffeineStatus === 'UNDISCLOSED') return { amount: '미공개' };
  if (metric === 'sugar' && drink.sugarDoubtful) return { amount: '확인 필요' };
  if (basis === '100ml' && !verifiedCafeVolume(drink)) return { amount: '산출 불가', status: metric === 'caffeine' && drink.caffeineStatus === 'DECAF' ? '디카페인' : undefined };
  const value = publishedMetricValue(drink, metric, basis);
  return {
    amount: value == null || !Number.isFinite(value) ? (metric === 'caffeine' ? '미확정' : '미공개') : formatCafeNumber(value),
    unit: value == null || !Number.isFinite(value) ? undefined : metricUnits[metric],
    status: metric === 'caffeine' ? (drink.caffeineStatus === 'DECAF' ? '디카페인' : undefined) : undefined,
  };
}

type MetricSource = Pick<CafeDrink, 'caffeineStatus' | 'sugarG' | 'caffeineMg' | 'kcal' | 'cupVolumeMl' | 'volumeSource' | 'volumeMl' | 'sugarDoubtful' | 'multiServing'>;

/** 한 잔 기준 비교에 넣을 값. 여러 잔 분량 제품의 수치와 열량과 맞지 않는 당류는 밝히지 않은 값처럼 뺀다. */
export function cafeMetricValue(drink: MetricSource, metric: CafeMetric, basis: 'serving' | '100ml'): number | null {
  if (drink.multiServing || (metric === 'sugar' && drink.sugarDoubtful)) return null;
  return publishedMetricValue(drink, metric, basis);
}

/** Unformatted numeric value for visual scales; tiny positive amounts must retain their bar. */
function publishedMetricValue(drink: MetricSource, metric: CafeMetric, basis: 'serving' | '100ml'): number | null {
  if (metric === 'caffeine' && drink.caffeineStatus === 'UNDISCLOSED') return null;
  const value = { sugar: drink.sugarG, caffeine: drink.caffeineMg, kcal: drink.kcal }[metric];
  if (value == null || !Number.isFinite(value)) return null;
  if (basis === 'serving') return value;
  return verifiedCafeVolume(drink)
    ? value * 100 / drink.cupVolumeMl! : null;
}

/** Additional nutrients follow the same serving/verified-volume rule as the headline metrics. */
export function cafeNutrientValue(drink: CafeDrink, value: number | null | undefined, basis: 'serving' | '100ml'): string | null {
  if (value == null || !Number.isFinite(value)) return null;
  if (basis === '100ml' && !verifiedCafeVolume(drink)) return '산출 불가';
  return formatCafeNumber(basis === '100ml' ? value * 100 / drink.cupVolumeMl! : value);
}
