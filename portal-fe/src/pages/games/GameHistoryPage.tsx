import { useMemo } from 'react';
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

const TEXT = {
  ko: {
    title: '플레이 기록',
    lead: '이 기기에서 최근에 플레이한 게임입니다.',
    empty: '아직 플레이한 게임이 없습니다.',
    browse: '게임 찾기',
    today: '오늘',
    yesterday: '어제',
  },
  en: {
    title: 'Play history',
    lead: 'Games you played recently on this device.',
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

/**
 * 플레이 기록 — 이 기기에 적어 둔 최근 플레이 목록과 게임별 랭킹.
 * 기록은 기기에만 있어 로그인하지 않아도 보이고, 다른 기기와는 이어지지 않는다.
 */
export default function GameHistoryPage() {
  useHeritageSurface();
  const lang: GameLang = useLocation().pathname.startsWith('/en') ? 'en' : 'ko';
  const T = TEXT[lang];
  const plays = useMemo(() => readRecentPlays(), []);
  useSeo({ title: T.title, lang, noindex: true }); // 개인 화면 — 색인 대상 아님

  return (
    <>
      <GameGNB lang={lang} />
      <div className="game-home game-history">
        <header className="gh-page-head">
          <h1>{T.title}</h1>
          <p>{T.lead}</p>
        </header>

        {plays.length === 0 ? (
          <div className="gh-empty">
            <p>{T.empty}</p>
            <Link className="gh-empty-link" to={gamePath(lang, '/games')}>
              {T.browse}
            </Link>
          </div>
        ) : (
          <ul className="gh-tiles gh-tiles--history">
            {plays.map((play) => (
              <li key={play.slug}>
                <GameTile game={play} lang={lang} overlay meta={playedLabel(play.playedAt, lang)} />
              </li>
            ))}
          </ul>
        )}

        {/* 기록이 있는 게임이 하나도 없으면 스스로 아무것도 그리지 않는다 */}
        <LeaderboardRail lang={lang} />

        <Footer lang={lang} />
      </div>
    </>
  );
}
