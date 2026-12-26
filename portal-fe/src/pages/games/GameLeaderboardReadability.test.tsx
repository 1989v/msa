import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fetchLeaderboard, type GameLang, type ScoreEntry } from '../../api/gameApi';
import GameLeaderboard from './GameLeaderboard';

vi.mock('../../api/gameApi', () => ({ fetchLeaderboard: vi.fn() }));
vi.mock('../../game-profile/profileStore', () => ({
  useGameProfile: () => ({ profile: null, revision: 0 }),
}));

const entry = (rank: unknown, nickname: unknown, score: unknown): ScoreEntry => ({
  playerId: `player-${String(nickname)}`,
  rank,
  nickname,
  score,
  detail: null,
} as ScoreEntry);

function serve(rows: ScoreEntry[]) {
  vi.mocked(fetchLeaderboard).mockImplementation((_slug, track, _limit, period) =>
    Promise.resolve(track === 'BASE' && period === 'ALL_TIME' ? rows : []));
}

function renderBoard(lang: GameLang = 'ko', pageSize?: number) {
  return render(<GameLeaderboard slug="test-game" lang={lang} scoreBoards={[]} reloadToken={0} pageSize={pageSize} />);
}

describe('leaderboard readability', () => {
  beforeEach(() => vi.resetAllMocks());
  afterEach(() => vi.clearAllMocks());

  it.each([
    ['ko', '공동', '다음 순위', '랭킹 · 전체 · 무강화'],
    ['en', 'Tied', 'Lower ranks', 'Leaderboard · All time · No upgrades'],
  ] as const)('marks server ties across pages in %s without sorting or renumbering', async (lang, tied, next, label) => {
    serve([
      entry(2, 'First from server', 700),
      entry(2, 'Second from server', 900),
      entry(8, 'Third from server', 900),
    ]);
    renderBoard(lang, 1);

    const table = await screen.findByRole('table', { name: label });
    expect(within(table).getByText('First from server')).toBeInTheDocument();
    expect(within(table).getAllByRole('cell')[0]).toHaveTextContent(`${tied} 2`);
    expect(within(table).getByText('700')).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: next }));
    expect(within(table).getByText('Second from server')).toBeInTheDocument();
    expect(within(table).getAllByRole('cell')[0]).toHaveTextContent(`${tied} 2`);

    fireEvent.click(screen.getByRole('button', { name: next }));
    expect(within(table).getByText('Third from server')).toBeInTheDocument();
    expect(within(table).getAllByRole('cell')[0]).toHaveTextContent(/^8$/);
    expect(within(table).queryByText(tied)).not.toBeInTheDocument();
    expect(screen.getByRole('status')).toHaveTextContent('3–3');
    expect(fetchLeaderboard).toHaveBeenCalledTimes(4);
  });

  it.each([
    ['ko', '순위 없음', '이름 없음', '점수 없음'],
    ['en', 'No rank', 'No name', 'No score'],
  ] as const)('distinguishes absent values from a zero score in %s', async (lang, rank, player, score) => {
    serve([entry(null, null, null), entry(undefined, '   ', undefined), entry(3, 'Zero player', 0)]);
    renderBoard(lang);

    const table = await screen.findByRole('table');
    expect(within(table).getAllByText(rank)).toHaveLength(2);
    expect(within(table).getAllByText(player)).toHaveLength(2);
    expect(within(table).getAllByText(score)).toHaveLength(2);
    expect(within(table).getByText('0')).toBeInTheDocument();
    expect(within(table).getByText('Zero player')).toBeInTheDocument();
  });

  it('does not invent ranks or ties for invalid repeated ranks and non-finite scores', async () => {
    serve([
      entry(0, 'A', Number.NaN), entry(0, 'B', Number.POSITIVE_INFINITY),
      entry(-1, 'C', Number.NEGATIVE_INFINITY), entry(1.5, 'D', 25),
      entry(Number.NaN, 'E', -5),
    ]);
    renderBoard();

    const table = await screen.findByRole('table');
    expect(within(table).getAllByText('순위 없음')).toHaveLength(5);
    expect(within(table).getAllByText('점수 없음')).toHaveLength(3);
    expect(within(table).getByText('-5')).toBeInTheDocument();
    expect(within(table).queryByText('공동')).not.toBeInTheDocument();
  });

  it('gives the table mode context and column headers without changing score formatting', async () => {
    serve([entry(1, 'Player', 12345)]);
    render(<GameLeaderboard slug="test-game" lang="en" scoreBoards={[
      { key: 'water', name: '물 막기', nameEn: 'Water' },
    ]} reloadToken={0} />);

    const table = await screen.findByRole('table', { name: 'Leaderboard · Water · All time · No upgrades' });
    const headers = within(table).getAllByRole('columnheader');
    expect(headers.map((header) => header.textContent)).toEqual(['Rank', 'Player', 'Score']);
    for (const header of headers) expect(header).toHaveAttribute('scope', 'col');
    expect(within(table).getByText('12,345')).toBeInTheDocument();
  });

  it.each([
    ['ko', '랭킹 불러오는 중…', '랭킹을 불러오지 못했습니다.', '다시 시도', '새로고침'],
    ['en', 'Loading the leaderboard…', 'Could not load the leaderboard.', 'Try again', 'Refresh'],
  ] as const)('announces failure and retry loading before recovering in %s', async (lang, loading, error, retry, refresh) => {
    vi.mocked(fetchLeaderboard).mockRejectedValue(new Error('offline'));
    renderBoard(lang);

    expect(await screen.findByRole('alert')).toHaveTextContent(error);
    expect(screen.queryByRole('table')).not.toBeInTheDocument();
    expect(screen.queryByText(lang === 'ko' ? '아직 기록이 없습니다' : 'No records yet')).not.toBeInTheDocument();

    let resolveRetry!: (rows: ScoreEntry[]) => void;
    const pending = new Promise<ScoreEntry[]>((resolve) => { resolveRetry = resolve; });
    vi.mocked(fetchLeaderboard).mockImplementation((_slug, track, _limit, period) =>
      track === 'BASE' && period === 'ALL_TIME' ? pending : Promise.resolve([]));
    fireEvent.click(screen.getByRole('button', { name: retry }));

    expect(screen.getByRole('status')).toHaveTextContent(loading);
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    const refreshButton = screen.getByRole('button', { name: refresh });
    expect(refreshButton).toBeDisabled();
    expect(refreshButton).toHaveAttribute('aria-busy', 'true');
    fireEvent.click(refreshButton);
    expect(fetchLeaderboard).toHaveBeenCalledTimes(8);

    resolveRetry([entry(1, 'Recovered player', 0)]);
    expect(await screen.findByRole('table')).toHaveTextContent('Recovered player');
    await waitFor(() => expect(refreshButton).toBeEnabled());
    expect(refreshButton).toHaveAttribute('aria-busy', 'false');
    expect(screen.queryByRole('status')).not.toBeInTheDocument();
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
  });
});
