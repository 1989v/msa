import { useMemo } from 'react';
import { act, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import PickSheet, { PickPanel } from '../PickSheet';

/*
 * 뽑기 시트의 상태 — 판이 도는 동안에는 앞서 뽑힌 것으로 갈 수 없어야 한다.
 * 장치(card-dispenser)는 jsdom 에서 돌지 않으므로 spinTo 만 손으로 끝내는 대역을 쓴다.
 */

type Item = { id: number; title: string };
const ITEMS: Item[] = [
  { id: 1, title: '경복궁' },
  { id: 2, title: '남산' },
];

let capAtForty = false;
let finishSpin: (item: Item) => void = () => undefined;
const spinTo = vi.fn(() => new Promise<Item>((resolve) => { finishSpin = resolve; }));
const apiRef = { current: { spinTo, setAngle: () => undefined } };
const hostRef = { current: null };

vi.mock('../useDispenser', () => ({
  useDispenser: () => ({ hostRef, apiRef }),
  useCoarsePointer: () => true,
  useShownItems: (items: unknown[] | undefined) => useMemo(() => capAtForty && items && items.length > 40 ? items.slice(0, 40) : items, [items]),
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
  beforeEach(() => { vi.useFakeTimers(); spinTo.mockClear(); capAtForty = false; });
  afterEach(() => { vi.useRealTimers(); vi.unstubAllGlobals(); });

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

    await act(async () => { fireEvent.click(screen.getByRole('button', { name: /다시 뽑기/ })); });
    expect(spinTo).toHaveBeenCalledTimes(2);
    expect(goButton()).toBeDisabled();
    expect(screen.queryByText('경복궁')).not.toBeInTheDocument();

    await settle(ITEMS[1]);
    fireEvent.click(goButton());
    expect(onGo).toHaveBeenCalledTimes(1);
    expect(onGo).toHaveBeenCalledWith(ITEMS[1]);
  });
});

describe('PickPanel — 화면에 펼친 카드 뽑기', () => {
  beforeEach(() => { vi.useFakeTimers(); spinTo.mockClear(); capAtForty = false; });
  afterEach(() => { vi.useRealTimers(); vi.unstubAllGlobals(); });

  it('들어오자마자 돌지 않고, 버튼을 눌러야 돈다', async () => {
    const onGo = vi.fn();
    render(
      <PickPanel<Item>
        label="글 뽑기"
        headline="카드를 섞어 글 한 편을 골라 드립니다"
        spinLabel="글 뽑기"
        items={ITEMS}
        render={(item) => item.title}
        describe={(item) => ({ title: item.title, meta: '' })}
        caption={['최근 글', '2편']}
        goLabel="읽기"
        onGo={onGo}
      />,
    );
    await act(async () => { vi.advanceTimersByTime(1000); });
    expect(spinTo).not.toHaveBeenCalled();
    expect(screen.getByText('카드를 뽑으면 글이 여기에 나옵니다')).toBeTruthy();
    expect(screen.queryByRole('button', { name: /읽기/ })).toBeNull();

    await act(async () => { fireEvent.click(screen.getByRole('button', { name: /글 뽑기/ })); });
    expect(spinTo).toHaveBeenCalledTimes(1);
    expect(screen.getByRole('button', { name: /읽기/ })).toBeDisabled();

    await settle(ITEMS[1]);
    fireEvent.click(screen.getByRole('button', { name: /읽기/ }));
    expect(onGo).toHaveBeenCalledWith(ITEMS[1]);
    expect(screen.getByRole('button', { name: /다시 뽑기/ })).toBeTruthy();
  });
});

const coreProps = {
  label: '글 뽑기',
  headline: '글 한 편을 골라 드립니다',
  spinLabel: '글 뽑기',
  render: (item: Item) => item.title,
  describe: (item: Item) => ({ title: item.title, meta: '추천 글' }),
  caption: ['최근 글', '2편에서 뽑기'] as [string, string],
  goLabel: '읽기',
  onGo: vi.fn(),
};

describe('PickPanel — 목록 상태와 복구', () => {
  beforeEach(() => { vi.useFakeTimers(); spinTo.mockClear(); capAtForty = false; coreProps.onGo.mockClear(); });
  afterEach(() => { vi.useRealTimers(); vi.unstubAllGlobals(); });

  it('로딩 안내를 읽어 주고 목록을 받으면 뽑기를 시작할 수 있다', () => {
    const view = render(<PickPanel {...coreProps} items={null} />);
    expect(screen.getByRole('status')).toHaveTextContent('뽑을 목록을 불러오는 중입니다.');
    expect(screen.queryByRole('button', { name: '글 뽑기' })).not.toBeInTheDocument();
    view.rerender(<PickPanel {...coreProps} items={ITEMS} />);
    expect(screen.getByRole('button', { name: /글 뽑기/ })).toBeEnabled();
    expect(screen.queryByText('뽑을 목록을 불러오는 중입니다.')).not.toBeInTheDocument();
  });

  it.each([true, false])('오류 또는 빈 목록에서 실제 페이지 새로고침을 제공한다: error=%s', (error) => {
    const reload = vi.fn();
    const realWindow = window;
    vi.stubGlobal('window', new Proxy(realWindow, {
      get: (target, key, receiver) => key === 'location' ? { reload } : Reflect.get(target, key, receiver),
    }));
    render(<PickPanel {...coreProps} items={[]} error={error} />);
    expect(screen.getByRole(error ? 'alert' : 'status')).toHaveTextContent(error ? '목록을 불러오지 못했습니다.' : '지금은 뽑을 항목이 없습니다.');
    fireEvent.click(screen.getByRole('button', { name: '페이지 새로고침' }));
    expect(reload).toHaveBeenCalledTimes(1);
    expect(spinTo).not.toHaveBeenCalled();
  });

  it('후보 목록을 교체하면 이전 결과를 지우고 새 목록에서 다시 뽑는다', async () => {
    const view = render(<PickPanel {...coreProps} items={ITEMS} />);
    await act(async () => { fireEvent.click(screen.getByRole('button', { name: /글 뽑기/ })); });
    await settle(ITEMS[0]);
    expect(screen.getByRole('status')).toHaveAttribute('aria-atomic', 'true');
    expect(screen.getByRole('status')).toHaveTextContent('경복궁');

    const replacement = [{ id: 3, title: '새 글' }];
    view.rerender(<PickPanel {...coreProps} items={replacement} />);
    expect(screen.queryByText('경복궁')).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /읽기/ })).not.toBeInTheDocument();
    await act(async () => { fireEvent.click(screen.getByRole('button', { name: /글 뽑기/ })); });
    await settle(replacement[0]);
    fireEvent.click(screen.getByRole('button', { name: /읽기/ }));
    expect(coreProps.onGo).toHaveBeenCalledWith(replacement[0]);
  });

  it.each(['loading', 'empty', 'error'] as const)('같은 목록이 %s 상태를 거쳐 복구돼도 이전 결과로 이동하지 않는다', async (status) => {
    const view = render(<PickPanel {...coreProps} items={ITEMS} />);
    await act(async () => { fireEvent.click(screen.getByRole('button', { name: /글 뽑기/ })); });
    await settle(ITEMS[0]);
    view.rerender(<PickPanel {...coreProps} items={status === 'loading' ? null : status === 'empty' ? [] : ITEMS} error={status === 'error'} />);
    view.rerender(<PickPanel {...coreProps} items={ITEMS} />);
    expect(screen.queryByText('경복궁')).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /읽기/ })).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: /글 뽑기/ })).toBeEnabled();
  });

  it('뽑기에 실패하면 안내를 읽어 주고 같은 버튼으로 다시 시도할 수 있다', async () => {
    spinTo.mockImplementationOnce(() => Promise.reject(new Error('draw failed')));
    render(<PickPanel {...coreProps} items={ITEMS} />);
    await act(async () => { fireEvent.click(screen.getByRole('button', { name: /글 뽑기/ })); });
    expect(screen.getByRole('alert')).toHaveTextContent('뽑기를 마치지 못했습니다.');
    expect(screen.getByRole('button', { name: /글 뽑기/ })).toBeEnabled();
    expect(screen.queryByRole('button', { name: /읽기/ })).not.toBeInTheDocument();
    await act(async () => { fireEvent.click(screen.getByRole('button', { name: /글 뽑기/ })); });
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    await settle(ITEMS[1]);
    fireEvent.click(screen.getByRole('button', { name: /읽기/ }));
    expect(coreProps.onGo).toHaveBeenCalledWith(ITEMS[1]);
  });

  it('모바일 후보가 40편이면 캡션도 실제 뽑을 수 있는 40편으로 안내한다', () => {
    capAtForty = true;
    const items = Array.from({ length: 60 }, (_, id) => ({ id, title: `글 ${id}` }));
    render(<PickPanel {...coreProps} items={items} caption={['최근 글', '60편에서 뽑기']} />);
    expect(screen.getByText('40편에서 뽑기')).toBeInTheDocument();
    expect(screen.queryByText('60편에서 뽑기')).not.toBeInTheDocument();
  });
});
