import { pathToFileURL } from 'node:url';
// Preserve existing public game build behavior, excluding the standalone app.
export function gameImages(paths) {
  const services = new Set();
  for (const path of paths) {
    if (!path) continue;
    if (path.startsWith('_src/season-walk/')) services.add('season-walk');
    else { services.add('portal-fe'); services.add('woodland'); }
  }
  return [...services].sort();
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  let input = '';
  for await (const chunk of process.stdin) input += chunk;
  console.log(gameImages(input.trim().split('\n')).join(' '));
}
