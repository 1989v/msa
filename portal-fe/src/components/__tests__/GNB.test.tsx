import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, expect, it, vi } from 'vitest';
import GNB from '../GNB';
import KhSheet from '../shell/KhSheet';
vi.mock('../../hooks/useResumeStatus', () => ({ useResumeStatus: () => true }));
vi.mock('../AuthButton', () => ({ default: () => <a href="/login">로그인</a> }));
vi.mock('../ThemeToggle', () => ({ default: () => <button>테마 변경</button> }));
vi.mock('../chrome/ServiceExplorer', () => ({ default: ({ onClose }: { onClose: () => void }) => <KhSheet label="서비스 탐색" onClose={onClose}><a href="/cafe">카페</a></KhSheet> }));
afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.unstubAllGlobals(); });
it('retains service links, search action and utilities beside common discovery, restoring focus after Escape', () => {
  const onSearch = vi.fn();
  render(<MemoryRouter><GNB pageLabel="테크" items={[{ label: '개념 읽기', href: '/tech' }]} onSearchFocus={onSearch} /></MemoryRouter>);
  expect(screen.getByRole('link', { name: '1989v 홈', hidden: true })).toHaveAttribute('href', '/');
  expect(screen.getByRole('link', { name: '통합 검색', hidden: true })).toHaveAttribute('href', '/search');
  expect(screen.getByRole('link', { name: '개념 읽기' })).toHaveAttribute('href', '/tech');
  expect(screen.getByRole('link', { name: '이력서', hidden: true })).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: '검색', hidden: true }));
  expect(onSearch).toHaveBeenCalledOnce();
  const trigger = screen.getByRole('button', { name: '서비스 탐색', hidden: true });
  trigger.focus(); fireEvent.click(trigger);
  const dialog = screen.getByRole('dialog', { name: '서비스 탐색' });
  expect(dialog).toHaveFocus();
  expect(document.querySelector('.gnb-chrome')).not.toContainElement(dialog);
  fireEvent.keyDown(document, { key: 'Escape' });
  expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  expect(trigger).toHaveFocus();
});
it('keeps game desktop context out of the original mobile drawer and suppresses profile links on cafe', () => {
  const { rerender } = render(<MemoryRouter><GNB items={[]} desktopItems={[{ label: '게임 둘러보기', href: '/games' }]} /></MemoryRouter>);
  fireEvent.click(screen.getByLabelText('메뉴'));
  expect(within(screen.getByRole('dialog')).queryByText('게임 둘러보기')).not.toBeInTheDocument();
  rerender(<MemoryRouter><GNB showProfileLinks={false} items={[{ label: '음료 비교', to: '/cafe?view=compare', current: true }]} /></MemoryRouter>);
  expect(screen.queryByText('게임 닉네임')).not.toBeInTheDocument();
  expect(screen.queryByText('이력서')).not.toBeInTheDocument();
});

function mockRows(common = 72, service = 80) {
  const heights = { common, service };
  const resize = vi.fn<() => void>();
  vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function (this: HTMLElement) {
    return { height: this.classList.contains('gnb-global') ? heights.common : this.classList.contains('gnb-inner') ? heights.service : 0 } as DOMRect;
  });
  vi.stubGlobal('ResizeObserver', class {
    constructor(callback: () => void) { resize.mockImplementation(callback); }
    observe() {}
    disconnect() {}
  });
  return { heights, resize: () => act(() => resize()) };
}
function scrollTo(y: number) {
  vi.stubGlobal('scrollY', y);
  fireEvent.scroll(window);
}

it('hides only common controls at the first pixel and keeps them inert until exactly back at top', () => {
  vi.stubGlobal('scrollY', 0);
  mockRows();
  render(<MemoryRouter><GNB pageLabel="테크" /></MemoryRouter>);
  const nav = screen.getByRole('navigation', { name: '사이트 내비게이션' });
  const common = nav.querySelector('.gnb-global')!;
  const service = nav.querySelector('.gnb-inner')!;
  expect(common).not.toHaveAttribute('inert');
  expect(nav).not.toHaveClass('gnb--motion-ready');
  for (const y of [1, 8, 400, 150, 1]) {
    scrollTo(y);
    expect(nav).toHaveClass('gnb--scrolled', 'gnb--motion-ready');
    expect(common).toHaveAttribute('inert');
    expect(common).toHaveAttribute('aria-hidden', 'true');
    expect(service).not.toHaveAttribute('inert');
    expect(screen.queryByRole('link', { name: '통합 검색' })).not.toBeInTheDocument();
  }
  scrollTo(0);
  expect(nav).not.toHaveClass('gnb--scrolled');
  expect(common).not.toHaveAttribute('inert');
  expect(screen.getByRole('link', { name: '통합 검색', hidden: true })).toBeInTheDocument();
});

it('measures wrapped rows independently without changing offsets during scrolling and restores the root on unmount', () => {
  document.documentElement.style.setProperty('--gnb-height', '61px');
  const { heights, resize } = mockRows();
  const { unmount } = render(<MemoryRouter><GNB pageLabel="테크" /></MemoryRouter>);
  const nav = screen.getByRole('navigation', { name: '사이트 내비게이션' });
  expect(nav.style.getPropertyValue('--gnb-global-height')).toBe('72px');
  expect(document.documentElement.style.getPropertyValue('--gnb-height')).toBe('80px');
  scrollTo(1);
  expect(document.documentElement.style.getPropertyValue('--gnb-height')).toBe('80px');
  heights.common = 110; heights.service = 128; resize();
  expect(nav.style.getPropertyValue('--gnb-global-height')).toBe('110px');
  expect(document.documentElement.style.getPropertyValue('--gnb-height')).toBe('128px');
  unmount();
  expect(document.documentElement.style.getPropertyValue('--gnb-height')).toBe('61px');
  document.documentElement.style.removeProperty('--gnb-height');
});

it('keeps mobile service controls available and gives desktop global-only pages no persistent offset or hidden install trigger', () => {
  vi.stubGlobal('scrollY', 20);
  const { heights, resize } = mockRows(0, 64);
  const { rerender } = render(<MemoryRouter><GNB items={[{ label: '홈', href: '/' }]} /></MemoryRouter>);
  const service = screen.getByRole('navigation', { name: '사이트 내비게이션' }).querySelector('.gnb-inner')!;
  expect(document.documentElement.style.getPropertyValue('--gnb-height')).toBe('64px');
  expect(service).not.toHaveAttribute('inert');
  heights.common = 72; resize();
  expect(document.documentElement.style.getPropertyValue('--gnb-height')).toBe('0px');
  expect(service).toHaveAttribute('inert');
  scrollTo(0);
  expect(service).not.toHaveAttribute('inert');
  rerender(<MemoryRouter><GNB serviceActions={<button>확인</button>} items={[]} /></MemoryRouter>);
  expect(screen.getByRole('navigation', { name: '사이트 내비게이션' })).not.toHaveClass('gnb--global-only');
});

it('uses the persistent service-row height when navigating to a section', () => {
  vi.stubGlobal('IntersectionObserver', class { observe() {} disconnect() {} });
  vi.stubGlobal('scrollY', 250);
  const section = document.createElement('section'); section.id = 'destination'; document.body.append(section);
  mockRows(72, 96);
  vi.spyOn(section, 'getBoundingClientRect').mockReturnValue({ top: 400 } as DOMRect);
  const scroll = vi.spyOn(window, 'scrollTo').mockImplementation(() => {});
  render(<MemoryRouter><GNB items={[{ label: '이동', anchor: 'destination' }]} /></MemoryRouter>);
  fireEvent.click(screen.getByRole('button', { name: '이동' }));
  expect(scroll).toHaveBeenCalledWith({ top: 554, behavior: 'smooth' });
  section.remove();
});

it('starts restored scrolled pages without entrance motion and reverses immediately without replacing chrome or offsets', () => {
  vi.stubGlobal('scrollY', 90);
  mockRows();
  render(<MemoryRouter><GNB pageLabel="테크" /></MemoryRouter>);
  const nav = screen.getByRole('navigation', { name: '사이트 내비게이션' });
  const chrome = nav.querySelector('.gnb-chrome');
  const common = nav.querySelector('.gnb-global');
  expect(nav).toHaveClass('gnb--scrolled');
  expect(nav).not.toHaveClass('gnb--motion-ready');
  for (const y of [0, 1, 0, 8, 0]) {
    scrollTo(y);
    expect(nav).toHaveClass('gnb--motion-ready');
    expect(nav.classList.contains('gnb--scrolled')).toBe(y > 0);
    expect(common?.hasAttribute('inert')).toBe(y > 0);
    expect(common).not.toHaveAttribute('hidden');
    expect(nav.querySelector('.gnb-chrome')).toBe(chrome);
    expect(document.documentElement.style.getPropertyValue('--gnb-height')).toBe('80px');
  }
});
