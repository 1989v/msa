import { useId } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { fetchPosts, type BlogPostSummary } from '../../api/blogApi';
import './RelatedPosts.css';
import { selectRelatedPosts } from './selectRelatedPosts';

export default function RelatedPosts({ post, conceptIds = [] }: { post: BlogPostSummary; conceptIds?: string[] }) {
  const headingId = useId();
  const concept = conceptIds[0];
  const concepts = useQuery({
    queryKey: ['blog', 'related', 'concept', concept],
    queryFn: () => fetchPosts({ concept, page: 0, size: 8 }),
    enabled: Boolean(concept),
    staleTime: 5 * 60 * 1000,
    retry: false,
  });
  const categoryPath = post.categoryPath;
  const available = categoryPath.startsWith('/') && categoryPath.length > 1;
  const related = useQuery({
    queryKey: ['blog', 'related', categoryPath],
    queryFn: () => fetchPosts({ categoryPath, page: 0, size: 8 }),
    enabled: available,
    staleTime: 5 * 60 * 1000,
    retry: false,
  });
  if (!available && !concept) return null;
  const posts = selectRelatedPosts([...(concepts.data?.items ?? []), ...(related.data?.items ?? [])], post);

  return (
    <section className="blog-related" aria-labelledby={headingId}>
      <div className="blog-related__heading">
        <h2 id={headingId}>이어서 읽기</h2>
        {available && <Link className="blog-related__category" to={`/c${categoryPath}`}>
          {post.categoryName ? `${post.categoryName} 글 더 보기` : '이 주제 글 더 보기'}
        </Link>}
      </div>
      {posts.length > 0 && (
        <ul className="blog-related__list">
          {posts.map((item) => (
            <li key={item.id} className="blog-related__item">
              <h3><Link to={`/posts/${item.slug}`}>{item.title}</Link></h3>
              {item.summary && <p className="blog-related__summary">{item.summary}</p>}
              <div className="blog-related__meta">
                {item.author.handle ? (
                  <Link to={`/authors/${item.author.handle}`}>{item.author.displayName}</Link>
                ) : <span>{item.author.displayName}</span>}
                <span>{item.readingMinutes}분 읽기</span>
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
