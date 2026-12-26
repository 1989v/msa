import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import TechDrillPage, { type DrillData } from '../TechDrillPage';
import { DRILL_PAGES } from '../drillPages.mjs';
vi.mock('../../../hooks/useHeritageSurface', () => ({ useHeritageSurface: () => undefined }));
vi.mock('../../../seo/useSeo', () => ({ useSeo: () => undefined }));
vi.mock('../../../components/GNB', () => ({ default: () => null }));
const data: DrillData = {
  root: 'root', updated: '2026-12-26', sourceHash: 'fixture', gitSha: 'dev',
  concepts: Object.fromEntries([['root', '검색 분야'], ['parent', '색인'], ['leaf', '역색인'], ['sibling', '문서 저장']].map(([id, name]) => [id, { name, kind: 'concept', description: `${name} 설명` }])),
  diagrams: { root: { nodes: [{ id: 'parent' }], edges: [], related: [] }, parent: { nodes: [], edges: [], related: ['leaf', 'sibling'] } },
};
const detail = (name: string) => screen.getByRole('region', { name: `${name} 상세` });
const start = () => render(<TechDrillPage page={DRILL_PAGES[0]} data={data} />);
const searchLeaf = () => {
  fireEvent.change(screen.getByRole('searchbox'), { target: { value: '역색인' } });
  fireEvent.click(within(screen.getByRole('list', { name: '개념 검색 결과' })).getByRole('button'));
};
afterEach(() => { cleanup(); window.history.replaceState(null, '', '/tech/search'); vi.restoreAllMocks(); });
it('검색 결과에서 전체 경로를 열고 상세에 초점을 옮기며 해시를 남긴다', () => {
  const scroll = vi.fn();
  Object.defineProperty(HTMLElement.prototype, 'scrollIntoView', { configurable: true, value: scroll });
  start(); searchLeaf();
  expect(detail('색인')).toBeInTheDocument();
  expect(detail('역색인')).toHaveFocus();
  expect(window.location.hash).toBe('#leaf');
  expect(scroll).toHaveBeenCalled();
  searchLeaf(); expect(detail('역색인')).toHaveFocus();
});
it('상위 개념과 전체 개념으로 돌아가면 하위 상세를 접고 목적지에 초점을 옮긴다', () => {
  start(); searchLeaf();
  const trail = within(detail('역색인')).getByRole('navigation', { name: '역색인 개념 경로' });
  expect(within(trail).getByText('역색인')).toHaveAttribute('aria-current', 'location');
  fireEvent.click(within(trail).getByRole('button', { name: '색인' }));
  expect(screen.queryByRole('region', { name: '역색인 상세' })).not.toBeInTheDocument();
  expect(detail('색인')).toHaveFocus(); expect(window.location.hash).toBe('#parent');
  fireEvent.click(within(detail('색인')).getByRole('button', { name: '전체 개념' }));
  expect(screen.queryByRole('region', { name: '색인 상세' })).not.toBeInTheDocument();
  expect(screen.getByRole('heading', { name: '검색 분야', level: 2 })).toHaveFocus();
  expect(window.location.hash).toBe('');
});
it('접힌 같은 분류 목록을 펼쳐 이동하면 상위 경로를 유지하며 새 상세에 초점을 옮긴다', () => {
  start(); searchLeaf();
  const siblings = detail('역색인').querySelector('details')!;
  expect(siblings).not.toHaveAttribute('open');
  siblings.open = true;
  fireEvent.click(within(siblings).getByRole('button', { name: '문서 저장' }));
  expect(detail('색인')).toBeInTheDocument(); expect(detail('문서 저장')).toHaveFocus();
  expect(screen.queryByRole('region', { name: '역색인 상세' })).not.toBeInTheDocument();
  expect(window.location.hash).toBe('#sibling');
});
it('해시 경로 복원과 기존 노드 재선택으로 접기를 유지한다', () => {
  window.history.replaceState(null, '', '/tech/search#leaf'); start();
  expect(detail('역색인')).toBeInTheDocument();
  fireEvent.click(within(screen.getByRole('group', { name: '검색 분야 다이어그램' })).getByRole('button', { name: /^색인,/ }));
  expect(screen.queryByRole('region', { name: '색인 상세' })).not.toBeInTheDocument(); expect(window.location.hash).toBe('');
});
