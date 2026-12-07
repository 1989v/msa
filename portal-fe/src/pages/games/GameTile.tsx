import { useState, type ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { Play, Star } from 'lucide-react';
import { displayTitle, genreLabel, type GameLang, type GameSummary } from '../../api/gameApi';
import { gamePath } from '../../seo/copy.mjs';
import { starsFromHalves } from './StarRating';

/** 표지와 이름만 있으면 그릴 수 있다 — 목록에서 받은 게임과 이 기기에 적어 둔 최근 플레이가 같이 쓴다 */
export interface TileGame {
  slug: string;
  title: string;
  titleEn: string | null;
  thumbnailUrl: string;
}

/** 이름 아래 한 줄 — 평가가 있으면 별과 점수, 없으면 장르 */
export function TileRating({ game, lang }: { game: GameSummary; lang: GameLang }) {
  if (game.ratingCount > 0) {
    return (
      <span className="gh-rating" aria-label={`${lang === 'en' ? 'Rating' : '평점'} ${starsFromHalves(game.ratingAvg).toFixed(1)}`}>
        <Star size={14} aria-hidden="true" />
        {starsFromHalves(game.ratingAvg).toFixed(1)}
      </span>
    );
  }
  return genreLabel(game.genre, lang);
}

/**
 * 게임 홈의 작은 카드 — 표지, 이름, 그 아래 한 줄. 카드 전체가 그 게임 화면으로 가는 링크다.
 * 목록 화면의 큰 카드(GameCard)와 달리 태그·플레이 수·찜 단추·베타 표시를 싣지 않는다.
 */
export default function GameTile({
  game,
  lang,
  badge,
  meta,
  overlay = false,
  cta,
}: {
  game: TileGame;
  lang: GameLang;
  /** 표지 왼쪽 위 딱지 */
  badge?: string;
  /** 이름 아래 한 줄 */
  meta?: ReactNode;
  /** 표지 오른쪽 아래에 재생 표시를 얹는다 */
  overlay?: boolean;
  /** 카드 아래에 단추 모양으로 적는 문구 — 누르는 곳은 카드 전체다 */
  cta?: string;
}) {
  const title = displayTitle(game, lang);
  const [thumbFailed, setThumbFailed] = useState(false);
  const showThumb = game.thumbnailUrl !== '' && !thumbFailed;
  return (
    <Link className="gh-tile" to={gamePath(lang, `/games/${game.slug}`)} viewTransition>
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
      {cta && (
        <span className="gh-tile-cta">
          <Play size={12} aria-hidden="true" />
          {cta}
        </span>
      )}
    </Link>
  );
}
