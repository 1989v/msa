import { render, screen, fireEvent } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import CafeSortControls from "../CafeSortControls";

describe("explicit comparison priorities", () => {
  it("compacts skipped earlier priorities instead of creating undefined conditions", () => {
    const update = vi.fn();
    render(<CafeSortControls filters={{}} nearby={false} onChange={update} />);
    fireEvent.click(screen.getByRole("button", { name: /정렬:/ }));
    fireEvent.click(screen.getByText("정렬 우선순위"));
    fireEvent.change(
      screen.getByRole("combobox", { name: "정렬 우선순위 3" }),
      { target: { value: "kcal:asc" } },
    );
    expect(update).toHaveBeenCalledWith(
      expect.objectContaining({ priorities: ["kcal:asc"], sort: "kcal" }),
    );
  });
  it("composes nearby distance with nutrient priority while hiding distance nationally", () => {
    const update = vi.fn();
    const { rerender } = render(
      <CafeSortControls
        filters={{ priorities: ["sugar:asc"] }}
        nearby
        onChange={update}
      />,
    );
    fireEvent.click(screen.getByRole("button", { name: /정렬:/ }));
    fireEvent.click(screen.getByText("정렬 우선순위"));
    fireEvent.change(
      screen.getByRole("combobox", { name: "정렬 우선순위 4" }),
      { target: { value: "distance:asc" } },
    );
    expect(update).toHaveBeenCalledWith(
      expect.objectContaining({ priorities: ["sugar:asc", "distance:asc"] }),
    );
    rerender(
      <CafeSortControls
        filters={{ priorities: ["distance:asc", "caffeine:desc"] }}
        nearby={false}
        onChange={update}
      />,
    );
    expect(
      screen.getByRole("button", { name: "정렬: 카페인 높은 순" }),
    ).toBeInTheDocument();
    expect(screen.queryByRole("option", { name: "가까운 매장 순" })).toBeNull();
  });
  it("selects real radio options and restores focus on Escape", () => {
    const update = vi.fn();
    render(
      <CafeSortControls
        filters={{ sort: "sugar" }}
        nearby={false}
        onChange={update}
      />,
    );
    const trigger = screen.getByRole("button", { name: "정렬: 당류 낮은 순" });
    trigger.focus();
    fireEvent.click(trigger);
    expect(screen.getByRole("radio", { name: "당류 낮은 순" })).toHaveAttribute(
      "aria-checked",
      "true",
    );
    fireEvent.click(screen.getByRole("radio", { name: "카페인 낮은 순" }));
    expect(update).toHaveBeenCalledWith(
      expect.objectContaining({
        sort: "caffeine",
        priorities: ["caffeine:asc", "sugar:asc"],
      }),
    );
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(trigger).toHaveFocus();
  });
});

it('resets all nutrient priorities when relevance is selected in the first priority dropdown', () => {
  const update = vi.fn();
  render(<CafeSortControls filters={{ priorities: ['sugar:asc', 'kcal:desc'], sort: 'sugar' }} nearby={false} onChange={update} />);
  fireEvent.click(screen.getByRole('button', { name: /정렬:/ }));
  fireEvent.click(screen.getByText('정렬 우선순위'));
  fireEvent.change(screen.getByRole('combobox', { name: '정렬 우선순위 1' }), { target: { value: '' } });
  expect(update).toHaveBeenLastCalledWith(expect.objectContaining({ priorities: [], sort: undefined, nearbySort: undefined }));
});

it('labels cleared nearby recipe priorities as relevance and preserves explicit legacy distance', () => {
  const update = vi.fn();
  const { rerender } = render(<CafeSortControls filters={{ priorities: ['sugar:asc', 'distance:asc'] }} nearby defaultRelevance onChange={update} />);
  fireEvent.click(screen.getByRole('button', { name: /정렬:/ }));
  fireEvent.click(screen.getByText('정렬 우선순위'));
  const first = screen.getByRole('combobox', { name: '정렬 우선순위 1' });
  expect(first.querySelector('option[value=""]')).toHaveTextContent('검색 관련도 순');
  fireEvent.change(first, { target: { value: '' } });
  expect(update).toHaveBeenCalledWith(expect.objectContaining({ priorities: [], nearbySort: undefined, sort: undefined }));
  rerender(<CafeSortControls filters={{}} nearby defaultRelevance onChange={update} />);
  expect(screen.getByRole('button', { name: '정렬: 검색 관련도 순' })).toBeInTheDocument();
  rerender(<CafeSortControls filters={{ nearbySort: 'distance' }} nearby defaultRelevance onChange={update} />);
  expect(screen.getByRole('button', { name: '정렬: 가까운 순' })).toBeInTheDocument();
});

it('names the real default order when nothing is being searched and offers no relevance option', () => {
  const update = vi.fn();
  const { rerender } = render(<CafeSortControls filters={{ brand: ['mega'] }} nearby={false} searching={false} onChange={update} />);
  expect(screen.getByRole('button', { name: '정렬: 당류 낮은 순' })).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: /정렬:/ }));
  expect(screen.queryByRole('radio', { name: '검색 관련도 순' })).toBeNull();
  expect(screen.getByRole('radio', { name: '당류 낮은 순' })).toHaveAttribute('aria-checked', 'true');
  fireEvent.click(screen.getByText('정렬 우선순위'));
  expect(screen.getByRole('combobox', { name: '정렬 우선순위 1' }).querySelector('option[value=""]')).toHaveTextContent('기본(당류 낮은 순)');
  rerender(<CafeSortControls filters={{ q: '라떼' }} nearby={false} searching onChange={update} />);
  expect(screen.getByRole('button', { name: '정렬: 검색 관련도 순' })).toBeInTheDocument();
});

