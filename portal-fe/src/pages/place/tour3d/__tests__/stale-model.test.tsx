import { render, screen, waitFor } from '@testing-library/react';
import { beforeEach, expect, it, vi } from 'vitest';
import DioramaCanvas from '../DioramaCanvas';
import sites from '../sites.json';
import { readPack } from '../diorama/container';
import type { Site } from '../types';

// The stage cannot draw without WebGL. Reading its first file is the part that fails here.
vi.mock('../diorama/stage', () => ({ Stage: { open: (_: HTMLElement, { urls, signal }: { urls: { base: string }; signal: AbortSignal }) => readPack(urls.base, signal) } }));

const answer = (status: number) => vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(null, { status })));
const show = () => render(<DioramaCanvas site={sites[0] as unknown as Site} selected="" onSelect={() => {}} english={false} season={0} hour={10} reset={0} fix={null} />);
const failure = '3D 모형을 불러오지 못했습니다.';
let asked = 0, reloads = true;
beforeEach(() => { asked = 0; });
window.addEventListener('vite:preloadError', (event) => { asked++; if (reloads) event.preventDefault(); });

it('reloads the page when the model file it names is gone', async () => {
  reloads = true; answer(404); show();
  await waitFor(() => expect(asked).toBe(1));
  expect(screen.queryByText(failure)).toBeNull();
});

it('says so when the page has just been reloaded and the file is still missing', async () => {
  reloads = false; answer(404); show();
  expect(await screen.findByText(failure)).toBeTruthy();
  expect(asked).toBe(1);
});

it('does not reload for a server that is down', async () => {
  reloads = true; answer(503); show();
  expect(await screen.findByText(failure)).toBeTruthy();
  expect(asked).toBe(0);
});
