import { useMemo, type ReactNode } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { ArrowRight } from 'lucide-react';
import { escapeHtml } from 'card-dispenser';
import { fetchAdministrativeRegions } from '../../api/placeApi';
import { listGames, type GameSummary } from '../../api/gameApi';
import { fetchPosts, type BlogPostSummary } from '../../api/blogApi';
import DrawPanel from '../draw/DrawPanel';
import { gameCard } from '../draw/drawCards';
import { PickPanel } from '../dispenser/PickSheet';
import { useShownItems } from '../dispenser/useDispenser';
import FavoriteButton from '../favorite/FavoriteButton';
import PlaceDrawBoard from '../../pages/place/PlaceDrawBoard';
import { useNearViewport } from '../../hooks/useNearViewport';
import { useReveal } from '../../hooks/useReveal';
import { BLOG_ORIGIN, PLACE_ORIGIN, attractionPath, blogPostUrl, gameUrl } from '../../seo/copy.mjs';
import './Home.css';

/**
 * 뽑기 섹션 — 서비스마다 한 구역을 잡고 그 서비스의 장치를 펼쳐 둔다.
 * 관광은 주사위 보드, 게임은 캡슐 기계, 글은 카드다. 각 서비스의 첫 화면에 있는 장치와 같은 것이다.
 *
 * 상품은 두지 않는다 — 메인에서 상자를 열면 상품에 당첨돼 받는 것처럼 읽힌다. 선물 상자는 쇼핑 화면에만 있다.
 *
 * 장치에 담기는 것은 각 서비스의 실제 목록이다. 목록은 그 구역이 화면 가까이 왔을 때 한 번 부른다.
 */

const PLACE_CATEGORY: Record<string, string> = { history: '역사', nature: '자연', culture: '문화', leisure: '레포츠' };
const STALE = 10 * 60_000;
const pad = (i: number) => String(i + 1).padStart(2, '0');

/** 구역이 화면 가까이 왔는지 — 등장 연출과 목록 요청을 같은 노드에 건다 */
function useSection() {
  const reveal = useReveal();
  const [observe, ready] = useNearViewport();
  const ref = useMemo(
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
  return [ref, ready] as const;
}

/** 다른 호스트면 통째로 이동, 같은 앱 경로면 라우터로 */
function useGo() {
  const navigate = useNavigate();
  return (href: string) => {
    if (/^https?:/.test(href)) window.location.assign(href);
    else void navigate(href);
  };
}

function Section({
  sectionRef,
  id,
  index,
  title,
  desc,
  more,
  children,
}: {
  sectionRef: (node: HTMLElement | null) => void;
  id: string;
  index: string;
  title: string;
  desc: string;
  more: { href: string; label: string };
  children: ReactNode;
}) {
  return (
    <section id={id} className="home-section home-play" aria-labelledby={`${id}-title`} ref={sectionRef}>
      <div className="home-inner">
        <div className="kh-section-head kh-rule-draw">
          <span className="kh-mono kh-index">{index}</span>
          <h2 id={`${id}-title`} className="home-section-title">{title}</h2>
        </div>
        <p className="kh-seep home-section-desc">{desc}</p>
        <div className="home-play-panel">{children}</div>
        <a className="home-more-link home-play-more" href={more.href}>
          {more.label}
          <ArrowRight size={14} aria-hidden="true" />
        </a>
      </div>
    </section>
  );
}

function PlaceSection() {
  const [ref, ready] = useSection();
  const go = useGo();
  // 관광 허브와 같은 키 — 허브로 넘어가면 받은 목록을 그대로 쓴다
  const regions = useQuery({
    queryKey: ['administrative-regions', 'SIDO', 'ko'],
    enabled: ready,
    queryFn: () => fetchAdministrativeRegions({ level: 'SIDO', lang: 'ko' }),
    staleTime: 30 * 60_000,
  });
  return (
    <Section
      sectionRef={ref}
      id="draw-place"
      index="02_"
      title="관광지 뽑기"
      desc="지역을 먼저 정하고, 그 지역에서 갈 곳을 한 번 더 뽑습니다."
      more={{ href: PLACE_ORIGIN, label: '관광 지도에서 직접 찾기' }}
    >
      <PlaceDrawBoard
        regions={regions.data ?? null}
        error={regions.isError}
        lang="ko"
        categoryLabel={(category) => PLACE_CATEGORY[category] ?? category}
        onOpen={(a) => go(`${PLACE_ORIGIN}${attractionPath('ko', a.id)}`)}
      />
    </Section>
  );
}

function GameSection() {
  const [ref, ready] = useSection();
  const go = useGo();
  const games = useQuery({ queryKey: ['home', 'games'], enabled: ready, queryFn: () => listGames({ sort: 'top', size: 100 }), staleTime: STALE });
  const items = games.data?.content ?? null;
  return (
    <Section
      sectionRef={ref}
      id="draw-game"
      index="03_"
      title="게임 뽑기"
      desc="설치 없이 바로 할 수 있는 웹게임 가운데 하나가 나옵니다."
      more={{ href: gameUrl('ko'), label: '게임 전체 보기' }}
    >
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
    </Section>
  );
}

function BlogSection() {
  const [ref, ready] = useSection();
  const go = useGo();
  const posts = useQuery({ queryKey: ['home', 'posts'], enabled: ready, queryFn: () => fetchPosts({ size: 30 }), staleTime: STALE });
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
    <Section
      sectionRef={ref}
      id="draw-blog"
      index="04_"
      title="글 뽑기"
      desc="어떤 글부터 읽을지 정하기 어려울 때 최근 글 가운데 한 편을 골라 드립니다."
      more={{ href: BLOG_ORIGIN, label: '블로그 전체 보기' }}
    >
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
    </Section>
  );
}

export default function DrawSections() {
  // 머리띠의 「뽑기」 는 세 구역을 한 묶음으로 가리킨다 — 어느 구역에 있든 그 메뉴에 밑줄이 선다
  return (
    <div id="draw">
      <PlaceSection />
      <GameSection />
      <BlogSection />
    </div>
  );
}
