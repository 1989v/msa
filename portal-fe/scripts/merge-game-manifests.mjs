/** Build-only bootstrap: approved manifests supply initial HTML before a new API row exists. */
export function mergeGameManifests(apiGames, manifests, directOnly = []) {
  const excluded = new Set([...directOnly, ...apiGames.filter(game => game.status && !['BETA','PUBLISHED'].includes(game.status)).map(game => game.slug)]);
  apiGames = apiGames.filter(game => !excluded.has(game.slug));
  const known = new Map(apiGames.map(game => [game.slug, game]));
  const fresh = [];
  for (const m of manifests) {
    if (excluded.has(m.slug)) continue;
    const current = known.get(m.slug);
    if (current) {
      // API owns state, counters and first release dates; manifests own authored display copy.
      known.set(m.slug, { ...current, ...m, status:current.status, releasedAt:current.releasedAt,
        contentUpdatedAt:current.contentUpdatedAt, playCount:current.playCount, ratingAvg:current.ratingAvg, ratingCount:current.ratingCount });
    } else {
      fresh.unshift({ ...m, id:0, playCount:0, ratingAvg:0, ratingCount:0, sdkIntegrated:false,
        engineType:'HTML5', developerName:'kgd', availablePlatforms:[], scoreBoards:[], releasedAt:null,
        contentUpdatedAt:null, thumbAsset:m.thumbnailUrl });
    }
  }
  // Equal new-release timestamps use descending database ids: reverse deterministic insertion order.
  return [...fresh, ...apiGames.filter(game => !excluded.has(game.slug)).map(game => known.get(game.slug))];
}
