// node upload-size.mjs [revision, default origin/main] : MiB of diorama layers that differ from that revision, the number free-tier.sh takes
import { execSync } from 'node:child_process'; import { mkdtempSync, readdirSync, rmSync, statSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path'; import { packShards } from '../split-static-layers.mjs';
const PACKS = 'dioramas/packs', top = execSync('git rev-parse --show-toplevel').toString().trim(), work = mkdtempSync(join(tmpdir(), 'upload-size-'));
/** Layer number → the names in it. A name carries the hash of its content. */
const layers = (root) => { const shard = packShards(root), out = new Map(); for (const name of readdirSync(join(root, PACKS)).sort()) { const k = shard(`${PACKS}/${name}`); out.set(k, [...(out.get(k) ?? []), name]); } return out; };
try {
  execSync(`git archive ${process.argv[2] ?? 'origin/main'} portal-fe/public/${PACKS} | tar -x -C ${work}`, { cwd: top, shell: '/bin/bash' });
  const before = layers(join(work, 'portal-fe/public')), now = layers(join(top, 'portal-fe/public'));
  const changed = [...now].filter(([k, names]) => names.join() !== before.get(k)?.join()), mib = (names) => names.reduce((sum, name) => sum + statSync(join(top, 'portal-fe/public', PACKS, name)).size, 0) / 2 ** 20;
  console.log(`${changed.length} of ${now.size} layers, ${changed.reduce((sum, [, names]) => sum + mib(names), 0).toFixed(1)} MiB; all packs ${[...now.values()].reduce((sum, names) => sum + mib(names), 0).toFixed(1)} MiB`);
} finally { rmSync(work, { recursive: true, force: true }); }
