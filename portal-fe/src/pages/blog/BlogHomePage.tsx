import { useQueries, useQuery } from '@tanstack/react-query';
import { useRef } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { PickPanel } from '../../components/dispenser/PickSheet';
import { escapeHtml } from 'card-dispenser';
import { Link } from 'react-router-dom';
import { fetchCategories, fetchPosts, type BlogCategoryNode, type BlogPostSummary } from '../../api/blogApi';
import { blogHubMeta } from '../../seo/copy.mjs';
import { useSeo } from '../../seo/useSeo';
import { useHeritageSurface } from '../../hooks/useHeritageSurface';
import BlogShell from './BlogShell';
import PostCard from './PostCard';
import './Blog.css';
import './BlogHomeBrowse.css';

const PAGE_SIZE = 12;
const RECENT_PER_SPACE = 2;

/**
 * 공간 입구 카드. 홈은 "이 블로그엔 이런 공간들이 있다"를 먼저 보이는 전체 랜딩이다 —
 * 최신 글 목록만 있으면 성격이 다른 발행물(기술 / 일상 / 하네스 공유)이 한 덩어리로 섞인다.
 */
function SpaceCard({
  space,
  recentTitles,
}: {
  space: BlogCategoryNode;
  recentTitles: string[];
}) {
  return (
    <li className="blog-home-browse__space">
      <Link className="blog-space-card kh-card kh-press" to={`/c${space.path}`}>
        <span className="blog-space-card__count kh-mono">{space.postCount}편</span>
        <h3 className="blog-space-card__name">{space.name}</h3>
        {space.description && <p className="blog-space-card__desc">{space.description}</p>}
        {recentTitles.length > 0 && (
          <ul className="blog-space-card__recent">
            {recentTitles.map((title) => (
              <li key={title}>{title}</li>
            ))}
          </ul>
        )}
      </Link>
      {space.children.length > 0 && (
        <nav aria-label={`${space.name} 세부 주제`}>
          <ul className="blog-home-browse__categories">
            {space.children.map((child) => (
              <li key={child.id}><Link to={`/c${child.path}`}>{child.name}</Link></li>
            ))}
          </ul>
        </nav>
      )}
    </li>
  );
}

export default function BlogHomePage() {
  useHeritageSurface();
  const location = useLocation();
  const navigate = useNavigate();
  const latestHeading = useRef<HTMLHeadingElement>(null);
  const savedPage: unknown = location.state?.blogHomePage;
  const page = typeof savedPage === 'number' && Number.isSafeInteger(savedPage) && savedPage >= 0
    ? savedPage : 0;
  const changePage = (nextPage: number) => {
    navigate({ pathname: location.pathname, search: location.search, hash: location.hash }, {
      replace: true,
      state: { ...location.state, blogHomePage: nextPage },
    });
    latestHeading.current?.focus();
  };
  // 카드 뽑기의 후보 — 최근 글 60편
  const pickPool = useQuery({
    queryKey: ['blog', 'posts', 'pick'],
    queryFn: () => fetchPosts({ categoryPath: undefined, size: 60 }),
    staleTime: 5 * 60 * 1000,
  });

  const categories = useQuery({
    queryKey: ['blog', 'categories'],
    queryFn: fetchCategories,
    staleTime: 5 * 60 * 1000,
  });
  const posts = useQuery({
    queryKey: ['blog', 'posts', page],
    queryFn: () => fetchPosts({ page, size: PAGE_SIZE }),
  });

  const spaces = categories.data ?? [];
  // 공간별 최근 글 제목 — 최신 목록 첫 페이지가 특정 공간만 담을 수 있어 목록에서 거르지 않고
  // 공간마다 따로 (아주 작게) 묻는다. staleTime 을 카테고리와 맞춰 재방문에 다시 묻지 않는다.
  const recentBySpace = useQueries({
    queries: spaces.map((space) => ({
      queryKey: ['blog', 'posts', space.path, 'recent'],
      queryFn: () => fetchPosts({ categoryPath: space.path, size: RECENT_PER_SPACE }),
      staleTime: 5 * 60 * 1000,
    })),
  });

  useSeo(blogHubMeta(posts.data?.totalElements));

  return (
    <BlogShell
      title="기록"
      subtitle="서버·검색·데이터부터 취미와 일상까지, 직접 만들고 겪은 것을 남깁니다."
    >
      <main className="blog-home-browse">
        {/* 카드 뽑기 — 글이 하나도 없으면 그리지 않는다 */}
        {!(pickPool.data && pickPool.data.items.length === 0) && (
          <div className="blog-draw">
            <PickPanel<BlogPostSummary>
              label="글 뽑기"
              headline="카드를 섞어 글 한 편을 골라 드립니다"
              spinLabel="글 뽑기"
              items={pickPool.data ? pickPool.data.items : null}
              error={pickPool.isError}
              render={(post, i) =>
                `<div class="cd-body cd-body--text"><span class="cd-seal">${escapeHtml(post.categoryName)}</span>` +
                `<b class="cd-title cd-title--wrap">${escapeHtml(post.title)}</b><span class="cd-meta">${escapeHtml((post.publishedAt ?? '').slice(0, 10))} · ${post.readingMinutes}분</span>` +
                `<span class="cd-num">${String(i + 1).padStart(2, '0')}</span></div>`
              }
              describe={(post) => ({ title: post.title, meta: `${post.categoryName} · ${(post.publishedAt ?? '').slice(0, 10)} · ${post.readingMinutes}분` })}
              caption={['최근 글', `${pickPool.data?.items.length ?? 0}편에서 뽑기`]}
              goLabel="읽기"
              onGo={(post) => navigate(`/posts/${post.slug}`)}
              skin="paper"
              minCards={24}
            />
          </div>
        )}
        {categories.isError && (
          <div role="alert">
            <p className="blog-status">주제를 불러오지 못했습니다.</p>
            <button type="button" className="blog-btn blog-btn--ghost" onClick={() => void categories.refetch()} disabled={categories.isFetching}>주제 다시 불러오기</button>
          </div>
        )}
        {spaces.length > 0 && (
          <section aria-label="주제">
            <h2 className="kh-section-label">주제</h2>
            <ul className="blog-spaces">
              {spaces.map((space, i) => (
                <SpaceCard
                  key={space.id}
                  space={space}
                  recentTitles={(recentBySpace[i]?.data?.items ?? []).map((p) => p.title)}
                />
              ))}
            </ul>
          </section>
        )}

        <h2 className="kh-section-label blog-home-browse__latest" ref={latestHeading} tabIndex={-1}>최신 글</h2>
        {posts.isLoading && <p className="blog-status">불러오는 중…</p>}
        {posts.isError && <div role="alert"><p className="blog-status">글을 불러오지 못했습니다.</p><button className="blog-btn blog-btn--ghost" onClick={() => void posts.refetch()} disabled={posts.isFetching}>다시 불러오기</button></div>}
        {!posts.isError && posts.data && posts.data.items.length === 0 && (
          <p className="blog-empty">{page > 0 ? '이 페이지에 글이 없습니다.' : '아직 발행된 글이 없습니다.'}</p>
        )}
        {page > 0 && (posts.isError || posts.data?.items.length === 0) && (
          <button type="button" className="blog-btn blog-btn--ghost" onClick={() => changePage(0)}>첫 페이지 보기</button>
        )}
        {posts.data && posts.data.items.length > 0 && (
          <ul className="blog-list">
            {posts.data.items.map((post) => (
              <PostCard key={post.id} post={post} />
            ))}
          </ul>
        )}
        {posts.data && posts.data.totalPages > 1 && (
          <div className="blog-pager">
            <button
              type="button"
              className="blog-btn blog-btn--ghost"
              disabled={page === 0}
              onClick={() => changePage(Math.max(0, page - 1))}
            >
              이전
            </button>
            <span className="kh-mono">
              {page + 1} / {posts.data.totalPages}
            </span>
            <button
              type="button"
              className="blog-btn blog-btn--ghost"
              disabled={page + 1 >= posts.data.totalPages}
              onClick={() => changePage(page + 1)}
            >
              다음
            </button>
          </div>
        )}
      </main>
    </BlogShell>
  );
}
