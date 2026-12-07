import { act, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import DrawSheet, { type DrawDevice } from '../DrawSheet';
import DrawPanel from '../DrawPanel';
import { toneOf } from '../drawLogic';

interface Place {
  id: number;
  title: string;
  region: string;
}

const places: Place[] = Array.from({ length: 20 }, (_, i) => ({ id: i, title: `곳${i}`, region: `구${i % 4}` }));

/** 늘 같은 값을 주는 난수 — 주사위는 4, 섞는 순서도 고정된다 */
const fixed = () => 0.5;

function open(device: DrawDevice, overrides: Partial<Parameters<typeof DrawSheet<Place>>[0]> = {}) {
  const onGo = vi.fn();
  render(
    <DrawSheet<Place>
      device={device}
      label="관광지 뽑기"
      headline="주사위를 굴려 여행지를 정해 보세요"
      items={places}
      describe={(p) => ({ title: p.title, meta: p.region, image: null, badge: null })}
      group={(p) => p.region}
      caption={['지금 조건', '20곳']}
      goLabel="이곳 보기"
      againLabel="다른 곳 뽑기"
      onGo={onGo}
      onClose={() => {}}
      random={fixed}
      {...overrides}
    />,
  );
  return { onGo };
}

const flush = (ms = 6000) => act(() => vi.advanceTimersByTime(ms));
const landedName = () => document.querySelector('.draw-cell[aria-current="true"] .draw-cell-name')?.textContent;

beforeEach(() => {
  vi.useFakeTimers();
});

afterEach(() => {
  vi.useRealTimers();
});

describe('주사위 보드', () => {
  it('굴리기 전에는 말이 출발 칸에 있고 결과가 없다', () => {
    open('board');
    expect(landedName()).toBe('출발');
    expect(screen.queryByRole('button', { name: /이곳 보기/ })).toBeNull();
  });

  it('주사위 눈만큼 간 칸의 이름이 결과가 된다', () => {
    const { onGo } = open('board');
    fireEvent.click(screen.getByRole('button', { name: '주사위 굴리기' }));
    // 구르는 동안에는 결과가 없다
    expect(screen.queryByRole('button', { name: /이곳 보기/ })).toBeNull();
    flush();

    const current = document.querySelector<HTMLElement>('.draw-cell[aria-current="true"]')!;
    // 0.5 는 4 다 — 아랫줄 다섯째 칸
    expect(current.style.gridRow).toBe('5');
    expect(current.style.gridColumn).toBe('5');
    expect(screen.getByText('주사위 4')).toBeTruthy();
    expect(screen.getByRole('heading', { level: 3 }).textContent).toBe(landedName());

    fireEvent.click(screen.getByRole('button', { name: /이곳 보기/ }));
    expect(onGo).toHaveBeenCalledTimes(1);
    expect(onGo.mock.calls[0][0].title).toBe(landedName());
  });

  it('다시 뽑으면 앞선 결과는 곧바로 사라지고, 말은 선 자리에서 이어 간다', () => {
    open('board');
    fireEvent.click(screen.getByRole('button', { name: '주사위 굴리기' }));
    flush();
    const first = landedName();

    fireEvent.click(screen.getByRole('button', { name: /다른 곳 뽑기/ }));
    // 다시 구르는 동안 앞선 결과로 갈 수 없다
    expect(screen.queryByRole('button', { name: /이곳 보기/ })).toBeNull();
    flush();

    const current = document.querySelector<HTMLElement>('.draw-cell[aria-current="true"]')!;
    // 4 + 4 = 8 — 오른쪽 위 모서리
    expect(current.style.gridRow).toBe('1');
    expect(current.style.gridColumn).toBe('5');
    expect(landedName()).not.toBe(first);
    expect(screen.getByRole('heading', { level: 3 }).textContent).toBe(landedName());
  });

  it('출발 칸에 서면 결과 없이 한 번 더 굴리게 한다', () => {
    open('board');
    // 4칸씩 네 번이면 16칸 — 출발 칸이다
    for (let i = 0; i < 3; i += 1) {
      fireEvent.click(i === 0 ? screen.getByRole('button', { name: '주사위 굴리기' }) : screen.getByRole('button', { name: /다른 곳 뽑기/ }));
      flush();
    }
    fireEvent.click(screen.getByRole('button', { name: /다른 곳 뽑기/ }));
    flush();
    expect(landedName()).toBe('출발');
    expect(screen.queryByRole('heading', { level: 3 })).toBeNull();
    expect(screen.getByText('출발 칸입니다. 한 번 더 굴려 주세요')).toBeTruthy();
    expect(screen.getByRole('button', { name: '주사위 굴리기' }).getAttribute('aria-disabled')).toBe('false');
  });
});

describe('뒤집어 둔 판', () => {
  it('굴리기 전에는 이름이 보이지 않고, 도착한 칸만 앞면이 드러난다', () => {
    open('board', { board: { faceDown: true } });
    expect(document.querySelectorAll('.draw-cell--hidden')).toHaveLength(15);
    expect(screen.queryByText(/^곳\d+$/)).toBeNull();

    fireEvent.click(screen.getByRole('button', { name: '주사위 굴리기' }));
    flush();
    // 열다섯 칸 가운데 하나만 드러났고, 그 이름이 결과다
    expect(document.querySelectorAll('.draw-cell--hidden')).toHaveLength(14);
    expect(screen.getByRole('heading', { level: 3 }).textContent).toBe(landedName());

    // 다시 굴려도 앞서 드러난 칸은 그대로다
    fireEvent.click(screen.getByRole('button', { name: /다른 곳 뽑기/ }));
    flush();
    expect(document.querySelectorAll('.draw-cell--hidden')).toHaveLength(13);
    expect(screen.getByRole('heading', { level: 3 }).textContent).toBe(landedName());
  });

  it('넓은 판(6×5)은 열여덟 칸이고, 결과는 말이 선 칸이다', () => {
    open('board', { board: { shape: { cols: 6, rows: 5 } } });
    expect(document.querySelectorAll('.draw-cell')).toHaveLength(18);
    fireEvent.click(screen.getByRole('button', { name: '주사위 굴리기' }));
    flush();
    const current = document.querySelector<HTMLElement>('.draw-cell[aria-current="true"]')!;
    // 0.5 는 4 다 — 아랫줄 다섯째 칸(여섯 칸 가운데)
    expect(current.style.gridRow).toBe('5');
    expect(current.style.gridColumn).toBe('5');
    expect(screen.getByRole('heading', { level: 3 }).textContent).toBe(landedName());

    // 한 바퀴를 넘겨도 칸에 놓인 것과 결과가 같은 셈을 쓴다 — 바퀴를 넘기면 놓이는 곳이 바뀌므로 판 크기가 어긋나면 여기서 갈린다
    for (let roll = 0; roll < 4; roll += 1) {
      fireEvent.click(screen.getByRole('button', { name: /다른 곳 뽑기/ }));
      flush();
      expect(screen.getByRole('heading', { level: 3 }).textContent).toBe(landedName());
    }
    // 4 × 5 = 20칸 — 열여덟 칸 판을 한 바퀴 돌아 둘째 칸
    const lapped = document.querySelector<HTMLElement>('.draw-cell[aria-current="true"]')!;
    expect(lapped.style.gridRow).toBe('5');
    expect(lapped.style.gridColumn).toBe('3');
  });

  it('앞 단계로 돌아가는 버튼이 있으면 장치 화면과 결과 화면 양쪽에 선다', () => {
    const onBack = vi.fn();
    open('board', { back: { label: '지역 다시 정하기', onClick: onBack } });
    fireEvent.click(screen.getByRole('button', { name: /지역 다시 정하기/ }));
    expect(onBack).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByRole('button', { name: '주사위 굴리기' }));
    flush();
    fireEvent.click(screen.getByRole('button', { name: /지역 다시 정하기/ }));
    expect(onBack).toHaveBeenCalledTimes(2);
  });
});

describe('후보가 바뀔 때', () => {
  const others: Place[] = Array.from({ length: 20 }, (_, i) => ({ id: 100 + i, title: `새곳${i}`, region: `구${i % 4}` }));
  const sheet = (items: Place[], onGo = vi.fn()) => (
    <DrawSheet<Place>
      device="board"
      label="관광지 뽑기"
      headline="주사위를 굴려 여행지를 정해 보세요"
      items={items}
      describe={(p) => ({ title: p.title, meta: p.region, image: null, badge: null })}
      group={(p) => p.region}
      caption={['지금 조건', '20곳']}
      goLabel="이곳 보기"
      againLabel="다른 곳 뽑기"
      onGo={onGo}
      onClose={() => {}}
      random={fixed}
    />
  );

  it('굴리는 도중 후보가 바뀌면 앞선 후보의 결과가 뜨지 않는다', () => {
    const view = render(sheet(places));
    fireEvent.click(screen.getByRole('button', { name: '주사위 굴리기' }));
    act(() => vi.advanceTimersByTime(300));
    view.rerender(sheet(others));
    flush();

    // 앞선 굴리기는 버려지고 새 판이 출발 칸에서 기다린다
    expect(screen.queryByRole('heading', { level: 3 })).toBeNull();
    expect(landedName()).toBe('출발');
    expect(screen.getByRole('button', { name: '주사위 굴리기' }).getAttribute('aria-disabled')).toBe('false');

    fireEvent.click(screen.getByRole('button', { name: '주사위 굴리기' }));
    flush();
    const title = screen.getByRole('heading', { level: 3 }).textContent;
    expect(title).toMatch(/^새곳/);
    expect(title).toBe(landedName());
  });

  it('결과가 떠 있을 때 후보가 바뀌면 결과를 거둔다', () => {
    const view = render(sheet(places));
    fireEvent.click(screen.getByRole('button', { name: '주사위 굴리기' }));
    flush();
    expect(screen.getByRole('heading', { level: 3 })).toBeTruthy();
    view.rerender(sheet(others));
    expect(screen.queryByRole('heading', { level: 3 })).toBeNull();
    expect(screen.queryByRole('button', { name: /이곳 보기/ })).toBeNull();
  });
});

describe('캡슐 기계', () => {
  it('기계가 돈 뒤 캡슐이 나와 열리고, 그 항목이 결과가 된다', () => {
    const { onGo } = open('capsule', { goLabel: '플레이', againLabel: '다른 게임 뽑기' });
    // 기계는 그림 한 장이다
    expect(document.querySelectorAll('.draw-gacha-art')).toHaveLength(1);
    fireEvent.click(screen.getByRole('button', { name: '캡슐 뽑기' }));
    expect(screen.queryByRole('button', { name: /플레이/ })).toBeNull();
    // 도는 동안에는 아직 나온 캡슐이 없다
    expect(document.querySelector('.draw-capsule-out')).toBeNull();

    act(() => vi.advanceTimersByTime(950));
    const out = document.querySelector<HTMLElement>('.draw-capsule-out')!;
    expect(out).toBeTruthy();
    flush();

    fireEvent.click(screen.getByRole('button', { name: /플레이/ }));
    const result = onGo.mock.calls[0][0] as Place;
    expect(screen.getByRole('heading', { level: 3 }).textContent).toBe(result.title);
    // 나온 캡슐은 그 항목의 묶음 색이다
    expect(out.dataset.tone).toBe(String(toneOf(result.region)));
  });

  it('그림 속 손잡이 자리를 눌러도 뽑힌다', () => {
    open('capsule', { goLabel: '플레이', againLabel: '다른 게임 뽑기' });
    fireEvent.click(document.querySelector('.draw-gacha-knob')!);
    flush();
    expect(screen.getByRole('button', { name: /플레이/ })).toBeTruthy();
  });
});

describe('선물 상자', () => {
  it('뚜껑이 열릴 때 올라온 이름과 결과가 같다', () => {
    open('giftbox', { goLabel: '상품 보기', againLabel: '다른 상품 뽑기' });
    fireEvent.click(screen.getByRole('button', { name: '상자 열기' }));
    expect(document.querySelector('.draw-gift-card')).toBeNull();

    act(() => vi.advanceTimersByTime(700));
    const shown = document.querySelector('.draw-gift-card')!.textContent;
    expect(shown).toMatch(/^곳\d+$/);
    flush();
    expect(screen.getByRole('heading', { level: 3 }).textContent).toBe(shown);
  });

  it('스무 번 열면 스무 개가 한 번씩 나온다', () => {
    const { onGo } = open('giftbox', { goLabel: '상품 보기', againLabel: '다른 상품 뽑기', random: Math.random });
    const seen = new Set<number>();
    for (let i = 0; i < places.length; i += 1) {
      fireEvent.click(i === 0 ? screen.getByRole('button', { name: '상자 열기' }) : screen.getByRole('button', { name: /다른 상품 뽑기/ }));
      flush();
      fireEvent.click(screen.getByRole('button', { name: /상품 보기/ }));
      seen.add((onGo.mock.calls.at(-1)![0] as Place).id);
    }
    expect(seen.size).toBe(places.length);
  });
});

describe('화면에 펼친 패널', () => {
  const panel = (onGo = vi.fn()) => (
    <DrawPanel<Place>
      device="board"
      label="관광지 뽑기"
      headline="주사위를 굴려 여행지를 정해 보세요"
      items={places}
      describe={(p) => ({ title: p.title, meta: p.region, image: null, badge: null })}
      group={(p) => p.region}
      caption={['지금 조건', '20곳']}
      goLabel="이곳 보기"
      againLabel="다른 곳 뽑기"
      onGo={onGo}
      random={fixed}
    />
  );

  it('들어오는 사람의 포커스를 가져가지 않고, 결과가 설 자리에 무엇이 나올지 적어 둔다', () => {
    render(panel());
    expect(document.activeElement).toBe(document.body);
    expect(screen.getByText('주사위를 굴리면 도착한 곳이 여기에 나옵니다')).toBeTruthy();
  });

  it('굴리면 적어 둔 한 줄이 결과로 바뀌고, 결과는 말이 선 칸이다', () => {
    render(panel());
    fireEvent.click(screen.getByRole('button', { name: '주사위 굴리기' }));
    flush();
    expect(screen.queryByText('주사위를 굴리면 도착한 곳이 여기에 나옵니다')).toBeNull();
    expect(screen.getByRole('heading', { level: 3 }).textContent).toBe(landedName());
    // 장치는 문서에 그대로 남아 있다 — 넓은 칸에서는 결과와 나란히 보이고, 좁은 칸에서는 스타일이 가린다
    expect(document.querySelector('.draw-cta')).not.toBeNull();
  });
});

describe('상태', () => {
  it('불러오는 중 · 실패 · 0건을 가른다', () => {
    const { unmount } = render(
      <DrawSheet<Place> device="board" label="관광지 뽑기" headline="" items={null} describe={() => ({ title: '', meta: '', image: null, badge: null })} caption={['', '']} goLabel="" againLabel="" onGo={() => {}} onClose={() => {}} />,
    );
    expect(screen.getByLabelText('불러오는 중')).toBeTruthy();
    expect(screen.queryByRole('button', { name: '주사위 굴리기' })).toBeNull();
    unmount();

    open('board', { items: [], error: false });
    expect(screen.getByText('지금은 뽑을 항목이 없습니다.')).toBeTruthy();
  });

  it('영문 화면은 영문 문구를 쓴다', () => {
    open('board', { lang: 'en' });
    expect(screen.getByRole('button', { name: 'Roll the dice' })).toBeTruthy();
    expect(landedName()).toBe('START');
  });
});
