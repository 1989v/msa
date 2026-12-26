import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import DispenserStage from '../DispenserStage';
const device = vi.hoisted(() => ({ spinTo: vi.fn(), currentIndex: vi.fn(() => 0) }));
vi.mock('../useDispenser', () => ({ useDispenser: () => ({ hostRef: { current: null }, apiRef: { current: device } }) }));
const items = ['a', 'b', 'c'];
const base = { items, render: (item: string) => item, label: 'Draw', caption: ['', ''] as [string, string], pickLabel: 'Pick' };
const button = () => screen.getByRole('button', { name: 'Pick' });
async function draw() { fireEvent.click(button()); await act(async () => undefined); }
describe('DispenserStage draws', () => {
  beforeEach(() => {
    vi.useFakeTimers(); device.spinTo.mockReset().mockImplementation((index: number) => Promise.resolve(items[index])); device.currentIndex.mockReturnValue(0);
  });
  afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.useRealTimers(); });
  it('includes zero initially and exhausts each cycle without replacement', async () => {
    vi.spyOn(Math, 'random').mockReturnValue(0);
    render(<DispenserStage {...base} />);
    for (let i = 0; i < 7; i++) await draw();
    const targets = device.spinTo.mock.calls.map(([index]) => index);
    expect(targets.slice(0, 3)).toEqual([0, 1, 2]);
    expect(new Set(targets.slice(3, 6)).size).toBe(3);
    expect(targets[3]).not.toBe(targets[2]);
  });
  it('allows last index initially and avoids manually changed front at boundaries', async () => {
    vi.spyOn(Math, 'random').mockReturnValue(0.999);
    render(<DispenserStage {...base} />);
    await draw(); expect(device.spinTo).toHaveBeenLastCalledWith(2);
    await draw(); await draw(); device.currentIndex.mockReturnValue(2); await draw();
    expect(device.spinTo).toHaveBeenLastCalledWith(1);
  });
  it('handles singleton and empty lists', async () => {
    const view = render(<DispenserStage {...base} items={['a']} />);
    await draw(); await draw(); expect(device.spinTo.mock.calls.map(([index]) => index)).toEqual([0, 0]);
    view.rerender(<DispenserStage {...base} items={[]} />); expect(button()).toBeDisabled();
  });
  it('blocks rapid requests and restores button focus', async () => {
    let finish!: (item: string) => void;
    device.spinTo.mockImplementation(() => new Promise<string>((resolve) => { finish = resolve; }));
    render(<DispenserStage {...base} />); button().focus(); fireEvent.click(button()); fireEvent.click(button());
    expect(device.spinTo).toHaveBeenCalledTimes(1); expect(button()).toBeDisabled();
    await act(async () => { finish('a'); }); expect(button()).toHaveFocus();
  });
  it('does not steal focus from another control', async () => {
    let finish!: (item: string) => void;
    device.spinTo.mockImplementation(() => new Promise<string>((resolve) => { finish = resolve; }));
    render(<><DispenserStage {...base} /><button>Other</button></>);
    button().focus(); fireEvent.click(button()); screen.getByRole('button', { name: 'Other' }).focus();
    await act(async () => { finish('a'); }); expect(screen.getByRole('button', { name: 'Other' })).toHaveFocus();
  });
  it('disables initial delay and cancels on unmount', async () => {
    const view = render(<DispenserStage {...base} spinOnMount />);
    expect(button()).toBeDisabled(); fireEvent.click(button()); view.unmount();
    await act(async () => { vi.advanceTimersByTime(400); }); expect(device.spinTo).not.toHaveBeenCalled();
  });
  it('ignores stale results after replacement and uses latest callbacks', async () => {
    let finish!: (item: string) => void;
    device.spinTo.mockImplementationOnce(() => new Promise<string>((resolve) => { finish = resolve; }));
    const oldPicked = vi.fn(); const newPicked = vi.fn();
    const view = render(<DispenserStage {...base} onPicked={oldPicked} />); fireEvent.click(button());
    view.rerender(<DispenserStage {...base} items={['new']} onPicked={newPicked} />);
    await act(async () => { finish('a'); }); expect(oldPicked).not.toHaveBeenCalled(); expect(newPicked).not.toHaveBeenCalled();
    await draw(); expect(newPicked).toHaveBeenCalledTimes(1);
  });
  it.each([
    { items: ['new'] },
    { minCards: 6 },
    { label: 'Updated draw' },
    { spinOnMount: true },
  ])('resets an active draw when configuration changes: %o', async (configuration) => {
    let finish!: (item: string) => void;
    device.spinTo.mockImplementationOnce(() => new Promise<string>((resolve) => { finish = resolve; }));
    const picked = vi.fn();
    const view = render(<DispenserStage {...base} onPicked={picked} />);
    fireEvent.click(button());
    expect(button()).toBeDisabled();
    view.rerender(<DispenserStage {...base} {...configuration} onPicked={picked} />);
    expect(button()).toHaveAttribute('aria-busy', String(configuration.spinOnMount === true));
    await act(async () => { finish('a'); });
    expect(picked).not.toHaveBeenCalled();
    if (configuration.spinOnMount) {
      await act(async () => { vi.advanceTimersByTime(319); });
      expect(device.spinTo).toHaveBeenCalledTimes(1);
      await act(async () => { vi.advanceTimersByTime(1); });
    } else {
      await draw();
    }
    expect(device.spinTo).toHaveBeenCalledTimes(2);
    expect(picked).toHaveBeenCalledTimes(1);
    expect(button()).toBeEnabled();
  });
  it('recovers rejected draws without consuming a candidate', async () => {
    vi.spyOn(Math, 'random').mockReturnValue(0); device.spinTo.mockRejectedValueOnce(new Error('cancelled'));
    render(<DispenserStage {...base} />); await draw(); expect(button()).toBeEnabled(); await draw();
    expect(device.spinTo.mock.calls.map(([index]) => index)).toEqual([0, 0]);
  });
});
