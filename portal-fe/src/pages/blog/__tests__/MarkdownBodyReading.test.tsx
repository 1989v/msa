import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import MarkdownBody from '../MarkdownBody';
import { renderMarkdown } from '../markdown';
const themeState = vi.hoisted(() => ({ value: 'light' }));
vi.mock('../../../hooks/useHeritageSurface', () => ({ useHeritageTheme: () => [themeState.value] }));
vi.mock('../markdown', () => ({ renderMarkdown: vi.fn(() => '<h2>First</h2><p>Body</p><h2>Second</h2>') }));
const originalScrollIntoView = Element.prototype.scrollIntoView;
afterEach(() => {
  cleanup();
  themeState.value = 'light';
  Element.prototype.scrollIntoView = originalScrollIntoView;
  vi.restoreAllMocks();
});
describe('long article navigation', () => {
  it('opens the matching TOC and restores keyboard focus when returning', () => {
    const scroll = vi.fn();
    Element.prototype.scrollIntoView = scroll;
    const { container } = render(<MarkdownBody source="post" permalink="https://blog.example/posts/a" />);
    expect(container.querySelector('[data-blog-reading-body]')).toBeTruthy();
    const details = container.querySelector('details')!;
    expect(details.open).toBe(false);
    fireEvent.click(screen.getByRole('button', { name: '목차로 돌아가기' }));
    expect(details.open).toBe(true);
    expect(document.activeElement).toBe(details.querySelector('summary'));
    expect(scroll).toHaveBeenCalledWith({ block: 'start' });
    expect(screen.getByRole('link', { name: 'First' })).toHaveAttribute('href', '#first');
  });
  it('redraws themed diagrams without resetting the open table of contents', () => {
    const { container, rerender } = render(<MarkdownBody source="post" permalink="https://blog.example/posts/a" />);
    const details = container.querySelector('details')!;
    details.open = true;
    const calls = vi.mocked(renderMarkdown).mock.calls.length;
    themeState.value = 'dark';
    rerender(<MarkdownBody source="post" permalink="https://blog.example/posts/a" />);
    expect(renderMarkdown).toHaveBeenCalledTimes(calls + 1);
    expect(container.querySelector('[data-rendered-theme]')).toHaveAttribute('data-rendered-theme', 'dark');
    expect(container.querySelector('details')).toBe(details);
    expect(details.open).toBe(true);
  });
  it('keeps editor previews free of reading targets, TOC and anchors', () => {
    const { container } = render(<MarkdownBody source="preview" className="preview-body" />);
    expect(container.querySelector('[data-blog-reading-body]')).toBeNull();
    expect(container.querySelector('details')).toBeNull();
    expect(container.querySelector('.blog-anchor')).toBeNull();
    expect(screen.queryByRole('button')).toBeNull();
    expect(container.querySelector('.preview-body')).toBeTruthy();
  });
});
