import { useState, type ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { gameReturnState } from './gameReturn';
import { Play, Star } from 'lucide-react';
import { displayTitle, type GameLang, type GameSummary } from '../../api/gameApi';
import { gamePath } from '../../seo/copy.mjs';
import { starsFromHalves } from './StarRating';

/** 표지와 이름만 있으면 그릴 수 있다 — 목록에서 받은 게임과 이 기기에 적어 둔 최근 플레이가 같이 쓴다 */
export interface TileGame {
  slug: string;
  title: string;
  titleEn: string | null;
  thumbnailUrl: string;
}

const COUNT_FORMAT = { ko: new Intl.NumberFormat('ko-KR'), en: new Intl.NumberFormat('en-US') };
const SHORT_COUNT_FORMAT = {
  ko: new Intl.NumberFormat('ko-KR', { notation: 'compact', maximumFractionDigits: 1 }),
  en: new Intl.NumberFormat('en-US', { notation: 'compact', maximumFractionDigits: 1 }),
};

/** 이름 아래 한 줄 — 왼쪽에 평점(평가가 없으면 비운다), 오른쪽에 플레이 수를 짧게(1.2천) 적는다 */
export function TileStats({ game, lang, children }: { game: GameSummary; lang: GameLang; children?: ReactNode }) {
  const stars = starsFromHalves(game.ratingAvg).toFixed(1);
  const plays = lang === 'en' ? `${COUNT_FORMAT.en.format(game.playCount)} plays` : `플레이 ${COUNT_FORMAT.ko.format(game.playCount)}회`;
  return (
    <>
      {game.ratingCount > 0 && (
        <span className="gh-rating" aria-label={`${lang === 'en' ? 'Rating' : '평점'} ${stars}`}>
          <Star size={14} aria-hidden="true" />
          {stars}
        </span>
      )}
      {children}
      <span className="gh-plays" aria-label={plays}>
        <Play size={12} aria-hidden="true" />
        {SHORT_COUNT_FORMAT[lang].format(game.playCount)}
      </span>
    </>
  );
}

/**
 * 게임 홈과 목록의 작은 카드 — 표지, 이름, 그 아래 한 줄. 카드 전체가 그 게임 화면으로 가는 링크다.
 * 표지 왼쪽 위에는 NEW·BETA 같은 딱지, 오른쪽 위에는 장르를 얹는다. 태그는 싣지 않는다.
 */
export default function GameTile({
  game,
  lang,
  badge,
  corner,
  meta,
  overlay = false,
  cta,
}: {
  game: TileGame;
  lang: GameLang;
  /** 표지 왼쪽 위 딱지 */
  badge?: string;
  /** 표지 오른쪽 위 딱지 — 장르 */
  corner?: string;
  /** 이름 아래 한 줄 */
  meta?: ReactNode;
  /** 표지 오른쪽 아래에 재생 표시를 얹는다 */
  overlay?: boolean;
  /** 카드 아래에 단추 모양으로 적는 문구 — 누르는 곳은 카드 전체다 */
  cta?: string;
}) {
  const location = useLocation();
  const title = displayTitle(game, lang);
  const [thumbFailed, setThumbFailed] = useState(false);
  const showThumb = game.thumbnailUrl !== '' && !thumbFailed;
  return (
    <Link className="gh-tile" to={gamePath(lang, `/games/${game.slug}`)} state={gameReturnState(location)} viewTransition>
      <span className="gh-tile-cover">
        {showThumb ? (
          <img src={game.thumbnailUrl} alt="" loading="lazy" decoding="async" onError={() => setThumbFailed(true)} />
        ) : (
          <span className="gh-tile-initial" aria-hidden="true">
            {title.slice(0, 1)}
          </span>
        )}
        {badge && <span className="gh-tile-badge">{badge}</span>}
        {overlay && (
          <span className="gh-tile-play" aria-hidden="true">
            <Play size={12} />
          </span>
        )}
      </span>
      <span className="gh-tile-title">{title}</span>
      {meta !== undefined && <span className="gh-tile-meta">{meta}</span>}
      {/* 이름보다 뒤에 둬서 링크 이름이 게임 이름으로 시작한다. 자리는 CSS 가 표지 오른쪽 위로 옮긴다 */}
      {corner && <span className="gh-tile-corner">{corner}</span>}
      {cta && (
        <span className="gh-tile-cta">
          <Play size={12} aria-hidden="true" />
          {cta}
        </span>
      )}
    </Link>
  );
}
