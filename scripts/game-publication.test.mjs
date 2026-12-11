import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, cpSync, mkdirSync, writeFileSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { resolve } from 'node:path';
import { checkPublications, registrationSql } from './game-publication.mjs';

function fixture(t) {
  const root = mkdtempSync(resolve(tmpdir(), 'game-publication-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  for (const path of ['scripts/game-publication-legacy.json','portal-fe/src/seo/publicGameSlugs.mjs','portal-fe/src/seo/gameGuideCatalog.mjs','game/feature/src/main/resources/gamedb/migration/V125__seed_bankshot.sql','portal-fe/public/games/bankshot-poc']) {
    const dest = resolve(root, path); mkdirSync(resolve(dest, '..'), { recursive: true }); cpSync(resolve(path), dest, { recursive: true });
  }
  return root;
}
function decision(root, data) { writeFileSync(resolve(root,'portal-fe/public/games/bankshot-poc/publication.json'), JSON.stringify(data)); }
test('committed public release includes assets, bilingual routes/guides and deterministic registration', t => {
  const root = fixture(t); assert.doesNotThrow(() => checkPublications({ root }));
});
test('legacy folders remain untouched; every new folder requires an explicit decision', t => {
  const root = fixture(t); mkdirSync(resolve(root,'portal-fe/public/games/age-of-siege')); // pre-existing alias, never auto-registered
  assert.doesNotThrow(() => checkPublications({ root }));
  mkdirSync(resolve(root,'portal-fe/public/games/future-game'));
  assert.throws(() => checkPublications({ root }), /publication.json/);
  writeFileSync(resolve(root,'portal-fe/public/games/future-game/publication.json'), JSON.stringify({ visibility:'direct-only', reason:'Unlisted prototype' }));
  assert.doesNotThrow(() => checkPublications({ root }));
});
test('public release cannot skip registration, reuse a stale migration, or overwrite history', t => {
  const root = fixture(t);
  decision(root, { visibility:'public', migration:'V126__future.sql' });
  assert.throws(() => checkPublications({ root }), /missing\/stale registration/);
  checkPublications({ root, write:true });
  assert.doesNotThrow(() => checkPublications({ root }));
  const path = resolve(root,'portal-fe/public/games/bankshot-poc/metadata.json');
  const metadata = JSON.parse(readFileSync(path)); metadata.titleEn='Updated title'; writeFileSync(path, JSON.stringify(metadata));
  assert.throws(() => checkPublications({ root }), /stale registration/);
  assert.throws(() => checkPublications({ root, write:true }), /Never overwrite/);
  decision(root, { visibility:'public', migration:'V127__update.sql' });
  checkPublications({ root, write:true });
});
test('registration keeps the first release, counters and retirement state on repeated uploads', () => {
  const metadata = JSON.parse(readFileSync('portal-fe/public/games/bankshot-poc/metadata.json'));
  const sql = registrationSql(metadata);
  const updates = sql.split('ON DUPLICATE KEY UPDATE')[1];
  assert.doesNotMatch(updates, /released_at=|created_at=|status=/);
  assert.match(sql, /NOW\(6\)/); assert.match(sql, /play_count=play_count/);
  assert.match(sql, /INSERT INTO game_tag_map/);
  assert.equal(sql, registrationSql(metadata));
});
test('public metadata must have real assets and bilingual descriptions', t => {
  const root = fixture(t); const path = resolve(root,'portal-fe/public/games/bankshot-poc/metadata.json');
  const metadata = JSON.parse(readFileSync(path)); delete metadata.descriptionEn; writeFileSync(path, JSON.stringify(metadata));
  assert.throws(() => checkPublications({ root }), /descriptionEn/);
  metadata.descriptionEn='English'; metadata.entryUrl='/games/missing/index.html'; writeFileSync(path, JSON.stringify(metadata));
  assert.throws(() => checkPublications({ root }), /entryUrl/);
});
test('direct-only needs an intentional reason and public migrations cannot collide by version', t => {
  const root = fixture(t);
  decision(root, { visibility:'direct-only' });
  assert.throws(() => checkPublications({ root }), /needs a reason/);
  decision(root, { visibility:'public', migration:'V125__seed_bankshot.sql' });
  writeFileSync(resolve(root,'game/feature/src/main/resources/gamedb/migration/V125__collision.sql'), '-- collision');
  assert.throws(() => checkPublications({ root }), /duplicate Flyway version/);
});
