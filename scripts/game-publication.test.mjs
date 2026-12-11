import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, cpSync, mkdirSync, writeFileSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { resolve } from 'node:path';
import { execFileSync } from 'node:child_process';
import { generatePublications, readPublications, registrationSql, repeatableSql, publicationFingerprint, firstPublicationSlugs } from '../portal-fe/scripts/game-publication.mjs';
import { mergeGameManifests } from '../portal-fe/scripts/merge-game-manifests.mjs';
function fixture(t) {
  const games = mkdtempSync(resolve(tmpdir(), 'game-publication-'));
  t.after(() => rmSync(games, { recursive:true, force:true }));
  cpSync('portal-fe/public/games/bankshot-poc', resolve(games,'bankshot-poc'), { recursive:true });
  return games;
}
function add(games, folder, changes = {}) {
  const dir=resolve(games,folder); mkdirSync(dir,{recursive:true});
  const m={ ...JSON.parse(readFileSync(resolve(games,'bankshot-poc/metadata.json'),'utf8')), slug:folder, entryUrl:`/games/${folder}/index.html`, thumbnailUrl:`/games/${folder}/cover.png`, ...changes };
  writeFileSync(resolve(dir,'metadata.json'),JSON.stringify(m)); writeFileSync(resolve(dir,'index.html'),'<h1>New game</h1>'); writeFileSync(resolve(dir,'cover.png'),'image');
  return m;
}
test('new public metadata automatically materializes SQL and frontend data without migration/registry/guide input', t => {
  const games=fixture(t); add(games,'z-new'); add(games,'a-new');
  const sqlOutput=resolve(games,'build/R__public_game_manifests.sql'), frontendOutput=resolve(games,'build/publicGames.json');
  const manifests=generatePublications({ games,sqlOutput,frontendOutput });
  assert.deepEqual(manifests.map(m=>m.slug),['a-new','bankshot','z-new']);
  assert.equal(readFileSync(sqlOutput,'utf8'),repeatableSql(manifests));
  assert.deepEqual(JSON.parse(readFileSync(frontendOutput)),{ publicGames:manifests, directOnly:[] });
  const initial=readFileSync(sqlOutput,'utf8');
  writeFileSync(resolve(games,'z-new/index.html'),'<h1>New build</h1>');
  generatePublications({ games,sqlOutput }); assert.equal(readFileSync(sqlOutput,'utf8'),initial);
});
test('file-only playable uploads fail; helper assets, explicit direct-only and legacy folders stay excluded', t => {
  const games=fixture(t);
  mkdirSync(resolve(games,'helpers')); writeFileSync(resolve(games,'helpers/util.js'),'');
  writeFileSync(resolve(games,'helpers/metadata.json'),JSON.stringify({version:1}));
  mkdirSync(resolve(games,'age-of-siege')); writeFileSync(resolve(games,'age-of-siege/index.html'),'legacy alias');
  mkdirSync(resolve(games,'last-lift')); writeFileSync(resolve(games,'last-lift/metadata.json'),'{}');
  assert.deepEqual(readPublications({ games }).map(m=>m.slug),['bankshot']);
  mkdirSync(resolve(games,'new-prototype')); writeFileSync(resolve(games,'new-prototype/index.html'),'play');
  assert.throws(()=>readPublications({ games }),/playable upload needs metadata/);
  writeFileSync(resolve(games,'new-prototype/metadata.json'),JSON.stringify({ status:'DIRECT_ONLY' }));
  assert.deepEqual(readPublications({ games }).map(m=>m.slug),['bankshot']);
});
test('invalid metadata cannot publish, including enum values, missing assets and duplicate public slugs', t => {
  const games=fixture(t); add(games,'future',{ orientation:'ANY' });
  assert.throws(()=>readPublications({ games }),/invalid publication metadata/);
  add(games,'future',{ descriptionEn:'' }); assert.throws(()=>readPublications({ games }),/descriptionEn/);
  add(games,'future',{ thumbnailUrl:'/games/future/missing.png' }); assert.throws(()=>readPublications({ games }),/thumbnailUrl/);
  add(games,'future',{ slug:'bankshot' }); assert.throws(()=>readPublications({ games }),/duplicate public slug/);
});
test('registration safely encodes quotes/backslashes/JSON and keeps releases, status and counters on update', () => {
  const m=JSON.parse(readFileSync('portal-fe/public/games/bankshot-poc/metadata.json')); m.title="Player's \\ goal"; m.tags=[];
  const sql=registrationSql(m), updates=sql.split('ON DUPLICATE KEY UPDATE')[1];
  assert.ok(sql.includes(Buffer.from(m.title).toString('hex')));
  assert.doesNotMatch(sql,/Player's/); assert.match(sql,/IN \(NULL\)/);
  assert.doesNotMatch(updates,/released_at=|created_at=|status=/);
  assert.match(updates,/content_updated_at=IF/); assert.match(sql,/play_count=play_count/);
});
test('fresh initial SEO merges new manifests in release order and preserves API dates/ratings for existing updates', t => {
  const games=fixture(t), manifests=[add(games,'a-new'),add(games,'z-new')];
  const api=[{ slug:'a-new',title:'Old',status:'BETA',releasedAt:'2026-01-01',playCount:99,ratingAvg:8,ratingCount:5 }];
  const merged=mergeGameManifests(api,manifests,[],['z-new']);
  assert.deepEqual(merged.map(g=>g.slug),['z-new','a-new']); assert.equal(merged[1].releasedAt,'2026-01-01');
  assert.equal(merged[1].playCount,99); assert.equal(merged[1].ratingAvg,8); assert.equal(merged[1].title,'Old');
  assert.deepEqual(mergeGameManifests([],manifests),[]);
  assert.deepEqual(mergeGameManifests([],manifests,[],[]),[]);
});
test('child publication fingerprint changes for metadata, not game code', t => {
  const games=fixture(t), git=(...args)=>execFileSync('git',args,{cwd:games,encoding:'utf8'}).trim();
  git('init','-q'); git('config','user.name','Test'); git('config','user.email','test@example.invalid');
  git('add','.'); git('commit','-qm','initial'); const first=git('rev-parse','HEAD');
  writeFileSync(resolve(games,'bankshot-poc/app.js'),'updated'); git('add','.'); git('commit','-qm','code'); const code=git('rev-parse','HEAD');
  assert.equal(publicationFingerprint(games,first),publicationFingerprint(games,code));
  const m=JSON.parse(readFileSync(resolve(games,'bankshot-poc/metadata.json'))); m.titleEn='Updated';
  writeFileSync(resolve(games,'bankshot-poc/metadata.json'),JSON.stringify(m)); git('add','.'); git('commit','-qm','metadata');
  assert.notEqual(publicationFingerprint(games,first),publicationFingerprint(games,'HEAD'));
});

test('an explicit direct-only slug withdraws earlier visibility without republishing private rows', t => {
 const games=fixture(t); add(games,'withdrawn',{ status:'DIRECT_ONLY' });
 const sqlOutput=resolve(games,'build/repeatable.sql'); generatePublications({games,sqlOutput});
 assert.match(readFileSync(sqlOutput,'utf8'),/UPDATE game SET status='DRAFT'/);
 assert.deepEqual(mergeGameManifests([{slug:'withdrawn',status:'PUBLISHED'}],[],['withdrawn']),[]);
 assert.deepEqual(mergeGameManifests([{slug:'old',status:'SUSPENDED'}],[{slug:'old',status:'BETA'}]),[]);
});

test('first-publication proof expires on the next pinned revision', t => {
  const games=fixture(t);
  const git=(...args)=>execFileSync('git',args,{cwd:games,encoding:'utf8'}).trim();
  git('init','-q'); git('config','user.name','Test'); git('config','user.email','test@example.invalid');
  git('add','.'); git('commit','-qm','existing'); const before=git('rev-parse','HEAD');
  const descriptor=add(games,'never-seen'); git('add','.'); git('commit','-qm','first public upload'); const after=git('rev-parse','HEAD');
  const first=firstPublicationSlugs(games,before,after);
  assert.deepEqual(first,['never-seen']);
  assert.deepEqual(mergeGameManifests([],[descriptor],[],first).map(g=>g.slug),['never-seen']);
  writeFileSync(resolve(games,'never-seen/app.js'),'code update'); git('add','.'); git('commit','-qm','later');
  const later=firstPublicationSlugs(games,after,'HEAD');
  assert.deepEqual(later,[]);
  assert.deepEqual(mergeGameManifests([],[descriptor],[],later),[]);
});
test('new folders cannot take legacy public slugs, including DIRECT_ONLY claims', t => {
 const games=fixture(t); add(games,'unrelated',{slug:'snake'});
 assert.throws(()=>readPublications({games}),/unrelated historical game/);
 add(games,'unrelated',{slug:'snake',status:'DIRECT_ONLY'});
 assert.throws(()=>readPublications({games}),/unrelated historical game/);
});
test('sparse publication input generates the same resource without requiring game assets', t => {
 const games=fixture(t), metadata=JSON.parse(readFileSync(resolve(games,'bankshot-poc/metadata.json')));
 rmSync(resolve(games,'bankshot-poc'),{recursive:true}); mkdirSync(resolve(games,'bankshot-poc'));
 writeFileSync(resolve(games,'bankshot-poc/metadata.json'),JSON.stringify(metadata));
 assert.deepEqual(generatePublications({games,validateAssets:false}),[metadata]);
 assert.throws(()=>generatePublications({games}),/missing entryUrl/);
});
test('publication fingerprint errors fail shell jobs rather than silently skipping content', t => {
 const games=fixture(t);
 assert.throws(()=>execFileSync('bash',['-c','set -euo pipefail; PUBLICATION_CHANGE=$(node portal-fe/scripts/game-publication.mjs --changed --before invalid-ref --after HEAD); echo skipped'],{encoding:'utf8',stdio:'pipe'}));
 const workflow=readFileSync('.github/workflows/images.yml','utf8');
 assert.match(workflow,/PUBLICATION_CHANGE=\$\(node/);
 assert.match(workflow,/game-publication-legacy-slugs\.json\) JVM_SVCS/);
 assert.match(workflow,/GAME_FIRST_PUBLICATIONS=\$GAME_FIRST_PUBLICATIONS/);
});
