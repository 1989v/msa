import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import AttractionAddress from '../AttractionAddress';

afterEach(() => { cleanup(); vi.restoreAllMocks(); });
describe('AttractionAddress', () => {
  it('copies the supplied address and reports success after writing', async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText } });
    render(<AttractionAddress address="서울 중구" modifiedAt="2026-12-01T00:00:00" lang="ko" />);
    fireEvent.click(screen.getByRole('button', { name: '주소 복사' }));
    await waitFor(() => expect(screen.getByRole('status')).toHaveTextContent('주소를 복사했습니다.'));
    expect(writeText).toHaveBeenCalledWith('서울 중구');
    expect(screen.getByText(/원천 정보 수정일 2026-12-01/)).toBeInTheDocument();
  });
  it('provides selectable English fallback if clipboard access fails', async () => {
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: vi.fn().mockRejectedValue(new Error('Denied')) } });
    render(<AttractionAddress address="Seoul" lang="en" />);
    fireEvent.click(screen.getByRole('button', { name: 'Copy address' }));
    expect(await screen.findByRole('textbox')).toHaveValue('Seoul');
    expect(screen.queryByRole('status')).not.toBeInTheDocument();
  });
  it('omits address actions when unknown and does not infer opening status', () => {
    render(<AttractionAddress address={null} modifiedAt="unknown" lang="ko" />);
    expect(screen.queryByRole('button')).not.toBeInTheDocument();
    expect(screen.getByText(/방문 전에 확인해 주세요/)).toBeInTheDocument();
    expect(screen.queryByText(/원천 정보 수정일/)).not.toBeInTheDocument();
  });
});
