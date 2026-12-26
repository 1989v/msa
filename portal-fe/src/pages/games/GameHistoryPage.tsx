import { useState, useSyncExternalStore } from 'react';
import { getUserId } from '../../auth/auth';
import { Link, useLocation } from 'react-router-dom';
import type { GameLang } from '../../api/gameApi';
import { gamePath } from '../../seo/copy.mjs';
import { useSeo } from '../../seo/useSeo';
import { useHeritageSurface } from '../../hooks/useHeritageSurface';
import Footer from '../../components/Footer';
import GameGNB from './GameGNB';
import GameTile from './GameTile';
import LeaderboardRail from './LeaderboardRail';
import { readRecentPlays } from './recentPlays';
import './Games.css';
import './GameHome.css';
import './GameHistoryFinder.css';

const TEXT = {
  ko: {
    title: '플레이 기록',
    lead: '이 기기를 함께 쓰는 사람들의 최근 플레이 기록입니다. 계정별 기록은 아닙니다.',
    search: '플레이 기록에서 게임 이름 검색',
    clear: '검색어 지우기',
    noMatches: '검색한 게임이 기록에 없습니다.',
    failed: '플레이 기록을 불러오지 못했습니다.',
    retry: '다시 불러오기',
    replay: '다시 플레이',
    recent: '최근 플레이 순',
    empty: '아직 플레이한 게임이 없습니다.',
    browse: '게임 찾기',
    today: '오늘',
    yesterday: '어제',
  },
  en: {
    title: 'Play history',
    lead: 'Recent plays shared by everyone using this device, not account history.',
    search: 'Search game names in play history',
    clear: 'Clear search',
    noMatches: 'No games in your history match your search.',
    failed: 'Could not load play history.',
    retry: 'Try again',
    replay: 'Play again',
    recent: 'Most recently played first',
    empty: 'You have not played a game yet.',
    browse: 'Browse games',
    today: 'Today',
    yesterday: 'Yesterday',
  },
} as const;

const DAY = 86_400_000;

/** 오늘 · 어제 · 그 전은 날짜 */
function playedLabel(playedAt: number, lang: GameLang, now: number = Date.now()): string {
  const startOfToday = new Date(now).setHours(0, 0, 0, 0);
  if (playedAt >= startOfToday) return TEXT[lang].today;
  if (playedAt >= startOfToday - DAY) return TEXT[lang].yesterday;
  return new Date(playedAt).toLocaleDateString(lang === 'en' ? 'en-US' : 'ko-KR', { month: 'short', day: 'numeric' });
}

function subscribeOwner(listener: () => void) {
  window.addEventListener('portal-auth-changed', listener);
  window.addEventListener('storage', listener);
  window.addEventListener('focus', listener);
  return () => {
    window.removeEventListener('portal-auth-changed', listener);
    window.removeEventListener('storage', listener);
    window.removeEventListener('focus', listener);
  };
}

function ownerSnapshot() {
  try { return getUserId() ?? 'guest'; } catch { return 'unavailable'; }
}

function loadHistory() {
  try {
    // The shared reader intentionally turns storage failures into an empty list.
    // Probe only its key here so this page can offer a retry without changing it.
    const raw = localStorage.getItem('game_recent');
    if (raw !== null && !Array.isArray(JSON.parse(raw))) throw new Error('Invalid history');
    return { plays: readRecentPlays(), failed: false };
  } catch {
    return { plays: [], failed: true };
  }
}

/**
 * 플레이 기록 — 이 기기에 적어 둔 최근 플레이 목록과 게임별 랭킹.
 * 기록은 기기에만 있어 로그인하지 않아도 보이고, 다른 기기와는 이어지지 않는다.
 */
export default function GameHistoryPage() {
  useHeritageSurface();
  const lang: GameLang = useLocation().pathname.startsWith('/en') ? 'en' : 'ko';
  const T = TEXT[lang];
  const owner = useSyncExternalStore(subscribeOwner, ownerSnapshot, () => 'guest');
  useSeo({ title: T.title, lang, noindex: true }); // 개인 화면 — 색인 대상 아님

  return (
    <>
      <GameGNB lang={lang} />
      <div className="game-home game-history">
        <header className="gh-page-head">
          <h1>{T.title}</h1>
          <p>{T.lead}</p>
        </header>

        <HistoryFinder key={`history:${owner}`} lang={lang} />

        {/* 기록이 있는 게임이 하나도 없으면 스스로 아무것도 그리지 않는다 */}
        <LeaderboardRail key={`leaderboard:${owner}`} lang={lang} />

        <Footer lang={lang} />
      </div>
    </>
  );
}

function HistoryFinder({ lang }: { lang: GameLang }) {
  const T = TEXT[lang];
  const [{ plays, failed }, setHistory] = useState(loadHistory);
  const [query, setQuery] = useState('');
  const term = query.trim().toLocaleLowerCase();
  const filtered = plays.filter(play => [play.title, play.titleEn ?? ''].some(title => title.toLocaleLowerCase().includes(term)));
  return (
    <section className="history-finder" aria-label={T.title}>
      {failed ? (
        <div className="gh-empty" role="alert">
          <p>{T.failed}</p>
          <button type="button" onClick={() => setHistory(loadHistory())}>{T.retry}</button>
        </div>
      ) : plays.length === 0 ? (
          <div className="gh-empty">
            <p>{T.empty}</p>
            <Link className="gh-empty-link" to={gamePath(lang, '/games')}>
              {T.browse}
            </Link>
          </div>
        ) : (
          <>
            <div className="history-finder-controls">
              <label htmlFor="history-game-query">{T.search}</label>
              <div className="history-finder-search">
                <input id="history-game-query" type="search" value={query} onChange={event => setQuery(event.target.value)} />
                {query && <button type="button" onClick={() => setQuery('')}>{T.clear}</button>}
              </div>
            </div>
            <p className="history-finder-status" role="status">{filtered.length === 0 ? T.noMatches : T.recent}</p>
          <ul className="gh-tiles gh-tiles--history">
            {filtered.map((play) => (
              <li key={play.slug}>
                <GameTile game={play} lang={lang} overlay cta={T.replay} meta={playedLabel(play.playedAt, lang)} />
              </li>
            ))}
          </ul>
          </>
        )}
    </section>
  );
}
