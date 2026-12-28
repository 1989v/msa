import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import TourDirectory from '../TourEntry';
import { matchingSite, sites } from '../catalogue';
vi.mock('../TourViewer', () => ({ default: ({ site, onClose }: { site: { title: string }; onClose: () => void }) => <div role="dialog" aria-label={site.title}><button onClick={onClose}>Close map</button></div> }));
afterEach(() => { cleanup(); window.history.replaceState(null, '', '/'); });
describe('tour entry and identity', () => {
  it('requires valid nearby coordinates even for a known content id', () => {
    const site = sites[0];
    expect(matchingSite({ contentId: site.contentIds[0], title: site.title, titleLocal: null, latitude: site.lat, longitude: site.lon })?.id).toBe(site.id);
    expect(matchingSite({ contentId: site.contentIds[0], title: site.title, titleLocal: null, latitude: 0, longitude: 0 })).toBeUndefined();
    expect(matchingSite({ contentId: '', title: 'Unrelated business', titleLocal: null, latitude: site.lat, longitude: site.lon })).toBeUndefined();
  });
  it('opens exactly one modal from a direct URL and removes only the tour parameter on close', async () => {
    window.history.replaceState(null, '', `/?lang=en&tour3d=${sites[0].id}`);
    render(<TourDirectory lang="en" />);
    expect(await screen.findAllByRole('dialog')).toHaveLength(1);
    fireEvent.click(screen.getByText('Close map'));
    expect(screen.queryByRole('dialog')).toBeNull();
    expect(window.location.search).toBe('?lang=en');
  });
  it('responds to browser back navigation without reopening or changing URL', async () => {
    render(<TourDirectory lang="ko" />);
    fireEvent.click(screen.getByRole('button', { name: sites[0].title }));
    expect(await screen.findAllByRole('dialog')).toHaveLength(1);
    window.history.replaceState(null, '', '/');
    fireEvent(window, new PopStateEvent('popstate'));
    expect(screen.queryByRole('dialog')).toBeNull();
  });
});
