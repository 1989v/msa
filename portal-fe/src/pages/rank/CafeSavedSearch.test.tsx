import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, expect, it, vi } from 'vitest';
import type { CafeDrink } from '../../api/rankingApi';
import { fetchCafeDrink } from '../../api/rankingApi';
import CafeSaved from './CafeSaved';

const state = vi.hoisted(()=>({ saved: [] as string[], listeners: new Set<()=>void>() }));
vi.mock('../../api/rankingApi',()=>({fetchCafeDrink:vi.fn()}));
vi.mock('./cafeFavorites',async()=>{
  const {useSyncExternalStore}=await import('react');
  return {useCafeFavorites:()=>({saved:useSyncExternalStore(callback=>{state.listeners.add(callback);return()=>state.listeners.delete(callback);},()=>state.saved),toggle:(id:string)=>{state.saved=state.saved.filter(key=>key!==id);state.listeners.forEach(listener=>listener());}})};
});
vi.mock('./CafeCompactRows',()=>({default:({rows}:{rows:CafeDrink[]})=><div>{rows.map(row=><p key={row.drinkKey}>{row.menuName}</p>)}</div>}));
beforeEach(()=>{vi.clearAllMocks();state.saved=Array.from({length:25},(_,index)=>`saved-${index}`);vi.mocked(fetchCafeDrink).mockImplementation(async key=>({drinkKey:key,menuName:key,brandName:'Brand',drinkName:'Latte'} as CafeDrink));});
function setup(){render(<QueryClientProvider client={new QueryClient({defaultOptions:{queries:{retry:false}}})}><MemoryRouter><CafeSaved /></MemoryRouter></QueryClientProvider>);}

function search(value:string) { fireEvent.change(screen.getByRole('searchbox', {name:'찜한 음료 검색'}), {target:{value}}); }
it('searches all saved names and brands with trimmed case-insensitive input and clears no matches', async()=>{
  setup(); await screen.findByText('saved-0'); expect(fetchCafeDrink).toHaveBeenCalledTimes(12);
  search(' SAVED-24 '); await screen.findByText('saved-24'); expect(fetchCafeDrink).toHaveBeenCalledTimes(25);
  search('missing'); await screen.findByText('검색 결과가 없습니다');
  search(' LATTE '); await screen.findByText('saved-0');
  expect(screen.queryByText('검색 결과가 없습니다')).not.toBeInTheDocument();
  search(' BRAND '); expect(screen.getByText('saved-0')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button',{name:'다음'})); expect(screen.getByText('saved-12')).toBeInTheDocument();
  search('saved-24'); expect(screen.getByText('1 / 1 페이지')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button',{name:'검색 지우기'})); expect(screen.getByRole('searchbox')).toHaveValue('');
  expect(fetchCafeDrink).toHaveBeenCalledTimes(25);
});
it('loads search keys six at a time and never announces no matches while pending',async()=>{
  setup(); await screen.findByText('saved-0');
  let active=0; let peak=0;
  vi.mocked(fetchCafeDrink).mockImplementation(async key=>{
    active++; peak=Math.max(peak,active); await new Promise(resolve=>setTimeout(resolve,5)); active--;
    return {drinkKey:key,menuName:key,brandName:'Brand'} as CafeDrink;
  });
  search('saved-24'); expect(screen.queryByText('검색 결과가 없습니다')).not.toBeInTheDocument();
  await screen.findByText('saved-24'); expect(peak).toBeLessThanOrEqual(6);
});
it('keeps a 500-key search bounded while the first batch is pending',async()=>{
  state.saved=Array.from({length:500},(_,i)=>`saved-${i}`);
  setup(); await screen.findByText('saved-0');
  vi.mocked(fetchCafeDrink).mockImplementation(()=>new Promise(()=>{}));
  search('missing'); await waitFor(()=>expect(fetchCafeDrink).toHaveBeenCalledTimes(18));
  expect(screen.queryByText('검색 결과가 없습니다')).not.toBeInTheDocument();
  expect(screen.getByRole('status')).toHaveTextContent('불러오는 중');
});
it('preserves failed lookup retry/removal and clamps pages after removal',async()=>{
  vi.mocked(fetchCafeDrink).mockImplementation(async key=>{if(key==='saved-24')throw new Error('offline');return {drinkKey:key,menuName:key,brandName:'Brand'} as CafeDrink;});
  setup(); await screen.findByText('saved-0'); search('brand');
  await screen.findByRole('button',{name:'saved-24 다시 시도'});
  fireEvent.click(screen.getByRole('button',{name:'saved-24 다시 시도'}));
  await waitFor(()=>expect(vi.mocked(fetchCafeDrink).mock.calls.filter(([key])=>key==='saved-24')).toHaveLength(2));
  fireEvent.click(screen.getByRole('button',{name:'saved-24 찜 해제'})); expect(state.saved).not.toContain('saved-24');
  fireEvent.click(screen.getByRole('button',{name:'다음'})); expect(screen.getByText('2 / 2 페이지')).toBeInTheDocument();
  act(()=>{state.saved=state.saved.slice(0,12);state.listeners.forEach(listener=>listener());});
  await waitFor(()=>expect(screen.getByText('1 / 1 페이지')).toBeInTheDocument());
});
