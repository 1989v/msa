import { useMemo, useState, type ReactNode } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { Dices, Gamepad2, Gift, Shuffle } from 'lucide-react';
import { escapeHtml } from 'card-dispenser';
import { searchAttractions, type Attraction } from '../../api/placeApi';
import { listGames, type GameSummary } from '../../api/gameApi';
import { fetchPosts, type BlogPostSummary } from '../../api/blogApi';
import { fetchProducts, type ProductSummary } from '../../api/shopApi';
import DrawSheet from '../draw/DrawSheet';
import { attractionCard, attractionGroup, attractionIcon, gameCard } from '../draw/drawCards';
import PickSheet from '../dispenser/PickSheet';
import { useShownItems } from '../dispenser/useDispenser';
import FavoriteButton from '../favorite/FavoriteButton';
import { useNearViewport } from '../../hooks/useNearViewport';
import { useReveal } from '../../hooks/useReveal';
import { PLACE_ORIGIN, attractionPath, blogPostUrl, gameUrl, secureImageUrl } from '../../seo/copy.mjs';
import './Home.css';

/**
 * 뽑기로 둘러보기 — 서비스마다 그 서비스의 장치가 열린다.
 * 관광은 주사위 보드, 게임은 캡슐 기계, 글은 카드, 상품은 선물 상자다.
 *
 * 장치에 담기는 것은 각 서비스의 실제 목록이다. 목록은 이 구역이 화면 가까이 왔을 때 한 번 부른다.
 */

const PLACE_CATEGORY: Record<string, string> = { history: '역사', nature: '자연', culture: '문화', leisure: '레포츠' };
const STALE = 10 * 60_000;
const pad = (i: number) => String(i + 1).padStart(2, '0');
const won = (n: string | number) => `₩${Math.round(Number(n)).toLocaleString('ko-KR')}`;

type Kind = 'place' | 'game' | 'blog' | 'shop';

interface Entry {
  kind: Kind;
  tone: number;
  icon: ReactNode;
  title: string;
  desc: string;
  image: string | null;
}

/** 그림 주소가 있어도 못 불러올 수 있다 — 깨진 그림 표시 대신 바탕색만 남긴다 */
function EntryPhoto({ src }: { src: string }) {
  const [broken, setBroken] = useState(false);
  if (broken) return null;
  return <img src={src} alt="" loading="lazy" decoding="async" onError={() => setBroken(true)} />;
}

export default function DrawEntries() {
  const reveal = useReveal();
  const [observe, ready] = useNearViewport();
  const sectionRef = useMemo(
    () => (node: HTMLElement | null) => {
      const cleanupReveal = reveal(node);
      const cleanupObserve = observe(node);
      return () => {
        cleanupReveal?.();
        cleanupObserve?.();
      };
    },
    [reveal, observe],
  );
  const navigate = useNavigate();
  const [open, setOpen] = useState<Kind | null>(null);
  const close = () => setOpen(null);
  // 다른 호스트면 통째로 이동, 같은 앱 경로면 라우터로
  const go = (href: string) => {
    close();
    if (/^https?:/.test(href)) window.location.assign(href);
    else void navigate(href);
  };

  const place = useQuery({
    queryKey: ['home', 'place'],
    enabled: ready,
    // 서울 · 관광 분류만 — 음식·쇼핑은 목록에 올리지 않는다 (place 화면과 같은 기준)
    queryFn: () => searchAttractions({ lang: 'ko', areaCode: '1', category: 'nature,history,culture,leisure', size: 80 }),
    staleTime: STALE,
  });
  const games = useQuery({ queryKey: ['home', 'games'], enabled: ready, queryFn: () => listGames({ sort: 'top', size: 100 }), staleTime: STALE });
  const posts = useQuery({ queryKey: ['home', 'posts'], enabled: ready, queryFn: () => fetchPosts({ size: 30 }), staleTime: STALE });
  const products = useQuery({ queryKey: ['home', 'products'], enabled: ready, queryFn: () => fetchProducts(0, 100), staleTime: STALE });

  const attractions = place.data?.attractions ?? null;
  const gameItems = games.data?.content ?? null;
  // 카드 장치는 터치 기기에서 40장까지만 놓는다 (useShownItems)
  const postItems = useShownItems(posts.data?.items) ?? null;
  const productItems = products.data?.products ?? null;
  const placeTotal = place.data?.totalElements ?? 0;

  const placePhoto = attractions?.find((a) => a.thumbnailUrl ?? a.imageUrl);
  const entries: Entry[] = [
    {
      kind: 'place',
      tone: 0,
      icon: <Dices />,
      title: '관광지 뽑기',
      desc: '주사위를 굴려 서울 여행지를 정합니다',
      image: placePhoto ? secureImageUrl(placePhoto.thumbnailUrl ?? placePhoto.imageUrl ?? null) : null,
    },
    {
      kind: 'game',
      tone: 4,
      icon: <Gamepad2 />,
      title: '게임 뽑기',
      desc: '캡슐 하나에 게임 하나가 들어 있습니다',
      image: gameItems?.[0]?.thumbnailUrl ?? null,
    },
    {
      kind: 'blog',
      tone: 5,
      icon: <Shuffle />,
      title: '글 뽑기',
      desc: '카드를 섞어 글 한 편을 고릅니다',
      image: postItems?.find((p) => p.coverImageUrl)?.coverImageUrl ?? null,
    },
    {
      kind: 'shop',
      tone: 1,
      icon: <Gift />,
      title: '상품 뽑기',
      desc: '상자를 열면 상품 하나가 나옵니다',
      image: null,
    },
  ];

  const renderPost = useMemo(
    () => (p: BlogPostSummary, i: number) =>
      `<div class="cd-body cd-body--text"><span class="cd-seal">${escapeHtml(p.categoryName)}</span>` +
      `<b class="cd-title cd-title--wrap">${escapeHtml(p.title)}</b><span class="cd-meta">${escapeHtml(p.author.displayName)} · ${escapeHtml((p.publishedAt ?? '').slice(0, 10))}</span>` +
      `<span class="cd-num">${pad(i)}</span></div>`,
    [],
  );

  return (
    <section id="draw" className="home-section" ref={sectionRef}>
      <div className="home-inner">
        <div className="kh-section-head kh-rule-draw">
          <span className="kh-mono kh-index">02_</span>
          <h2 className="home-section-title">뽑기로 둘러보기</h2>
        </div>
        <p className="kh-seep home-section-desc">무엇을 볼지 정하기 어려울 때 하나를 뽑아 드립니다.</p>
        <ul className="home-draws">
          {entries.map((entry) => (
            <li key={entry.kind} data-tone={entry.tone}>
              <button type="button" className="home-draw" aria-haspopup="dialog" onClick={() => setOpen(entry.kind)}>
                <span className={`home-draw-photo${entry.image ? '' : ' home-draw-photo--empty'}`}>
                  {entry.image && <EntryPhoto src={entry.image} />}
                  <span className="home-draw-chip" aria-hidden="true">{entry.icon}</span>
                </span>
                <span className="home-draw-title">{entry.title}</span>
                <span className="home-draw-desc">{entry.desc}</span>
              </button>
            </li>
          ))}
        </ul>
      </div>

      {open === 'place' && (
        <DrawSheet<Attraction>
          device="board"
          board={{ faceDown: true }}
          label="서울 관광지 뽑기"
          headline="주사위를 굴려 여행지를 정해 보세요"
          items={attractions}
          error={place.isError}
          describe={(a) => attractionCard(a, PLACE_CATEGORY[a.category ?? ''] ?? null)}
          group={attractionGroup}
          cellIcon={attractionIcon}
          caption={['place.1989v.com', `서울 ${placeTotal.toLocaleString('ko-KR')}곳 중 ${attractions?.length ?? 0}곳`]}
          goLabel="이곳 보기"
          againLabel="다른 곳 뽑기"
          aside={(a) => <FavoriteButton type="ATTRACTION" targetKey={a.id} />}
          onGo={(a) => go(`${PLACE_ORIGIN}${attractionPath('ko', a.id)}`)}
          onClose={close}
        />
      )}
      {open === 'game' && (
        <DrawSheet<GameSummary>
          device="capsule"
          label="게임 뽑기"
          headline="캡슐을 뽑아 게임을 골라 보세요"
          items={gameItems}
          error={games.isError}
          describe={(g) => gameCard(g, 'ko')}
          group={(g) => g.genre}
          caption={['game.1989v.com', `웹게임 ${gameItems?.length ?? 0}종`]}
          goLabel="플레이"
          againLabel="다른 게임 뽑기"
          aside={(g) => <FavoriteButton type="GAME" targetKey={g.slug} />}
          onGo={(g) => go(gameUrl('ko', `/games/${g.slug}`))}
          onClose={close}
        />
      )}
      {open === 'blog' && (
        <PickSheet<BlogPostSummary>
          label="글 뽑기"
          items={postItems}
          error={posts.isError}
          render={renderPost}
          describe={(p) => ({ title: p.title, meta: `${p.categoryName} · ${(p.publishedAt ?? '').slice(0, 10)} · ${p.readingMinutes}분` })}
          caption={['blog.1989v.com', `글 ${postItems?.length ?? 0}편`]}
          goLabel="글 읽기"
          onGo={(p) => go(blogPostUrl(p.slug))}
          onClose={close}
          skin="paper"
          minCards={24}
        />
      )}
      {open === 'shop' && (
        <DrawSheet<ProductSummary>
          device="giftbox"
          label="상품 뽑기"
          headline="상자를 열어 상품 하나를 확인해 보세요"
          items={productItems}
          error={products.isError}
          describe={(p) => ({ title: p.name, meta: won(p.price), image: null, badge: '상품', summary: p.description ?? null })}
          caption={['1989v.com/shop', `상품 ${productItems?.length ?? 0}개`]}
          goLabel="상품 보기"
          againLabel="다른 상품 뽑기"
          aside={(p) => <FavoriteButton type="PRODUCT" targetKey={String(p.id)} />}
          onGo={(p) => go(`/shop/products/${p.id}`)}
          onClose={close}
        />
      )}
    </section>
  );
}
