/** A build without explicit rollout provenance never invents absent API records. */
export function firstPublicationsFromEnv(value = process.env.GAME_FIRST_PUBLICATIONS ?? '[]') {
  const slugs = JSON.parse(value);
  if (!Array.isArray(slugs) || slugs.some(slug => typeof slug !== 'string' || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug))) {
    throw new Error('GAME_FIRST_PUBLICATIONS must be a JSON array of public slugs');
  }
  return slugs;
}

export function mergeGameManifests(apiGames, manifests, directOnly = [], firstPublications = []) {
  const excluded = new Set([
    ...directOnly,
    ...apiGames.filter(game => game.status && !['BETA', 'PUBLISHED'].includes(game.status)).map(game => game.slug),
  ]);
  const authoritative = apiGames.filter(game => !excluded.has(game.slug));
  const known = new Set(apiGames.map(game => game.slug));
  const first = new Set(firstPublications);
  const fresh = [];
  for (const metadata of manifests) {
    if (!first.has(metadata.slug) || known.has(metadata.slug) || excluded.has(metadata.slug)) continue;
    fresh.unshift({
      ...metadata, id: 0, playCount: 0, ratingAvg: 0, ratingCount: 0, sdkIntegrated: false,
      engineType: 'HTML5', developerName: 'kgd', availablePlatforms: [], scoreBoards: [],
      releasedAt: null, contentUpdatedAt: null, thumbAsset: metadata.thumbnailUrl,
    });
  }
  // Existing API objects, including their copy and state, remain authoritative.
  return [...fresh, ...authoritative];
}
