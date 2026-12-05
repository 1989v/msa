import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, expect, it, vi } from 'vitest';
import type { CafeDrink } from '../../../api/rankingApi';
import { fetchCafeDrink } from '../../../api/rankingApi';
import CafeSaved from '../CafeSaved';

const state = vi.hoisted(()=>({ saved: [] as string[], listeners: new Set<()=>void>() }));
vi.mock('../../../api/rankingApi',()=>({fetchCafeDrink:vi.fn()}));
vi.mock('../cafeFavorites',async()=>{
  const {useSyncExternalStore}=await import('react');
  return {useCafeFavorites:()=>({saved:useSyncExternalStore(callback=>{state.listeners.add(callback);return()=>state.listeners.delete(callback);},()=>state.saved),toggle:(id:string)=>{state.saved=state.saved.filter(key=>key!==id);state.listeners.forEach(listener=>listener());}})};
});
vi.mock('../CafeCompactRows',()=>({default:({rows}:{rows:CafeDrink[]})=><div>{rows.map(row=><p key={row.drinkKey}>{row.menuName}</p>)}</div>}));
beforeEach(()=>{vi.clearAllMocks();state.saved=Array.from({length:25},(_,index)=>`saved-${index}`);vi.mocked(fetchCafeDrink).mockImplementation(async key=>({drinkKey:key,menuName:key} as CafeDrink));});
function setup(){render(<QueryClientProvider client={new QueryClient({defaultOptions:{queries:{retry:false}}})}><MemoryRouter><CafeSaved /></MemoryRouter></QueryClientProvider>);}
it('requests only the visible twelve saved recipes and pages through stable keys',async()=>{
  setup();await screen.findByText('saved-0');
  expect(fetchCafeDrink).toHaveBeenCalledTimes(12);
  expect(screen.queryByText('saved-12')).toBeNull();
  fireEvent.click(screen.getByRole('button',{name:'다음'}));await screen.findByText('saved-12');
  expect(fetchCafeDrink).toHaveBeenCalledTimes(24);
  expect(screen.queryByText('saved-0')).toBeNull();
});
it('allows retry and local removal of an unreachable recipe and adjusts the last page',async()=>{
  vi.mocked(fetchCafeDrink).mockImplementation(async key=>{if(key==='saved-24')throw new Error('deleted');return {drinkKey:key,menuName:key} as CafeDrink;});
  setup();await screen.findByText('saved-0');
  fireEvent.click(screen.getByRole('button',{name:'다음'}));await screen.findByText('saved-12');
  fireEvent.click(screen.getByRole('button',{name:'다음'}));await screen.findByRole('button',{name:'saved-24 찜 해제'});
  const calls=vi.mocked(fetchCafeDrink).mock.calls.length;
  fireEvent.click(screen.getByRole('button',{name:'saved-24 다시 시도'}));await waitFor(()=>expect(fetchCafeDrink).toHaveBeenCalledTimes(calls+1));
  fireEvent.click(screen.getByRole('button',{name:'saved-24 찜 해제'}));await screen.findByText('saved-12');
  expect(state.saved).not.toContain('saved-24');
  expect(screen.getByText('2 / 2 페이지')).toBeInTheDocument();
  expect(screen.getByRole('button',{name:'다음'})).toBeDisabled();
  act(()=>{state.saved=[];state.listeners.forEach(listener=>listener());});
  expect(screen.getByText(/비교 카드의/)).toBeInTheDocument();
});

it('cancels pending lookups when their saved page is no longer visible',async()=>{
  vi.mocked(fetchCafeDrink).mockImplementation(()=>new Promise(()=>{}));
  setup();
  await waitFor(()=>expect(fetchCafeDrink).toHaveBeenCalledTimes(12));
  const signals=vi.mocked(fetchCafeDrink).mock.calls.map(call=>call[1]!);
  fireEvent.click(screen.getByRole('button',{name:'다음'}));
  await waitFor(()=>expect(fetchCafeDrink).toHaveBeenCalledTimes(24));
  expect(signals.every(signal=>signal.aborted)).toBe(true);
});
