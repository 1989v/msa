import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, expect, it } from 'vitest';
import { isJejuContext, JejuRegionDiorama } from '../JejuDiorama';
afterEach(cleanup);
it('recognizes only explicit Jeju administrative or place-name context',()=>{
  for(const value of [{sidoCode:'50'},{sigunguCode:'50110'},{sigunguCode:'50130'},{keyword:'제주 여행'},{keyword:'서귀포'},{keyword:'Jeju island'}])expect(isJejuContext(value)).toBe(true);
  for(const value of [{sidoCode:'47'},{keyword:'서울 제주식당'},{keyword:'경주'},{keyword:'제주식당'}]){
    expect(isJejuContext(value)).toBe(false);
  }
});
it.each(['ko','en'] as const)('keeps the regional link lightweight and explicit (%s)',(lang)=>{
 const {container}=render(<JejuRegionDiorama lang={lang}/>);expect(screen.getByRole('link')).toHaveAttribute('href','/dioramas/jeju/index.html');expect(container.querySelector('iframe,script,img')).toBeNull();
});

it('honors administrative overrides, area39, automatic selection and stale geographic keywords',()=>{
 expect(isJejuContext({areaCode:'39'})).toBe(true);expect(isJejuContext({areaCode:'39',sidoCode:'47'})).toBe(false);
 expect(isJejuContext({sidoCode:'50',autoRegion:true})).toBe(false);expect(isJejuContext({sidoCode:'50',autoRegion:false})).toBe(true);
 expect(isJejuContext({keyword:'제주',geo:{lat:33.5,lng:126.5}})).toBe(true);expect(isJejuContext({keyword:'제주',geo:{lat:35.856,lng:129.225}})).toBe(false);
});
