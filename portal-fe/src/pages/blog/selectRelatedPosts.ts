import type { BlogPostSummary } from '../../api/blogApi';

/** Category queries include descendants. Keep server order and only public, unique posts. */
export function selectRelatedPosts(posts: BlogPostSummary[], current: BlogPostSummary) {
  const ids = new Set([current.id]);
  const slugs = new Set([current.slug]);
  return posts.filter((post) => {
    if (post.status !== 'PUBLISHED' || ids.has(post.id) || slugs.has(post.slug)) return false;
    ids.add(post.id);
    slugs.add(post.slug);
    return true;
  }).slice(0, 3);
}
