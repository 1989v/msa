import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import SharePanel from '../SharePanel';

const SHORT = 'https://1989v.com/g/5mZiq85';
const CANONICAL = 'https://game.1989v.com/games/abyssal-crown';

let writeText: ReturnType<typeof vi.fn>;
let share: ReturnType<typeof vi.fn> | undefined;
let canShare: ReturnType<typeof vi.fn> | undefined;

beforeEach(() => {
  writeText = vi.fn().mockResolvedValue(undefined);
  share = undefined;
  canShare = undefined;
  window.history.replaceState(null, '', '/');
  Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText } });
  Object.defineProperty(navigator, 'share', { configurable: true, get: () => share });
  Object.defineProperty(navigator, 'canShare', { configurable: true, get: () => canShare });
  vi.spyOn(window, 'prompt').mockReturnValue(null);
});

afterEach(() => {
  vi.restoreAllMocks();
});

function externalHrefs() {
  return {
    x: screen.getByRole('link', { name: /^X/ }).getAttribute('href') ?? '',
    linkedIn: screen.getByRole('link', { name: /^LinkedIn/ }).getAttribute('href') ?? '',
  };
}

function expectSelectedLink(value = SHORT, label = '공유 링크') {
  const input = screen.getByRole('textbox', { name: label }) as HTMLInputElement;
  expect(input).toHaveValue(value);
  expect(input).toHaveAttribute('readonly');
  expect(input).toHaveFocus();
  expect(input.selectionStart).toBe(0);
  expect(input.selectionEnd).toBe(value.length);
  return input;
}

describe('SharePanel — explicit actions and manual fallback', () => {
  it('does not share, copy, prompt, or record analytics on mount or rerender', () => {
    share = vi.fn().mockResolvedValue(undefined);
    const onShare = vi.fn();
    const { rerender } = render(<SharePanel shortUrl={SHORT} title="First" onShare={onShare} />);
    rerender(<SharePanel shortUrl={CANONICAL} title="Second" onShare={onShare} />);

    expect(share).not.toHaveBeenCalled();
    expect(writeText).not.toHaveBeenCalled();
    expect(window.prompt).not.toHaveBeenCalled();
    expect(onShare).not.toHaveBeenCalled();
    expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
  });

  it('opens a labeled, selectable link for unsupported native share and Escape restores trigger focus', async () => {
    const onShare = vi.fn();
    render(<SharePanel shortUrl={SHORT} title="Example" onShare={onShare} channels={['share']} />);
    const trigger = screen.getByRole('button', { name: '공유' });

    await userEvent.click(trigger);

    expectSelectedLink();
    expect(writeText).not.toHaveBeenCalled();
    expect(window.prompt).not.toHaveBeenCalled();
    expect(onShare.mock.calls).toEqual([['share']]);
    await userEvent.click(trigger);
    expectSelectedLink();
    expect(onShare.mock.calls).toEqual([['share'], ['share']]);
    await userEvent.keyboard('{Escape}');
    expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
    expect(trigger).toHaveFocus();
  });

  it('checks native capability with the same payload and exposes the link when unsupported', async () => {
    share = vi.fn().mockResolvedValue(undefined);
    canShare = vi.fn().mockReturnValue(false);
    render(<SharePanel shortUrl={SHORT} title="Example" />);

    await userEvent.click(screen.getByRole('button', { name: '공유' }));

    expect(canShare).toHaveBeenCalledWith({ title: 'Example', url: SHORT });
    expect(share).not.toHaveBeenCalled();
    expectSelectedLink();
    expect(writeText).not.toHaveBeenCalled();
    expect(window.prompt).not.toHaveBeenCalled();
  });

  it('opens native share successfully without a fallback or clipboard write', async () => {
    share = vi.fn().mockResolvedValue(undefined);
    canShare = vi.fn().mockReturnValue(true);
    render(<SharePanel shortUrl={SHORT} title="Example" />);

    await userEvent.click(screen.getByRole('button', { name: '공유' }));

    expect(share).toHaveBeenCalledWith({ title: 'Example', url: SHORT });
    expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
    expect(writeText).not.toHaveBeenCalled();
    expect(window.prompt).not.toHaveBeenCalled();
  });

  it('keeps a user cancellation quiet', async () => {
    share = vi.fn().mockRejectedValue(new DOMException('Cancelled', 'AbortError'));
    const onShare = vi.fn();
    render(<SharePanel shortUrl={SHORT} title="Example" onShare={onShare} />);

    await userEvent.click(screen.getByRole('button', { name: '공유' }));

    expect(share).toHaveBeenCalledOnce();
    expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    expect(writeText).not.toHaveBeenCalled();
    expect(window.prompt).not.toHaveBeenCalled();
    expect(onShare.mock.calls).toEqual([['share']]);
  });

  it('exposes the selected link after a native-share failure without copying it', async () => {
    share = vi.fn().mockRejectedValue(new DOMException('Denied', 'NotAllowedError'));
    render(<SharePanel shortUrl={SHORT} title="Example" />);

    await userEvent.click(screen.getByRole('button', { name: '공유' }));

    expectSelectedLink();
    expect(writeText).not.toHaveBeenCalled();
    expect(window.prompt).not.toHaveBeenCalled();
  });

  it('exposes an English manual link after clipboard failure and Close restores focus', async () => {
    writeText.mockRejectedValue(new Error('Clipboard unavailable'));
    const onShare = vi.fn();
    render(<SharePanel shortUrl={SHORT} title="Example" lang="en" onShare={onShare} channels={['copy']} />);
    const trigger = screen.getByRole('button', { name: 'Copy link' });

    await userEvent.click(trigger);

    expectSelectedLink(SHORT, 'Share link');
    expect(writeText).toHaveBeenCalledTimes(1);
    expect(writeText).toHaveBeenCalledWith(SHORT);
    expect(window.prompt).not.toHaveBeenCalled();
    expect(onShare.mock.calls).toEqual([['copy']]);
    await userEvent.click(screen.getByRole('button', { name: 'Close' }));
    expect(screen.queryByRole('textbox')).not.toBeInTheDocument();
    expect(trigger).toHaveFocus();
  });

  it('announces copy success through a status region and clears it when the target changes', async () => {
    const { rerender } = render(<SharePanel shortUrl={SHORT} title="Example" />);

    await userEvent.click(screen.getByRole('button', { name: '링크 복사' }));

    expect(await screen.findByRole('status')).toHaveTextContent('링크를 복사했습니다.');
    rerender(<SharePanel shortUrl={CANONICAL} title="Example" />);
    await waitFor(() => expect(screen.getByRole('status')).toBeEmptyDOMElement());
    expect(screen.getByRole('button', { name: '링크 복사' })).toBeInTheDocument();
  });

  it('clears manual fallback when the target changes instead of leaving an old link selected', async () => {
    const { rerender } = render(<SharePanel shortUrl={SHORT} title="Example" />);
    await userEvent.click(screen.getByRole('button', { name: '공유' }));
    expectSelectedLink();

    rerender(<SharePanel shortUrl={CANONICAL} title="Example" />);

    await waitFor(() => expect(screen.queryByRole('textbox')).not.toBeInTheDocument());
    expect(writeText).not.toHaveBeenCalled();
  });

  it('retains public channel restrictions and announces external links opening a new window', () => {
    const { rerender } = render(<SharePanel shortUrl={SHORT} title="Example" channels={['copy']} />);
    expect(screen.queryByRole('button', { name: '공유' })).not.toBeInTheDocument();
    expect(screen.queryByRole('link')).not.toBeInTheDocument();

    rerender(<SharePanel shortUrl={SHORT} title="Example" lang="en" channels={['x', 'linkedin']} />);

    expect(screen.queryByRole('button')).not.toBeInTheDocument();
    for (const name of ['X (new window)', 'LinkedIn (new window)']) {
      const link = screen.getByRole('link', { name });
      expect(link).toHaveAttribute('target', '_blank');
      expect(link).toHaveAttribute('rel', 'noopener noreferrer');
    }
  });
});

describe('SharePanel — 단축 주소가 있을 때', () => {
  it('복사·외부 공유 링크가 모두 단축 주소를 쓴다', async () => {
    render(<SharePanel shortUrl={SHORT} url={CANONICAL} title="심연의 왕관" />);

    await userEvent.click(screen.getByRole('button', { name: '링크 복사' }));

    expect(writeText).toHaveBeenCalledWith(SHORT);
    expect(await screen.findByRole('button', { name: '복사됨' })).toBeInTheDocument();
    const { x, linkedIn } = externalHrefs();
    expect(x).toContain(`url=${encodeURIComponent(SHORT)}`);
    expect(linkedIn).toContain(`url=${encodeURIComponent(SHORT)}`);
    expect(x).not.toContain(encodeURIComponent(CANONICAL));
  });

  it('Web Share 가 있으면 단축 주소를 넘긴다', async () => {
    share = vi.fn().mockResolvedValue(undefined);
    render(<SharePanel shortUrl={SHORT} url={CANONICAL} title="심연의 왕관" />);

    await userEvent.click(screen.getByRole('button', { name: '공유' }));

    expect(share).toHaveBeenCalledWith({ title: '심연의 왕관', url: SHORT });
    expect(writeText).not.toHaveBeenCalled();
  });
});

describe('SharePanel — 단축 주소가 없을 때', () => {
  it('null 이면 넘긴 주소(canonical)로 대신한다', async () => {
    render(<SharePanel shortUrl={null} url={CANONICAL} title="심연의 왕관" />);

    await userEvent.click(screen.getByRole('button', { name: '링크 복사' }));

    expect(writeText).toHaveBeenCalledWith(CANONICAL);
    expect(externalHrefs().x).toContain(`url=${encodeURIComponent(CANONICAL)}`);
  });

  it('주소도 안 넘기면 현재 페이지 주소를 복사·공유한다', async () => {
    window.history.replaceState(null, '', '/attractions/126508');
    const here = window.location.href;
    render(<SharePanel title="경복궁" />);

    await userEvent.click(screen.getByRole('button', { name: '링크 복사' }));
    expect(writeText).toHaveBeenCalledWith(here);

    await userEvent.click(screen.getByRole('button', { name: '공유' }));
    expect(await screen.findByRole('textbox', { name: '공유 링크' })).toHaveValue(here);
    expect(writeText).toHaveBeenCalledTimes(1);
  });
});

describe('SharePanel — 영문 화면', () => {
  it('버튼 이름이 영문이다', () => {
    render(<SharePanel shortUrl={SHORT} title="Gyeongbokgung" lang="en" />);

    expect(screen.getByRole('group', { name: 'Share' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Copy link' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Share' })).toBeInTheDocument();
  });
});

describe('SharePanel — 채널 고르기', () => {
  it('channels 를 안 주면 넷 다 보인다 — 기존 호출처는 그대로다', () => {
    render(<SharePanel shortUrl={SHORT} title="심연의 왕관" />);

    expect(screen.getByRole('button', { name: '링크 복사' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: '공유' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /^X/ })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /^LinkedIn/ })).toBeInTheDocument();
  });

  it("['copy','share'] 면 X·LinkedIn 링크가 없다", () => {
    render(<SharePanel shortUrl={SHORT} title="부산 2박" channels={['copy', 'share']} />);

    expect(screen.getByRole('button', { name: '링크 복사' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: '공유' })).toBeInTheDocument();
    expect(screen.queryAllByRole('link')).toHaveLength(0);
  });

  it('onShare 는 누른 채널 이름을 채널마다 한 번 받는다', async () => {
    share = vi.fn().mockResolvedValue(undefined);
    const onShare = vi.fn();
    render(<SharePanel shortUrl={SHORT} title="심연의 왕관" onShare={onShare} />);

    await userEvent.click(screen.getByRole('button', { name: '링크 복사' }));
    await userEvent.click(screen.getByRole('button', { name: '공유' }));
    await userEvent.click(screen.getByRole('link', { name: /^X/ }));
    await userEvent.click(screen.getByRole('link', { name: /^LinkedIn/ }));

    expect(onShare.mock.calls).toEqual([['copy'], ['share'], ['x'], ['linkedin']]);
  });
});
