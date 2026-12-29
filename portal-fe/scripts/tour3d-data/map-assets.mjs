import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync, unlinkSync, symlinkSync } from 'node:fs';
import { resolve } from 'node:path';
export function sceneAssets(directory) {
  return readdirSync(directory).filter(name => /^(gyeongbokgung|tour-\d+)\.json$/.test(name)).sort().map(name => {
    const bytes = readFileSync(resolve(directory, name));
    const id = name.slice(0, -5);
    const hash = createHash('sha256').update(bytes).digest('hex');
    return { id, bytes, url: `/assets/tour-map-${id}.${hash}.bin` };
  });
}
// Capture once per build/server. A missing old hash fails instead of serving new data.
export function tourMapAssets() {
  let assets;
  let directory;
  let output;
  return {
    name: 'tour-map-assets',
    configResolved(config) {
      directory = resolve(config.root, 'public/dioramas/tours');
      assets = sceneAssets(directory);
      if (config.command === 'build') output = resolve(config.root, config.build.outDir);
    },
    resolveId(id) { if (id === 'virtual:tour-map-assets') return '\0tour-map-assets'; },
    load(id) {
      if (id === '\0tour-map-assets') return `export default ${JSON.stringify(Object.fromEntries(assets.map(a => [a.id, a.url])))};`;
    },
    generateBundle() {
      for (const asset of assets) this.emitFile({ type: 'asset', fileName: asset.url.slice(1), source: asset.bytes });
    },
    closeBundle() {
      if (!output) return;
      // Legacy URLs use relative symlinks within dist, avoiding duplicate payloads.
      for (const asset of assets) {
        const original = resolve(output, `dioramas/tours/${asset.id}.json`);
        const hashed = resolve(output, asset.url.slice(1));
        if (!existsSync(hashed)) continue;
        if (existsSync(original)) unlinkSync(original);
        symlinkSync(`../../assets/${asset.url.split('/').at(-1)}`, original);
      }
    },
    configureServer(server) {
      const byUrl = new Map(assets.map(a => [a.url, a.bytes]));
      server.middlewares.use((req, res, next) => {
        const path = (req.url ?? '').split('?')[0];
        if (!path.startsWith('/dioramas/tours/') && !path.startsWith('/assets/tour-map-')) return next();
        const bytes = byUrl.get(path);
        if (bytes) {
          res.setHeader('Content-Type', 'application/octet-stream');
          res.setHeader('Cache-Control', 'public, max-age=31536000, immutable');
          res.end(bytes); return;
        }
        if (path.startsWith('/assets/tour-map-') || !existsSync(resolve(directory, path.slice('/dioramas/tours/'.length)))) {
          res.statusCode = 404; res.setHeader('Cache-Control', 'no-store'); res.end('Not found'); return;
        }
        res.setHeader('Cache-Control', 'no-cache, must-revalidate'); next();
      });
    },
  };
}
