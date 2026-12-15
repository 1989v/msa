import catalog from '../seo/generated/publicGames.json';

const names = new Map<string, string>();
for (const game of catalog.publicGames) {
  names.set(`game:${game.slug}`, game.title);
  const folder = /^\/games\/([^/]+)\//.exec(game.entryUrl)?.[1];
  if (folder) names.set(`game:${folder}`, game.title);
}
export function supportGameLabel(key: string): string {
  return names.get(key) ?? key.slice(5);
}
