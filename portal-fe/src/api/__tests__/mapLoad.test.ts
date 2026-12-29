import { afterEach, describe, expect, it, vi } from 'vitest';

const post = vi.hoisted(() => vi.fn());
vi.mock('axios', () => ({ default: { create: () => ({ post, get: vi.fn() }) } }));
import { acquireMapLoad } from '../placeApi';

afterEach(() => post.mockReset());

describe('acquireMapLoad', () => {
  it.each(['NAVER', 'OPEN', 'NONE'])('사람 확인 값을 실어 묻고 서버의 답 %s 를 그대로 따르며, 기다리는 시간을 둔다', async (map) => {
    post.mockResolvedValue({ data: { success: true, data: { map } } });
    expect(await acquireMapLoad('token')).toBe(map);
    expect(post).toHaveBeenCalledWith('/api/v1/place/maps/loads', { visitorToken: 'token' }, { timeout: expect.any(Number), signal: undefined });
  });
  // 게이트웨이는 업스트림이 죽으면 200 에 빈 본문을 준다
  it.each([['빈 본문', { data: '' }], ['실패 응답', { data: { success: false, data: null } }], ['모르는 값', { data: { success: true, data: { map: 'GOOGLE' } } }]])('%s 이면 무료 지도를 고른다', async (_name, response) => {
    post.mockResolvedValue(response);
    expect(await acquireMapLoad()).toBe('OPEN');
  });
  it('시간 초과 · 429 · 5xx 면 무료 지도를 고른다', async () => {
    post.mockRejectedValue(new Error('timeout'));
    expect(await acquireMapLoad()).toBe('OPEN');
  });
});
