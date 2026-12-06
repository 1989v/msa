import { useState } from 'react';
import { Link } from 'react-router-dom';
import { displayTitle, genreLabel, getGameLang, isBeta, type GameLang, type GameSummary } from '../../api/gameApi';
import { gamePath } from '../../seo/copy.mjs';
import FavoriteButton from '../../components/favorite/FavoriteButton';
import { StarRating, starsFromHalves } from './StarRating';

/** 표지 색상 — 그림이 없는 게임의 바탕. 어두운 붉은 계열은 쓰지 않는다(검붉게 보인다) */
const COVER_HUES = [245, 180, 145, 210, 300, 75];

function coverHue(slug: string): number {
  let hash = 0;
  for (let i = 0; i < slug.length; i++) hash = (hash * 31 + slug.charCodeAt(i)) | 0;
  return COVER_HUES[Math.abs(hash) % COVER_HUES.length];
}

export default function GameCard({ game, lang }: { game: GameSummary; lang?: GameLang }) {
  const hue = coverHue(game.slug);
  const gameLang = lang ?? getGameLang();
  const title = displayTitle(game, gameLang);
  // 썸네일 로드 실패 시 기존 그라디언트 + 이니셜 커버로 폴백
  const [thumbFailed, setThumbFailed] = useState(false);
  const showThumb = !!game.thumbnailUrl && !thumbFailed;
  return (
    <Link to={gamePath(gameLang, `/games/${game.slug}`)} className="game-card" viewTransition>
      <div
        className="game-card-cover"
        style={{
          background: `linear-gradient(135deg, oklch(0.34 0.09 ${hue}), oklch(0.22 0.05 ${(hue + 40) % 360}))`,
        }}
      >
        {showThumb ? (
          <img
            className="game-card-thumb"
            src={game.thumbnailUrl}
            alt={`${title} ${gameLang === 'en' ? 'game screenshot' : '게임 스크린샷'}`}
            loading="lazy"
            onError={() => setThumbFailed(true)}
          />
        ) : (
          <span className="game-card-initial" aria-hidden>
            {title.slice(0, 1)}
          </span>
        )}
        {isBeta(game) && <span className="game-badge-beta">BETA</span>}
        {/* 찜 — 카드 링크 안에 앉지만 클릭은 버튼이 삼킨다 (ADR-0074) */}
        <span className="game-card-favorite">
          <FavoriteButton type="GAME" targetKey={game.slug} compact />
        </span>
      </div>
      <div className="game-card-body">
        <h3 className="game-card-title">
          {title}
          <span className="game-card-genre">{genreLabel(game.genre, gameLang)}</span>
        </h3>
        {game.availablePlatforms?.includes('ROBLOX') && <span className="game-platform-badge">Roblox <span aria-hidden="true">↗</span></span>}
        <div className="game-card-meta">
          {game.ratingCount > 0 ? (
            <span className="game-card-rating">
              <StarRating value={starsFromHalves(game.ratingAvg)} />
              {starsFromHalves(game.ratingAvg).toFixed(1)}
            </span>
          ) : (
            <span className="game-card-rating muted">{gameLang === 'en' ? 'No ratings' : '평가 없음'}</span>
          )}
          <span className="game-card-plays">{game.playCount.toLocaleString()} plays</span>
        </div>
        <div className="game-card-tags">
          {game.tags.filter((t) => t !== 'beta').slice(0, 3).map((tag) => (
            <span key={tag} className="game-tag-chip">
              {tag}
            </span>
          ))}
        </div>
      </div>
    </Link>
  );
}
