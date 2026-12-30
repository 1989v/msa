import {cleanup,fireEvent,render,screen,within} from '@testing-library/react';
import {afterEach,expect,it,vi} from 'vitest';
import {sites} from '../catalogue';
import {guideSequences} from '../guideSequences';
import GuideSequence from '../GuideSequence';
import GuideVisitTips from '../GuideVisitTips';
import NearbyGuide from '../NearbyGuide';
import type {Attraction} from '../../../../api/placeApi';
afterEach(()=>{cleanup();localStorage.clear();});
const palace=sites.find(site=>site.id==='gyeongbokgung')!;
it('offers valid authored reading orders for exactly 52 multi-point sites',()=>{
 expect(sites.filter(site=>guideSequences(site).length>0)).toHaveLength(52);
 for(const site of sites)for(const sequence of guideSequences(site)){
  expect(sequence.pointIds.length).toBeGreaterThan(1);
  expect(new Set(sequence.pointIds).size).toBe(sequence.pointIds.length);
  expect(sequence.pointIds.every(id=>site.points.some(point=>point.id===id))).toBe(true);
 }
 const names=(id:string)=>{const site=sites.find(site=>site.id===id)!;return guideSequences(site)[0].pointIds.map(id=>site.points.find(point=>point.id===id)!.title);};
 expect(names('gyeongbokgung')).toEqual(['광화문','흥례문','근정문','근정전','사정전']);
 expect(names('tour-127642')).toEqual(['돈화문','진선문','인정문','인정전','선정전','희정당','대조전']);
 expect(names('tour-125555')).toEqual(['화서문','서북공심돈','북서포루','장안문','북동포루','화홍문']);
});
it('changes manual selection only after an explicit guide action',()=>{
 const select=vi.fn();
 const {rerender}=render(<GuideSequence site={palace} lang="ko" selected="" onSelect={select}/>);
 expect(select).not.toHaveBeenCalled();fireEvent.click(screen.getByRole('button',{name:'첫 해설 보기'}));
 expect(select).toHaveBeenCalledWith(palace.points.find(point=>point.title==='광화문')!.id);
 rerender(<GuideSequence site={palace} lang="ko" selected={select.mock.calls[0][0]} onSelect={select}/>);
 fireEvent.click(screen.getByRole('button',{name:'다음 해설'}));
 expect(select).toHaveBeenLastCalledWith(palace.points.find(point=>point.title==='흥례문')!.id);
 fireEvent.change(screen.getByRole('combobox',{name:'해설 묶음'}),{target:{value:'garden'}});expect(select).toHaveBeenCalledTimes(2);
});
it('shares only manually marked point IDs with nearby guidance',()=>{
 const first=palace.points[0];
 render(<><GuideSequence site={palace} lang="en" selected={first.id} onSelect={()=>{}}/><NearbyGuide site={palace} fix={null} locationActive={false} en selected={first.id} onSelect={()=>{}}/></>);
 const sequence=screen.getByRole('region',{name:'Suggested guide order'});
 fireEvent.click(within(sequence).getByRole('button',{name:/Mark visited/}));
 expect(screen.getAllByRole('button',{name:/Undo visit/})).toHaveLength(2);
 expect(localStorage.getItem('tour-guide-visited:gyeongbokgung')).toBe(JSON.stringify([first.id]));
 fireEvent.click(within(sequence).getByRole('button',{name:/Undo visit/}));expect(localStorage.getItem('tour-guide-visited:gyeongbokgung')).toBe('[]');
});
it.each([['en','Open first guide'],['ja','最初の解説を開く'],['zh-CN','打开首个解说']] as const)('localizes actions in %s',(lang,label)=>{
 render(<GuideSequence site={palace} lang={lang} selected="" onSelect={()=>{}}/>);expect(screen.getByRole('button',{name:label})).toBeInTheDocument();
});
it('has no artificial route for single-point or empty sites',()=>{
 for(const site of sites.filter(site=>site.points.length<2))expect(guideSequences(site)).toEqual([]);
});
it('shows supplied official visit facts without inventing missing fees',()=>{
 const facts={useTime:'09:00–18:00<br>Last admission 17:00',restDate:'Tuesday',useFee:null,parking:null} as Attraction;
 const {rerender}=render(<GuideVisitTips attraction={facts} lang="en"/>);
 expect(screen.getByText(/Last admission 17:00/)).toBeInTheDocument();expect(screen.queryByText('Fees')).not.toBeInTheDocument();expect(screen.getByText('Tuesday')).toBeInTheDocument();
 rerender(<GuideVisitTips lang="en"/>);expect(screen.queryByText('Before you visit')).not.toBeInTheDocument();
});
