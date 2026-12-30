import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, it } from 'vitest';
import PanelOverview from '../PanelOverview';
afterEach(cleanup);
it.each(['ko', 'en'] as const)('expands and collapses long descriptions in %s and resets with selection', lang => {
 const text = 'A supplied place description. '.repeat(30);
 const { container, rerender } = render(<PanelOverview key="first" text={text} lang={lang} />);
 const button = screen.getByRole('button', { name: lang === 'ko' ? '소개 더 보기' : 'Show full description' });
 expect(button).toHaveAttribute('aria-expanded', 'false');
 expect(button.getAttribute('aria-controls')).toBe(container.querySelector('p')?.id);
 expect(container.querySelector('p')).toHaveAttribute('data-panel-collapsed');
 fireEvent.click(button);
 expect(button).toHaveAttribute('aria-expanded', 'true');
 expect(container.querySelector('p')).not.toHaveAttribute('data-panel-collapsed');
 fireEvent.click(button);
 expect(button).toHaveAttribute('aria-expanded', 'false');
 fireEvent.click(button);
 rerender(<PanelOverview key="second" text={text} lang={lang} />);
 expect(screen.getByRole('button')).toHaveAttribute('aria-expanded', 'false');
});
it('leaves short descriptions fully visible with no extra disclosure', () => {
 render(<PanelOverview text="A short description" lang="en" />);
 expect(screen.getByText('A short description')).toBeInTheDocument();
 expect(screen.queryByRole('button')).not.toBeInTheDocument();
});
