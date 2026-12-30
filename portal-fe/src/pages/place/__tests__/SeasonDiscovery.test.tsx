import {cleanup,fireEvent,render,screen} from '@testing-library/react';
import {afterEach,expect,it,vi} from 'vitest';
import {matchRoutes} from 'react-router-dom';
import appSource from '../../../App.tsx?raw';
import SeasonDiscovery,{seasonalPicks,seasonPickPath} from '../SeasonDiscovery';
import picks from '../seasonPicks.json';
import centers from '../../../data/placeCenters.json';
import sites from '../tour3d/sites.json';
afterEach(cleanup);
it('resolves all reviewed destinations through actual application route patterns',()=>{
 const routes=[...appSource.matchAll(/<Route path="([^"]+)" element=\{placeRoute\(<(AttractionPage|TravelPage)/g)].map(match=>({path:match[1],handle:{page:match[2]}}));
 expect(routes.length).toBeGreaterThan(4);
 for(const pick of picks)for(const lang of ['ko','en','ja','zh-CN'] as const){
  const route=matchRoutes(routes,seasonPickPath(pick,lang))?.[0];expect(route).toBeDefined();
  if(route!.route.handle!.page==='AttractionPage'){
   expect(route!.params.id).toMatch(/^\d+$/);expect(centers.some(center=>center.ids.includes(route!.params.id!))).toBe(true);
  }else expect(sites.some(site=>site.id===route!.params.id)).toBe(true);
 }
});
it('covers all reviewed regions including provider-combined region 12',()=>{
 expect(new Set(picks.map(pick=>pick.region))).toEqual(new Set(sites.map(site=>site.sidoCode)));
 expect(seasonalPicks('indoor','12').some(pick=>pick.region==='29')).toBe(true);
 expect(seasonalPicks('autumn','12').some(pick=>pick.region==='46')).toBe(true);
 for(const pick of picks)for(const lang of ['ko','en','ja','zh-CN'] as const){expect(pick.titles[lang]).toBeTruthy();expect(pick.reasons[lang]).toBeTruthy();}
});
it('preserves entered search and visitor conditions while broadening only suggestions',()=>{
 const filter=vi.fn();
 render(<><input aria-label="existing search" defaultValue="경복궁"/><SeasonDiscovery lang="ko" region="26" free onFree={filter}/></>);
 fireEvent.click(screen.getAllByLabelText('계절·상황으로 둘러보기').find(element=>element.tagName==='SUMMARY')!);fireEvent.click(screen.getByRole('button',{name:'가을'}));
 expect(screen.getByText(/선택한 시·도에 준비된 추천이 없습니다/)).toBeInTheDocument();
 fireEvent.click(screen.getByRole('checkbox',{name:'다른 지역 추천도 보기'}));expect(screen.getByRole('link',{name:'하늘공원'})).toBeInTheDocument();
 expect(screen.getByRole('textbox',{name:'existing search'})).toHaveValue('경복궁');expect(filter).not.toHaveBeenCalled();
 fireEvent.click(screen.getByRole('button',{name:'비용 아끼기'}));fireEvent.click(screen.getByRole('button',{name:'입장 무료 조건 끄기'}));expect(filter).toHaveBeenCalledOnce();
});
it.each([['en','Explore by season or occasion'],['ja','季節・シーンで探す'],['zh-CN','按季节与场景探索']] as const)('localizes recommendations in %s',(lang,title)=>{
 render(<SeasonDiscovery lang={lang}/>);fireEvent.click(screen.getAllByLabelText(title).find(element=>element.tagName==='SUMMARY')!);expect(screen.getByRole('group',{name:title})).toBeInTheDocument();
});
