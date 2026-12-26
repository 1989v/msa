import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import DataSourcesPage from './DataSourcesPage';
import { DATA_SOURCES, DATA_SOURCE_NOTICES } from '../seo/dataSources.mjs';
import { PORTAL_PAGES, portalUrl } from '../seo/copy.mjs';
import { useSeo } from '../seo/useSeo';

vi.mock('../components/GNB', () => ({ default: () => null }));
vi.mock('../components/Footer', () => ({ default: () => null }));
vi.mock('../hooks/useHeritageSurface', () => ({ useHeritageSurface: () => undefined }));
vi.mock('../hooks/useReveal', () => ({ useReveal: () => undefined }));
vi.mock('../seo/useSeo', () => ({ useSeo: vi.fn() }));

afterEach(cleanup);

const originalNames = DATA_SOURCES.map((row) => row.data);
const input = () => screen.getByRole('searchbox', { name: '출처·라이선스 검색' });
const rows = () => within(screen.getByRole('table', { name: '데이터 출처 목록' })).getAllByRole('row').slice(1);
const rowNames = () => rows().map((row) => within(row).getAllByRole('cell')[0].firstChild?.textContent);
const search = (value: string) => fireEvent.change(input(), { target: { value } });

describe('DataSourcesFinder', () => {
  it('starts with every original data, source, licence and note in order and preserves SEO', () => {
    render(<DataSourcesPage />);

    expect(rows().map((row) => within(row).getAllByRole('cell').map((cell) => cell.textContent)))
      .toEqual(DATA_SOURCES.map((row) => [row.data, row.source, row.license, row.note]));
    expect(screen.getByRole('status')).toHaveTextContent(`전체 ${DATA_SOURCES.length}개 출처를 표시합니다.`);
    expect(screen.getByRole('button', { name: '검색어 지우기' })).toBeDisabled();
    expect(vi.mocked(useSeo)).toHaveBeenLastCalledWith({
      title: PORTAL_PAGES['/data-sources'].title,
      description: PORTAL_PAGES['/data-sources'].description,
      canonical: portalUrl('/data-sources'),
    });
  });

  it('combines whitespace-separated terms across data, source and note without hiding other rows', () => {
    render(<DataSourcesPage />);

    search('  TOURAPI\t제3유형  숙박  ');

    expect(rowNames()).toEqual(['숙박', ...originalNames.filter((name) => name !== '숙박')]);
    expect(within(rows()[0]).getByText('검색 일치')).toBeVisible();
    expect(screen.getAllByText('검색 일치')).toHaveLength(1);
    expect(screen.getByRole('status')).toHaveTextContent('일치하는 출처 1개를 먼저 표시합니다.');
    expect(screen.getByRole('status')).toHaveTextContent(`전체 ${DATA_SOURCES.length}개 출처를 모두 볼 수 있습니다.`);
  });

  it.each([
    ['gEoNaMeS cC bY', '세계 지명 계층', 'CC BY 4.0'],
    ['15073861 확정 전', '대기 실시간 측정', '공공누리 제3유형(출처표시 · 변경금지)'],
    ['관광지 DETAILpetTOUR2', '관광지 반려동물 동반', '공공누리 (출처표시)'],
  ])('finds named sources, IDs and licences for %s', (query, name, licence) => {
    render(<DataSourcesPage />);

    search(query);

    expect(rowNames()[0]).toBe(name);
    expect(within(rows()[0]).getByText(licence, { exact: true })).toBeVisible();
    expect(rows()).toHaveLength(DATA_SOURCES.length);
    expect(screen.getAllByText('검색 일치')).toHaveLength(1);
  });

  it('keeps the original order within both matching and remaining rows', () => {
    render(<DataSourcesPage />);
    const matchingNames = ['축제·공연·행사', '숙박', '여행코스', '대기 실시간 측정'];

    search('변경금지');

    expect(rowNames()).toEqual([...matchingNames, ...originalNames.filter((name) => !matchingNames.includes(name))]);
    expect(screen.getAllByText('검색 일치')).toHaveLength(4);
    expect(screen.getByRole('status')).toHaveTextContent('일치하는 출처 4개를 먼저 표시합니다.');
  });

  it('reports no match for terms that do not coexist and keeps every row, notice and attribution link visible', () => {
    render(<DataSourcesPage />);

    for (const query of ['GeoNames CC BY', 'GeoNames Google', '없는출처123']) {
      search(query);

      expect(rows()).toHaveLength(DATA_SOURCES.length);
      for (const source of DATA_SOURCES) {
        const row = rows().find((element) => within(element).getAllByRole('cell')[0].firstChild?.textContent === source.data);
        expect(row).toBeVisible();
        const cells = within(row!).getAllByRole('cell');
        expect(cells.slice(1).map((cell) => cell.textContent)).toEqual([source.source, source.license, source.note]);
      }
      for (const notice of DATA_SOURCE_NOTICES) {
        expect(screen.getByText(notice.text, { exact: true })).toBeVisible();
        if (notice.href && notice.label) {
          const link = screen.getByRole('link', { name: notice.label });
          expect(link).toBeVisible();
          expect(link).toHaveAttribute('href', notice.href);
          expect(link).toHaveAttribute('target', '_blank');
          expect(link).toHaveAttribute('rel', 'noopener noreferrer');
        }
      }
      expect(screen.getByRole('link', { name: '사이트 소개' })).toHaveAttribute('href', '/about');
      expect(screen.getByRole('link', { name: '연락처' })).toHaveAttribute('href', '/contact');
      if (query !== 'GeoNames CC BY') {
        expect(screen.getByRole('status')).toHaveTextContent('일치하는 출처가 없습니다.');
        expect(rowNames()).toEqual(originalNames);
        expect(screen.queryByText('검색 일치')).not.toBeInTheDocument();
      }
    }
  });

  it('clears the query, restores original order and returns focus to the search field', () => {
    render(<DataSourcesPage />);
    search('GeoNames');

    fireEvent.click(screen.getByRole('button', { name: '검색어 지우기' }));

    expect(input()).toHaveValue('');
    expect(input()).toHaveFocus();
    expect(rowNames()).toEqual(originalNames);
    expect(screen.queryByText('검색 일치')).not.toBeInTheDocument();
    expect(screen.getByRole('status')).toHaveTextContent(`전체 ${DATA_SOURCES.length}개 출처를 표시합니다.`);

    search(' \t ');
    expect(rowNames()).toEqual(originalNames);
    expect(screen.queryByText('검색 일치')).not.toBeInTheDocument();
    expect(screen.getByRole('status')).toHaveTextContent(`전체 ${DATA_SOURCES.length}개 출처를 표시합니다.`);
  });
});
