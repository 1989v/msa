import { useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { ArrowRight, Dices } from 'lucide-react';
import { escapeHtml } from 'card-dispenser';
import { fetchAdministrativeRegions } from '../../api/placeApi';
import { listGames, type GameSummary } from '../../api/gameApi';
import { fetchPosts, type BlogPostSummary } from '../../api/blogApi';
import { fetchProducts, type ProductSummary } from '../../api/shopApi';
import DrawPanel from '../draw/DrawPanel';
import { gameCard } from '../draw/drawCards';
import { PickPanel } from '../dispenser/PickSheet';
import { useShownItems } from '../dispenser/useDispenser';
import FavoriteButton from '../favorite/FavoriteButton';
import PlaceDrawBoard from '../../pages/place/PlaceDrawBoard';
import { useReveal } from '../../hooks/useReveal';
import { BLOG_ORIGIN, PLACE_ORIGIN, attractionPath, blogPostUrl, gameUrl } from '../../seo/copy.mjs';
import { blogPickArt, gamePickArt, placePickArt, shopPickArt } from './pickArt';
import './Home.css';

/**
 * 뽑기 — 한 줄에 놓인 단추에서 무엇을 뽑을지 고르면 그 서비스의 장치가 바로 아래에 펼쳐진다(시트를 열지 않는다).
 * 관광은 주사위 보드, 게임은 캡슐 기계, 글은 카드, 상품은 선물 상자다. 각 서비스 화면에 있는 장치와 같은 것이다.
 *
 * 처음에는 단추만 보인다. 장치에 담기는 목록은 단추를 눌러 장치를 펼칠 때 부른다 — 누르지 않으면 요청도 없다.
 */

const PLACE_CATEGORY: Record<string, string> = { history: '역사', nature: '자연', culture: '문화', leisure: '레포츠' };
const STALE = 10 * 60_000;
const pad = (i: number) => String(i + 1).padStart(2, '0');
const won = (n: string | number) => `₩${Math.round(Number(n)).toLocaleString('ko-KR')}`;

/** 다른 호스트면 통째로 이동, 같은 앱 경로면 라우터로 */
function useGo() {
  const navigate = useNavigate();
  return (href: string) => {
    if (/^https?:/.test(href)) window.location.assign(href);
    else void navigate(href);
  };
}

type Kind = 'place' | 'game' | 'blog' | 'shop';

function PlaceBody() {
  const go = useGo();
  // 관광 허브와 같은 키 — 허브로 넘어가면 받은 목록을 그대로 쓴다
  const regions = useQuery({
    queryKey: ['administrative-regions', 'SIDO', 'ko'],
    queryFn: () => fetchAdministrativeRegions({ level: 'SIDO', lang: 'ko' }),
    staleTime: 30 * 60_000,
  });
  return (
    <PlaceDrawBoard
      regions={regions.data ?? null}
      error={regions.isError}
      lang="ko"
      categoryLabel={(category) => PLACE_CATEGORY[category] ?? category}
      onOpen={(a) => go(`${PLACE_ORIGIN}${attractionPath('ko', a.id)}`)}
    />
  );
}

function GameBody() {
  const go = useGo();
  const games = useQuery({ queryKey: ['home', 'games'], queryFn: () => listGames({ sort: 'top', size: 100 }), staleTime: STALE });
  const items = games.data?.content ?? null;
  return (
    <DrawPanel<GameSummary>
      device="capsule"
      label="게임 뽑기"
      headline="캡슐을 뽑아 게임을 골라 보세요"
      items={items}
      error={games.isError}
      describe={(g) => gameCard(g, 'ko')}
      group={(g) => g.genre}
      caption={['인기순', `웹게임 ${items?.length ?? 0}종`]}
      goLabel="플레이"
      againLabel="다른 게임 뽑기"
      aside={(g) => <FavoriteButton type="GAME" targetKey={g.slug} />}
      onGo={(g) => go(gameUrl('ko', `/games/${g.slug}`))}
    />
  );
}

function BlogBody() {
  const go = useGo();
  const posts = useQuery({ queryKey: ['home', 'posts'], queryFn: () => fetchPosts({ size: 30 }), staleTime: STALE });
  // 카드 장치는 터치 기기에서 40장까지만 놓는다 (useShownItems)
  const items = useShownItems(posts.data?.items) ?? null;
  const renderPost = useMemo(
    () => (p: BlogPostSummary, i: number) =>
      `<div class="cd-body cd-body--text"><span class="cd-seal">${escapeHtml(p.categoryName)}</span>` +
      `<b class="cd-title cd-title--wrap">${escapeHtml(p.title)}</b><span class="cd-meta">${escapeHtml(p.author.displayName)} · ${escapeHtml((p.publishedAt ?? '').slice(0, 10))}</span>` +
      `<span class="cd-num">${pad(i)}</span></div>`,
    [],
  );
  return (
    <PickPanel<BlogPostSummary>
      label="글 뽑기"
      headline="카드를 섞어 글 한 편을 골라 보세요"
      spinLabel="글 뽑기"
      items={items}
      error={posts.isError}
      render={renderPost}
      describe={(p) => ({ title: p.title, meta: `${p.categoryName} · ${(p.publishedAt ?? '').slice(0, 10)} · ${p.readingMinutes}분` })}
      caption={['최근 글', `${items?.length ?? 0}편에서 뽑기`]}
      goLabel="글 읽기"
      onGo={(p) => go(blogPostUrl(p.slug))}
      skin="paper"
      minCards={24}
    />
  );
}

function ShopBody() {
  const go = useGo();
  const products = useQuery({ queryKey: ['home', 'products'], queryFn: () => fetchProducts(0, 100), staleTime: STALE });
  const items = products.data?.products ?? null;
  return (
    <DrawPanel<ProductSummary>
      device="giftbox"
      label="상품 뽑기"
      headline="상자를 열어 상품 하나를 확인해 보세요"
      items={items}
      error={products.isError}
      describe={(p) => ({ title: p.name, meta: won(p.price), image: null, badge: '상품', summary: p.description ?? null })}
      caption={['쇼핑 데모', `상품 ${items?.length ?? 0}개`]}
      goLabel="상품 보기"
      againLabel="다른 상품 뽑기"
      aside={(p) => <FavoriteButton type="PRODUCT" targetKey={String(p.id)} />}
      onGo={(p) => go(`/shop/products/${p.id}`)}
    />
  );
}

const PICKS: Array<{ kind: Kind; label: string; art: ReactNode; more: { href: string; label: string } }> = [
  { kind: 'place', label: '관광지 뽑기', art: placePickArt, more: { href: PLACE_ORIGIN, label: '관광 지도에서 직접 찾기' } },
  { kind: 'game', label: '게임 뽑기', art: gamePickArt, more: { href: gameUrl('ko'), label: '게임 전체 보기' } },
  { kind: 'blog', label: '글 뽑기', art: blogPickArt, more: { href: BLOG_ORIGIN, label: '블로그 전체 보기' } },
  { kind: 'shop', label: '상품 뽑기', art: shopPickArt, more: { href: '/shop', label: '쇼핑 데모 전체 보기' } },
];

export default function DrawSections() {
  const reveal = useReveal();
  // 처음에는 아무것도 펼치지 않는다 — 고른 것만 아래에 선다
  const [kind, setKind] = useState<Kind | null>(null);
  const panel = useRef<HTMLDivElement>(null);
  const current = PICKS.find((pick) => pick.kind === kind) ?? null;

  // 펼친 장치가 화면 밖이면 보이는 데까지만 끌어온다
  useEffect(() => {
    if (kind) panel.current?.scrollIntoView?.({ block: 'nearest', behavior: 'smooth' });
  }, [kind]);

  return (
    <section id="draw" className="home-section home-pick" aria-labelledby="draw-title" ref={reveal}>
      <div className="home-inner">
        <div className="home-pick-box">
          <div className="home-pick-head">
            <h2 id="draw-title" className="home-section-title">
              오늘은 무엇을 뽑아볼까요?
              <Dices className="home-pick-dice" size={22} aria-hidden="true" />
            </h2>
            <p>랜덤으로 새로운 콘텐츠를 만나보세요</p>
          </div>
          <ul className="home-pick-tabs">
            {PICKS.map((pick) => (
              <li key={pick.kind}>
                <button
                  type="button"
                  className="home-pick-tab"
                  data-kind={pick.kind}
                  aria-expanded={pick.kind === kind}
                  aria-controls="draw-panel"
                  onClick={() => setKind(pick.kind === kind ? null : pick.kind)}
                >
                  <span className="home-pick-art">{pick.art}</span>
                  <span className="home-pick-label">{pick.label}</span>
                </button>
              </li>
            ))}
          </ul>
        </div>
        <div id="draw-panel" ref={panel} className="home-play-panel" hidden={current === null}>
          {kind === 'place' && <PlaceBody />}
          {kind === 'game' && <GameBody />}
          {kind === 'blog' && <BlogBody />}
          {kind === 'shop' && <ShopBody />}
          {current && (
            <a className="home-more-link home-play-more" href={current.more.href}>
              {current.more.label}
              <ArrowRight size={14} aria-hidden="true" />
            </a>
          )}
        </div>
      </div>
    </section>
  );
}
