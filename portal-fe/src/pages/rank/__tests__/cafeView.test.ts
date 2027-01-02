import { describe, expect, it } from 'vitest';
import type { CafeDrink } from '../../../api/rankingApi';
import { cafeMenuGroups, cafeMenuName, caffeineLabel, isCaffeineNone, recipeSize, volumeLabel } from '../cafeView';

describe('카페인 상태 구분', () => {
  it('없음 필터에는 공식 0과 디카페인만 들어가며 미공개는 제외한다', () => {
    expect(['DISCLOSED', 'ZERO', 'DECAF', 'UNDISCLOSED'].filter(status => isCaffeineNone(status as Parameters<typeof isCaffeineNone>[0]))).toEqual(['ZERO', 'DECAF']);
    expect(caffeineLabel({ caffeineStatus: 'UNDISCLOSED', caffeineMg: null })).toBe('미공개');
    expect(caffeineLabel({ caffeineStatus: 'ZERO', caffeineMg: 0 })).toBe('0 mg');
    expect(caffeineLabel({ caffeineStatus: 'DECAF', caffeineMg: 10 })).toBe('디카페인 · 10 mg');
  });
  it('공개됐으나 단일 수치를 확정하지 못한 원문은 미공개나 0으로 표시하지 않는다', () => {
    expect(caffeineLabel({ caffeineStatus: 'DISCLOSED', caffeineMg: null })).toBe('수치 미확정');
  });
});

describe('컵 용량 표기', () => {
  it('사이즈와 ml를 함께 보여준다', () => {
    expect(volumeLabel({ sizeLabel: 'R', cupVolumeMl: 414, volumeSource:'ROW', servingBasis: null })).toBe('R · 414ml');
  });
  it('g은 무게로 남기고 미표시 용량은 구별한다', () => {
    expect(volumeLabel({ sizeLabel: null, cupVolumeMl: null, servingBasis: '1회 제공량(g) 310' })).toBe('310g');
    expect(volumeLabel({ sizeLabel: null, cupVolumeMl: null, servingBasis: '310 g' })).toBe('310g');
    expect(volumeLabel({ sizeLabel: '370ml', cupVolumeMl: 370, volumeSource:'ROW', servingBasis: '370ml' })).toBe('370ml');
    expect(volumeLabel({ sizeLabel: null, cupVolumeMl: null, servingBasis: null })).toBe('용량 미표시');
  });
});

describe('metric display', () => {
  it('rounds only display values, preserving tiny positives', async () => {
    const { formatCafeNumber } = await import('../cafeView');
    expect(formatCafeNumber(0.004)).toBe('<0.1');
    expect(formatCafeNumber(0)).toBe('0');
    expect(formatCafeNumber(15.24)).toBe('15.2');
    expect(formatCafeNumber(10)).toBe('10');
  });
});

it('never leaks nonfinite or missing values through metadata labels', () => {
  expect(volumeLabel({ sizeLabel: null, cupVolumeMl: NaN, servingBasis: null })).toBe('용량 미표시');
  expect(caffeineLabel({ caffeineStatus: 'DISCLOSED', caffeineMg: NaN })).toBe('수치 미확정');
  expect(caffeineLabel({ caffeineStatus: 'DECAF', caffeineMg: undefined as unknown as null })).toBe('디카페인 · 수치 미확정');
});

describe('중량 기준 추정 용량', () => {
  it('g만 공개된 음료는 ml로 환산하거나 100ml 비교에 사용하지 않는다', async () => {
    const { cafeMetric } = await import('../cafeView');
    const drink = { sugarG: 31, caffeineMg: 156, kcal: 15, sugarPer100ml: 10, caffeinePer100ml: 50.3226, kcalPer100ml: 4.8387, cupVolumeMl: 310, volumeSource: 'WEIGHT_ESTIMATE', caffeineStatus: 'DISCLOSED', servingBasis: '1회 제공량(g) 310', sizeLabel: 'S' } as unknown as Parameters<typeof cafeMetric>[0];
    expect(cafeMetric(drink, 'sugar', '100ml').amount).toBe('산출 불가');
    expect(cafeMetric(drink, 'caffeine', '100ml').amount).toBe('산출 불가');
    expect(cafeMetric(drink, 'sugar', 'serving').amount).toBe('31');
    expect(cafeMetric({ ...drink, volumeSource: 'ROW' }, 'sugar', '100ml').amount).toBe('10');
    expect(volumeLabel(drink)).toBe('S · 310g');
  });
});

it('requires source evidence for cached volume and never accepts brand size estimates for 100ml values', async () => {
  const { cafeMetricValue } = await import('../cafeView');
  const row = {cupVolumeMl:400,volumeMl:null,volumeSource:undefined,sugarG:8} as unknown as Parameters<typeof cafeMetricValue>[0];
  expect(cafeMetricValue(row,'sugar','100ml')).toBeNull();
  expect(cafeMetricValue({...row,volumeMl:400},'sugar','100ml')).toBe(2);
  expect(cafeMetricValue({...row,volumeSource:'BRAND_SIZE_TABLE'},'sugar','100ml')).toBeNull();
  expect(cafeMetricValue({...row,volumeSource:'ADMIN_VERIFIED'},'sugar','100ml')).toBe(2);
});

it('비교 요약은 중량으로만 공개된 음료를 용량 미표시로 적지 않는다', () => {
  const row = { cupVolumeMl: null, volumeMl: null, servingBasis: null };
  expect(recipeSize({ ...row, sizeLabel: 'Tall', volumeSource: 'WEIGHT_ESTIMATE' })).toBe('Tall');
  expect(recipeSize({ ...row, sizeLabel: null, volumeSource: 'NONE' })).toBe('용량 미표시');
});

it('drops a leading size and temperature from a menu name only when the same card already states them', () => {
  expect(cafeMenuName({ menuName: '(L) HOT 카페 아메리카노', sizeLabel: 'L', temperature: 'HOT' })).toBe('카페 아메리카노');
  expect(cafeMenuName({ menuName: '(EX) ICED 연유 카페 라떼', sizeLabel: 'EX', temperature: 'ICE' })).toBe('연유 카페 라떼');
  expect(cafeMenuName({ menuName: '(L) HOT 카페 아메리카노', sizeLabel: null, temperature: null })).toBe('(L) HOT 카페 아메리카노');
  expect(cafeMenuName({ menuName: 'HOT 초코', sizeLabel: 'R', temperature: 'ICE' })).toBe('HOT 초코');
  expect(cafeMenuName({ menuName: '아이스크림 라떼', sizeLabel: 'R', temperature: 'ICE' })).toBe('아이스크림 라떼');
});

it('groups sorted recipes by a brand\'s drink, keeping the first recipe\'s place and decaf apart', () => {
  const row = (drinkKey: string, patch: Partial<CafeDrink> = {}) => ({ drinkKey, brandSlug: 'a', menuName: '연유라떼 (라지/점보)', drinkName: '연유라떼', caffeineStatus: 'DISCLOSED', ...patch } as CafeDrink);
  const rows = [row('tea', { menuName: '얼그레이', drinkName: '얼그레이' }), row('large'), row('decaf', { caffeineStatus: 'DECAF' }), row('other-brand', { brandSlug: 'b' }), row('jumbo'), row('unnamed', { drinkName: undefined, menuName: '연유라떼' })];
  expect(cafeMenuGroups(rows).map(group => group.map(item => item.drinkKey))).toEqual([['tea'], ['large', 'jumbo', 'unnamed'], ['decaf'], ['other-brand']]);
});
