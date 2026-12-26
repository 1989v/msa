import { fireEvent, render, screen } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import NearbyExplore from '../NearbyExplore';
import type { ExploreItem } from '../exploreItems';
const media = vi.hoisted(() => ({ wide: false }));
vi.mock('../useMediaQuery', () => ({ useMediaQuery: () => media.wide }));
vi.mock('../../../analytics/TrackedLink', () => ({ default: ({ children, to }: { children: React.ReactNode; to: string }) => <a href={to}>{children}</a> }));
vi.mock('../googleMaps', () => ({ loadGoogleMaps: vi.fn() }));
function items(count = 25): ExploreItem[] {
  return Array.from({ length: count }, (_, index) => ({
    id: String(index), title: `장소 ${index + 1}`, kind: index < 17 ? 'sight' : 'stay',
    sameCategory: false, latitude: null, longitude: null, distanceMeters: index * 100,
    imageUrl: null, category: null, source: null, sectionId: 'NEARBY_ATTRACTIONS',
    sectionIndex: 0, itemIndex: index, number: index + 1,
  }));
}
const props = { items: items(), center: null, centerTitle: '기준 장소', showMap: false, lang: 'ko' as const, viewId: 'view', screenRef: 'ref' };
beforeEach(() => { media.wide = false; });
describe('NearbyExplore results', () => {
  it('shows eight mobile rows and announces the visible count', () => {
    render(<NearbyExplore {...props} />);
    expect(screen.getAllByRole('link')).toHaveLength(8);
    expect(screen.getByRole('status')).toHaveTextContent('주변 25곳 중 8곳 표시');
    expect(screen.getByRole('button', { name: '전체 25' })).toHaveAttribute('aria-controls', screen.getByRole('list').id);
  });
  it('adds eight at a time and focuses the first new place, including the final batch', () => {
    render(<NearbyExplore {...props} />);
    fireEvent.click(screen.getByRole('button', { name: '주변 장소 8곳 더 보기' }));
    expect(screen.getAllByRole('link')).toHaveLength(16);
    expect(screen.getAllByRole('link')[8]).toHaveFocus();
    fireEvent.click(screen.getByRole('button', { name: '주변 장소 8곳 더 보기' }));
    expect(screen.getAllByRole('link')).toHaveLength(24);
    fireEvent.click(screen.getByRole('button', { name: '주변 장소 1곳 더 보기' }));
    expect(screen.getAllByRole('link')).toHaveLength(25);
    expect(screen.getAllByRole('link')[24]).toHaveFocus();
    expect(screen.queryByRole('button', { name: /더 보기/ })).not.toBeInTheDocument();
  });
  it('resets the mobile limit when switching category', () => {
    render(<NearbyExplore {...props} />);
    fireEvent.click(screen.getByRole('button', { name: '주변 장소 8곳 더 보기' }));
    fireEvent.click(screen.getByRole('button', { name: '숙소 8' }));
    expect(screen.getAllByRole('link')).toHaveLength(8);
    expect(screen.getByRole('button', { name: '숙소 8' })).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByRole('status')).toHaveTextContent('주변 8곳 중 8곳 표시');
    fireEvent.click(screen.getByRole('button', { name: '전체 25' }));
    expect(screen.getAllByRole('link')).toHaveLength(8);
  });
  it('falls back to all when refreshed data omits the selected category', () => {
    const { rerender } = render(<NearbyExplore {...props} />);
    fireEvent.click(screen.getByRole('button', { name: '숙소 8' }));
    rerender(<NearbyExplore {...props} items={items(4)} />);
    expect(screen.getAllByRole('link')).toHaveLength(4);
    expect(screen.getByRole('button', { name: '전체 4' })).toHaveAttribute('aria-pressed', 'true');
  });
  it('shows all rows on wide screens with English counts', () => {
    media.wide = true;
    render(<NearbyExplore {...props} lang="en" />);
    expect(screen.getAllByRole('link')).toHaveLength(25);
    expect(screen.getByRole('status')).toHaveTextContent('Showing 25 of 25 nearby places');
    expect(screen.queryByRole('button', { name: /Show.*more/ })).not.toBeInTheDocument();
  });
});
