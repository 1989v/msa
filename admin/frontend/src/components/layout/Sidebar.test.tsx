import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, expect, it } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import { Sidebar } from './Sidebar';
afterEach(cleanup);
it('links support management inside the authenticated admin SPA', () => {
  render(<MemoryRouter><Sidebar collapsed={false} /></MemoryRouter>);
  const link = screen.getByRole('link', { name: '문의 관리' });
  expect(link).toHaveAttribute('href', '/support');
});
it('keeps the collapsed support link accessible by its label', () => {
  render(<MemoryRouter><Sidebar collapsed /></MemoryRouter>);
  expect(screen.getByTitle('문의 관리')).toHaveAttribute('href', '/support');
});
