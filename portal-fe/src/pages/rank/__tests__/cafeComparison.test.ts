import { describe, expect, it } from 'vitest';
import type { CafeDrink } from '../../../api/rankingApi';
import { cafeComparison, compareCafeRows, compareCafeMetric, cafeTradeoffGroups, loadCafeCatalogue } from '../cafeComparison';

const drink = (key: string, patch: Partial<CafeDrink> = {}): CafeDrink => ({ drinkKey:key, brandSlug:key, brandName:key, menuName:'테스트 레시피', sugarG:10, caffeineMg:20, kcal:30, caffeineStatus:'DISCLOSED', cupVolumeMl:100, volumeMl:100, volumeSource:'ROW', ...patch } as CafeDrink);
describe('selected recipe comparison scope', () => {
  it('deduplicates stable keys, preserves zero and all ties, excludes undisclosed per metric', () => {
    const a=drink('a',{sugarG:0,caffeineMg:0,caffeineStatus:'ZERO'}), b=drink('b',{sugarG:0,caffeineMg:99,caffeineStatus:'UNDISCLOSED'}), c=drink('c',{sugarG:null});
    const result=cafeComparison([a,b,c,a],'serving');
    expect(result.rows).toHaveLength(3);
    expect(result.metrics.sugar.minima).toEqual([a,b]);
    expect(result.metrics.sugar.known).toBe(2);
    expect(result.metrics.caffeine.minima).toEqual([a]);
    expect(result.metrics.caffeine.known).toBe(2);
    expect(cafeComparison([drink('none',{sugarG:null})],'serving').metrics.sugar.min).toBeNull();
  });
  it('compares decimal ratios exactly without rounded false ties and excludes unverified ml', () => {
    const a=drink('a',{sugarG:0.1,cupVolumeMl:0.3}), b=drink('b',{sugarG:0.3,cupVolumeMl:0.9}), c=drink('c',{sugarG:0.1000001,cupVolumeMl:0.3});
    expect(compareCafeMetric(a,b,'sugar','100ml')).toBe(0);
    expect(cafeComparison([a,b,c,drink('estimated',{sugarG:0,volumeSource:'BRAND_SIZE_TABLE'})],'100ml').metrics.sugar.minima).toEqual([a,b]);
    expect(compareCafeMetric(c,a,'sugar','100ml')).toBeGreaterThan(0);
  });
  it('sorts priorities globally across semantic tiers before paging, missing last in either direction', () => {
    const exact=drink('exact',{matchType:'EXACT',sugarG:10,caffeineMg:20}), similar=drink('similar',{matchType:'SIMILAR',sugarG:0}), tied=drink('tie',{sugarG:10,caffeineMg:0}), unknown=drink('unknown',{sugarG:null});
    const priorities=[{metric:'sugar',direction:'asc'},{metric:'caffeine',direction:'asc'}] as const;
    const rows=[unknown,exact,tied,similar].sort((a,b)=>compareCafeRows(a,b,'serving',[...priorities]));
    expect(rows.slice(0,1)).toEqual([similar]);
    expect(rows.slice(1,2)).toEqual([tied]);
    expect(rows.at(-1)).toEqual(unknown);
    expect([unknown,similar,exact].sort((a,b)=>compareCafeRows(a,b,'serving',[{metric:'sugar',direction:'desc'}]))).toEqual([exact,similar,unknown]);
  });
  it('breaks ties by store count and keeps doubtful sugar and shared bottles out of comparison', () => {
    const small=drink('angelinus',{sugarG:0}), big=drink('mega',{sugarG:0}), unknownBrand=drink('zeta',{sugarG:0});
    const counts=new Map([['mega',4292],['angelinus',196]]);
    expect([small,unknownBrand,big].sort((a,b)=>compareCafeRows(a,b,'serving',[{metric:'sugar',direction:'asc'}],counts))).toEqual([big,small,unknownBrand]);
    expect([unknownBrand,big,small].sort((a,b)=>compareCafeRows(a,b,'serving',[{metric:'sugar',direction:'asc'}]))).toEqual([small,big,unknownBrand]);
    const doubt=drink('doubt',{sugarG:230,kcal:228,sugarDoubtful:true}), bottle=drink('bottle',{sugarG:1,caffeineMg:900,multiServing:true}), plain=drink('plain',{sugarG:12,caffeineMg:100});
    (['asc','desc'] as const).forEach(direction => expect([doubt,bottle,plain].sort((a,b)=>compareCafeRows(a,b,'serving',[{metric:'sugar',direction}])).at(0)).toEqual(plain));
    const result=cafeComparison([doubt,bottle,plain],'serving');
    expect(result.metrics.sugar.maxima).toEqual([plain]);
    expect(result.metrics.caffeine.maxima.map(row=>row.drinkKey)).toEqual(['plain']);
    expect(result.metrics.kcal.known).toBe(2);
  });
  it('recomputes recipe and basis extrema while keeping hidden unselected variants out', () => {
    const a=drink('a',{sugarG:5,cupVolumeMl:100}), large=drink('a-large',{sugarG:10,cupVolumeMl:500}), b=drink('b',{sugarG:6,cupVolumeMl:300});
    expect(cafeComparison([a,b],'serving').metrics.sugar.minima).toEqual([a]);
    expect(cafeComparison([a,b],'100ml').metrics.sugar.minima).toEqual([b]);
    expect(cafeComparison([large,b],'100ml').metrics.sugar.minima).toEqual([large,b]);
  });
  it('reports nondominated trade-offs and identical recipes together without scores; partial rows separate', () => {
    const a=drink('a',{sugarG:0,caffeineMg:10}), b=drink('b',{sugarG:10,caffeineMg:0}), tie=drink('tie',{sugarG:0,caffeineMg:10}), dominated=drink('d',{sugarG:11,caffeineMg:11}), unknown=drink('u',{sugarG:null});
    expect(cafeTradeoffGroups([a,b,tie,dominated,unknown],'serving',['sugar','caffeine'])).toEqual({groups:[[a,b,tie],[dominated]],incomplete:[unknown]});
  });
});

it('loads remaining brand pages only for grouped contracts and retains older partial APIs', async () => {
  const {vi}=await import('vitest');
  const group=(key:string)=>({brandSlug:key,brandName:key,menus:[{brandSlug:key,brandName:key,representative:drink(key),variants:[drink(key)]}]});
  const keys=Array.from({length:200},(_,index)=>`a-${index}`);
  const first={content:keys.map(key=>drink(key)),totalElements:201,page:0,size:200,brandGroups:keys.map(key=>group(key))};
  const load=vi.fn().mockResolvedValueOnce(first).mockResolvedValueOnce({...first,content:[drink('b')],brandGroups:[group('b')],page:1});
  const result=await loadCafeCatalogue({page:0,size:200,grouped:true},load);
  expect(load).toHaveBeenLastCalledWith({page:1,size:200,grouped:true});
  expect(result.brandGroups).toHaveLength(201);
  expect(result.brandGroups?.at(-1)?.brandSlug).toBe('b');
  const legacy=vi.fn().mockResolvedValue({...first,brandGroups:undefined});
  await loadCafeCatalogue({page:0,size:200,grouped:true},legacy);
  expect(legacy).toHaveBeenCalledTimes(1);
});

it('computes exact compact-recipe extrema beyond full-card payload caps', () => {
  const rows = Array.from({ length: 2006 }, (_, index) => drink(`recipe-${index}`, { sugarG: index === 2005 ? 0 : 10 }));
  const result = cafeComparison(rows, 'serving');
  expect(result.metrics.sugar.known).toBe(2006);
  expect(result.metrics.sugar.minima.map(row => row.drinkKey)).toEqual(['recipe-2005']);
});
