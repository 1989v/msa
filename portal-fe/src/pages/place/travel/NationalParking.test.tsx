import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { afterEach, expect, it, vi } from 'vitest';
import NationalParking from './NationalParking';
afterEach(()=>{cleanup();vi.unstubAllGlobals();});
it('fetches only on demand and shows only two nearby records with source and honest distances',async()=>{
  const row = (id:string,lat:number)=>[id,lat,127,'공영주차장'+id,'서울','','유료','30','1000','','','','','','','','','','2026-12-01','서울시'];
  const fetch = vi.fn().mockImplementation((url:string)=>Promise.resolve({ok:true,json:async()=>url.includes('manifest') ? {parkingShards:['370-1270']} : [row('1',37.0001),row('2',37.0002),row('3',37.0003),row('far',38)]}));vi.stubGlobal('fetch',fetch);
  render(<QueryClientProvider client={new QueryClient()}><NationalParking lang="ja" lat={37} lon={127}/></QueryClientProvider>);
  expect(fetch).not.toHaveBeenCalled();
  const details = screen.getByText('近くの公共駐車場').closest('details')!; details.open=true; fireEvent(details,new Event('toggle'));
  expect(await screen.findByText('공영주차장1')).toBeInTheDocument();
  expect(screen.getByText('공영주차장2')).toBeInTheDocument();
  expect(screen.queryByText('공영주차장3')).toBeNull();
  expect(screen.getByText(/空き状況は未確認/)).toBeInTheDocument();
  expect(screen.getByRole('link')).toHaveAttribute('href','https://www.data.go.kr/data/15012896/standard.do');
  expect(fetch).toHaveBeenCalledTimes(2);
});
