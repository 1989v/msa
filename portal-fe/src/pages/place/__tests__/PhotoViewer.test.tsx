import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, describe, expect, it, vi } from 'vitest';
import PhotoViewer from '../PhotoViewer';
const images = [{ url: '/first.jpg', name: '첫 사진' }, { url: '/second.jpg', name: '둘째 사진' }];
const props = { images, index: 0, onIndex: vi.fn(), onClose: vi.fn(), title: '경복궁', lang: 'ko' as const };
afterEach(() => { cleanup(); vi.clearAllMocks(); });
describe('PhotoViewer', () => {
  it('contains Tab focus and restores opener and scroll', async () => {
    const user = userEvent.setup();
    const opener = document.createElement('button'); document.body.append(opener); opener.focus();
    document.body.style.overflow = 'auto';
    const { unmount } = render(<PhotoViewer {...props} />);
    const close = screen.getByRole('button', { name: '닫기' });
    expect(document.activeElement).toBe(close);
    expect(document.body.style.overflow).toBe('hidden');
    await user.tab({ shift: true });
    expect(document.activeElement).toBe(screen.getByRole('button', { name: '다음 사진' }));
    await user.tab(); expect(document.activeElement).toBe(close);
    await user.tab(); expect(document.activeElement).toBe(screen.getByRole('button', { name: '이전 사진' }));
    unmount(); expect(document.activeElement).toBe(opener);
    expect(document.body.style.overflow).toBe('auto');
    opener.remove(); document.body.style.overflow = '';
  });
  it('wraps navigation, announces position and closes with Escape', () => {
    const { rerender } = render(<PhotoViewer {...props} />);
    fireEvent.keyDown(window, { key: 'ArrowLeft' }); expect(props.onIndex).toHaveBeenLastCalledWith(1);
    rerender(<PhotoViewer {...props} index={1} />);
    expect(screen.getByRole('status', { name: '전체 2장 중 2번째 사진' })).toHaveTextContent('2 / 2');
    fireEvent.click(screen.getByRole('button', { name: '다음 사진' })); expect(props.onIndex).toHaveBeenLastCalledWith(0);
    fireEvent.keyDown(window, { key: 'Escape' }); expect(props.onClose).toHaveBeenCalledOnce();
  });
  it.each([-1, 9, NaN, 0.5])('normalizes invalid index %s', (index) => {
    render(<PhotoViewer {...props} index={index} />);
    expect(screen.getByRole('img')).toHaveAttribute('src', '/first.jpg');
    expect(screen.getByRole('status')).toHaveTextContent('1 / 2');
    fireEvent.click(screen.getByRole('button', { name: '다음 사진' })); expect(props.onIndex).toHaveBeenCalledWith(1);
  });
  it('keeps an empty viewer dismissible without invalid navigation', async () => {
    const user = userEvent.setup(); render(<PhotoViewer {...props} images={[]} />);
    expect(screen.getByText('등록된 사진이 없습니다')).toBeInTheDocument();
    expect(screen.queryByRole('img')).not.toBeInTheDocument();
    expect(screen.queryByText('0 / 0')).not.toBeInTheDocument();
    expect(screen.getAllByRole('status')).toHaveLength(1);
    fireEvent.keyDown(window, { key: 'ArrowRight' }); expect(props.onIndex).not.toHaveBeenCalled();
    await user.tab(); expect(document.activeElement).toBe(screen.getByRole('button', { name: '닫기' }));
    fireEvent.click(screen.getByRole('button', { name: '닫기' })); expect(props.onClose).toHaveBeenCalledOnce();
  });
  it('replaces broken images while keeping other photos available', () => {
    const { rerender } = render(<PhotoViewer {...props} />);
    fireEvent.error(screen.getByRole('img'));
    expect(screen.getByText('사진을 불러오지 못했습니다')).toBeInTheDocument();
    expect(screen.queryByRole('img')).not.toBeInTheDocument();
    rerender(<PhotoViewer {...props} index={1} />); expect(screen.getByRole('img')).toHaveAttribute('src', '/second.jpg');
    rerender(<PhotoViewer {...props} index={0} />); expect(screen.getByText('사진을 불러오지 못했습니다')).toBeInTheDocument();
  });
  it('omits navigation and count for one photo', () => {
    render(<PhotoViewer {...props} images={[images[0]]} />);
    expect(screen.queryByRole('status')).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: '다음 사진' })).not.toBeInTheDocument();
  });
  it('closes on backdrop but not photo', () => {
    render(<PhotoViewer {...props} />); fireEvent.click(screen.getByRole('img')); expect(props.onClose).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole('dialog')); expect(props.onClose).toHaveBeenCalledOnce();
  });
});
