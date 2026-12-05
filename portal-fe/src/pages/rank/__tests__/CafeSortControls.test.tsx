import { render, screen, fireEvent } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import CafeSortControls from '../CafeSortControls';

describe('explicit comparison priorities', () => {
  it('compacts skipped earlier priorities instead of creating undefined conditions', () => {
    const update=vi.fn();
    render(<CafeSortControls filters={{}} nearby={false} onChange={update} />);
    fireEvent.click(screen.getByText('정렬 우선순위'));
    fireEvent.change(screen.getByRole('combobox',{name:'정렬 우선순위 3'}),{target:{value:'kcal:asc'}});
    expect(update).toHaveBeenCalledWith(expect.objectContaining({priorities:['kcal:asc'],sort:'kcal'}));
  });
  it('composes nearby distance with nutrient priority while hiding distance nationally', () => {
    const update=vi.fn();
    const {rerender}=render(<CafeSortControls filters={{priorities:['sugar:asc']}} nearby onChange={update} />);
    fireEvent.click(screen.getByText('정렬 우선순위'));
    fireEvent.change(screen.getByRole('combobox',{name:'정렬 우선순위 4'}),{target:{value:'distance:asc'}});
    expect(update).toHaveBeenCalledWith(expect.objectContaining({priorities:['sugar:asc','distance:asc']}));
    rerender(<CafeSortControls filters={{priorities:['distance:asc','caffeine:desc']}} nearby={false} onChange={update} />);
    expect(screen.getByRole('combobox',{name:'정렬'})).toHaveValue('caffeine:desc');
    expect(screen.queryByRole('option',{name:'가까운 매장 순'})).toBeNull();
  });
});
