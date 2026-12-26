import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, expect, it, vi } from 'vitest';
import ConceptFinder from '../ConceptFinder';
import type { DrillData } from '../TechDrillPage';
afterEach(cleanup);
const concept = (name: string, description = '') => ({ name, description, kind: 'concept' });
function fixture() {
  const data: DrillData = { root: 'root', updated: '', sourceHash: '', gitSha: '', diagrams: {}, concepts: {
    root: concept('검색 시스템'), description: concept('문서 저장', 'Redis 캐시 설명'), contains: concept('분산 Redis 관리'), prefix: concept('Redis 캐시'), exact: concept('Redis'), parent: concept('저장 계층'), unreachable: concept('Redis 비공개'),
  } };
  const paths = new Map(Object.keys(data.concepts).filter((id) => id !== 'unreachable').map((id) => [id, id === 'root' ? [] : [{ owner: 'root', id }]]));
  paths.set('exact', [{ owner: 'root', id: 'parent' }, { owner: 'parent', id: 'exact' }]);
  return { data, paths };
}
it('ranks normalized names before descriptions, reports reachable count and excludes unreachable concepts', () => {
  const onSelect = vi.fn();
  render(<ConceptFinder {...fixture()} onSelect={onSelect} />);
  expect(screen.getByRole('status')).toHaveTextContent('개념 5개');
  fireEvent.change(screen.getByRole('searchbox'), { target: { value: '  REDIS  ' } });
  const results = within(screen.getByRole('list')).getAllByRole('button');
  expect(results.map((button) => button.querySelector('strong')?.textContent)).toEqual(['Redis', 'Redis 캐시', '분산 Redis 관리', '문서 저장']);
  expect(results[0]).toHaveTextContent('검색 시스템 › 저장 계층');
  fireEvent.click(results[0]);
  expect(onSelect).toHaveBeenCalledWith('exact');
});
it('matches words across name and description and clears empty results with focus', async () => {
  const user = userEvent.setup();
  render(<ConceptFinder {...fixture()} onSelect={vi.fn()} />);
  const input = screen.getByRole('searchbox', { name: '이 분야의 개념 이름이나 설명 검색' });
  fireEvent.change(input, { target: { value: '문서 캐시' } });
  expect(screen.getByRole('button', { name: /문서 저장/ })).toBeInTheDocument();
  fireEvent.change(input, { target: { value: '없는 단어' } });
  expect(screen.getByRole('status')).toHaveTextContent('검색 결과가 없습니다.');
  await user.click(screen.getByRole('button', { name: '검색어 지우기' }));
  expect(input).toHaveValue('');
  expect(input).toHaveFocus();
  expect(screen.queryByRole('list')).not.toBeInTheDocument();
});
it('bounds results and reaches every match with keyboard actions', async () => {
  const props = fixture();
  for (let n = 0; n < 18; n++) {
    props.data.concepts[`extra-${n}`] = concept(`항목 ${String(n).padStart(2, '0')}`);
    props.paths.set(`extra-${n}`, [{ owner: 'root', id: `extra-${n}` }]);
  }
  const onSelect = vi.fn(); const user = userEvent.setup();
  render(<ConceptFinder {...props} onSelect={onSelect} />);
  fireEvent.change(screen.getByRole('searchbox'), { target: { value: '항목' } });
  const list = screen.getByRole('list');
  expect(within(list).getAllByRole('button')).toHaveLength(8);
  await user.click(screen.getByRole('button', { name: '검색 결과 더 보기' }));
  expect(within(list).getAllByRole('button')).toHaveLength(16);
  await user.keyboard('{Enter}');
  expect(within(list).getAllByRole('button')).toHaveLength(18);
  expect(screen.queryByRole('button', { name: '검색 결과 더 보기' })).not.toBeInTheDocument();
  within(list).getAllByRole('button').at(-1)!.focus();
  await user.keyboard('{Enter}');
  expect(onSelect).toHaveBeenCalledWith('extra-17');
  fireEvent.change(screen.getByRole('searchbox'), { target: { value: '항목 0' } });
  expect(within(screen.getByRole('list')).getAllByRole('button')).toHaveLength(8);
});
