import { act, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import PickSheet from '../PickSheet';

/*
 * 뽑기 시트의 상태 — 판이 도는 동안에는 앞서 뽑힌 것으로 갈 수 없어야 한다.
 * 장치(card-dispenser)는 jsdom 에서 돌지 않으므로 spinTo 만 손으로 끝내는 대역을 쓴다.
 */

type Item = { id: number; title: string };
const ITEMS: Item[] = [
  { id: 1, title: '경복궁' },
  { id: 2, title: '남산' },
];

let finishSpin: (item: Item) => void = () => undefined;
const spinTo = vi.fn(() => new Promise<Item>((resolve) => { finishSpin = resolve; }));

vi.mock('../useDispenser', () => ({
  useDispenser: () => ({ hostRef: { current: null }, apiRef: { current: { spinTo, setAngle: () => undefined } } }),
  useCoarsePointer: () => true,
  useShownItems: (items: unknown) => items,
}));

function open(onGo = vi.fn()) {
  render(
    <PickSheet<Item>
      label="관광지 뽑기"
      items={ITEMS}
      render={(item) => item.title}
      describe={(item) => ({ title: item.title, meta: '' })}
      caption={['지금 조건', '2곳']}
      goLabel="이곳 보기"
      onGo={onGo}
      onClose={() => undefined}
    />,
  );
  return onGo;
}

const settle = async (item: Item) => {
  await act(async () => { finishSpin(item); });
};
const goButton = () => screen.getByRole('button', { name: /이곳 보기/ });

describe('PickSheet', () => {
  beforeEach(() => { vi.useFakeTimers(); spinTo.mockClear(); });
  afterEach(() => { vi.useRealTimers(); });

  it('처음 도는 동안에는 결과로 가는 버튼이 꺼져 있고, 멈추면 뽑힌 것으로 간다', async () => {
    const onGo = open();
    await act(async () => { vi.advanceTimersByTime(400); });
    expect(spinTo).toHaveBeenCalledTimes(1);
    expect(goButton()).toBeDisabled();
    expect(screen.getByRole('button', { name: /뽑는 중/ })).toBeDisabled();

    await settle(ITEMS[0]);
    expect(screen.getByText('경복궁')).toBeInTheDocument();
    fireEvent.click(goButton());
    expect(onGo).toHaveBeenCalledWith(ITEMS[0]);
  });

  it('다시 뽑는 동안에는 앞서 뽑힌 것으로 갈 수 없고, 멈추면 새로 뽑힌 것으로 간다', async () => {
    const onGo = open();
    await act(async () => { vi.advanceTimersByTime(400); });
    await settle(ITEMS[0]);

    fireEvent.click(screen.getByRole('button', { name: /다시 뽑기/ }));
    expect(spinTo).toHaveBeenCalledTimes(2);
    expect(goButton()).toBeDisabled();
    expect(screen.queryByText('경복궁')).not.toBeInTheDocument();

    await settle(ITEMS[1]);
    fireEvent.click(goButton());
    expect(onGo).toHaveBeenCalledTimes(1);
    expect(onGo).toHaveBeenCalledWith(ITEMS[1]);
  });
});
