import { act, cleanup, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import ReadingProgress from '../ReadingProgress';
let tick: FrameRequestCallback | undefined;
let height = 2000;
beforeEach(() => {
  Object.defineProperty(window, 'innerHeight', { configurable: true, value: 800 });
  Object.defineProperty(window, 'scrollY', { configurable: true, value: 0, writable: true });
  vi.stubGlobal('ResizeObserver', class { observe = vi.fn(); disconnect = vi.fn(); });
  vi.spyOn(window, 'requestAnimationFrame').mockImplementation((cb) => { tick = cb; return 1; });
  vi.spyOn(window, 'cancelAnimationFrame').mockImplementation(() => {});
  height = 2000;
});
afterEach(() => {
  cleanup(); document.querySelector('[data-blog-reading-body]')?.remove();
  tick = undefined; vi.restoreAllMocks(); vi.unstubAllGlobals();
});
function body() {
  const element = document.createElement('div');
  element.dataset.blogReadingBody = '';
  element.getBoundingClientRect = () => ({ top: 300 - window.scrollY, height }) as DOMRect;
  document.body.append(element);
}
function scroll(y: number) {
  act(() => { window.scrollY = y; window.dispatchEvent(new Event('scroll')); tick?.(0); });
}
describe('article reading progress', () => {
  it('measures markdown only and finishes before comments and related posts', () => {
    body();
    Object.defineProperty(document.documentElement, 'scrollHeight', { configurable: true, value: 50000 });
    render(<ReadingProgress />);
    expect(screen.getByRole('progressbar')).toHaveAttribute('aria-valuenow', '0');
    scroll(900);
    expect(screen.getByRole('progressbar')).toHaveAttribute('aria-valuenow', '50');
    scroll(1500);
    expect(screen.getByRole('progressbar')).toHaveAttribute('aria-valuenow', '100');
    scroll(8000);
    expect(screen.getByRole('progressbar')).toHaveAttribute('aria-valuenow', '100');
  });
  it('hides for a short article even on a long page', () => {
    height = 600; body(); render(<ReadingProgress />);
    expect(screen.queryByRole('progressbar')).toBeNull();
  });
  it('does not measure editor previews or pages without published markdown', () => {
    render(<ReadingProgress />); expect(screen.queryByRole('progressbar')).toBeNull();
  });
  it('remeasures when content layout changes', () => {
    body(); render(<ReadingProgress />); scroll(900); height = 3200;
    act(() => { window.dispatchEvent(new Event('resize')); tick?.(0); });
    expect(screen.getByRole('progressbar')).toHaveAttribute('aria-valuenow', '25');
  });
});
