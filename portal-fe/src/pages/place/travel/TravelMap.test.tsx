import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import TravelMap from './TravelMap';
const trusted = vi.hoisted(() => ({ value: false }));
vi.mock('../maps/mapActivation', () => ({ isTrustedMapActivation: () => trusted.value }));
const mount = vi.hoisted(() => vi.fn());
vi.mock('../placeMap', () => ({ mountPlaceMap: mount }));
afterEach(() => { cleanup(); trusted.value = false; vi.clearAllMocks(); });
it.each([['ja', '地図で探索'], ['zh-CN', '在地图上探索']] as const)('renders a localized %s preview without loading an interactive SDK', (lang, label) => {
 render(<TravelMap lang={lang} title="Palace" lat={37.58} lon={126.98} />);
 expect(screen.getByRole('button', { name: label })).toBeInTheDocument();
 expect(screen.getByRole('link', { name: '© OpenStreetMap contributors' })).toHaveAttribute('href', 'https://www.openstreetmap.org/copyright');
 expect(mount).not.toHaveBeenCalled();
 fireEvent.click(screen.getByRole('button', { name: label }));
 expect(mount).not.toHaveBeenCalled(); // Scripted events never authorize map usage.
});

it('activates once after explicit trusted intent, adds a named pin and removes it on cleanup', async () => {
 trusted.value = true;
 const remove = vi.fn(), dispose = vi.fn(), addPin = vi.fn(() => ({ remove }));
 mount.mockImplementationOnce((_host: HTMLElement, options: { onReady: (map: unknown) => void }) => { options.onReady({ addPin }); return dispose; });
 const { unmount } = render(<TravelMap lang="ja" title="Palace" lat={37.58} lon={126.98} />);
 fireEvent.click(screen.getByRole('button', { name: '地図で探索' }));
 await waitFor(() => expect(mount).toHaveBeenCalledTimes(1));
 expect(addPin).toHaveBeenCalledWith(expect.objectContaining({ title: 'Palace', position: { lat: 37.58, lng: 126.98 } }));
 unmount(); expect(remove).toHaveBeenCalledOnce(); expect(dispose).toHaveBeenCalledOnce();
});
