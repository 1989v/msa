/** Offline publication input shared by Gradle packaging, frontend builds and CI. */
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';

/**
 * Public metadata required by readPublicationInputs, independent of generated JSON.
 * Textual categories stay strings here; the validator enforces their allowed values.
 * Control, language and player hints are optional metadata, not publication requirements.
 * @typedef {object} PublicGameManifest
 * @property {string} slug
 * @property {string} title
 * @property {string} titleEn
 * @property {string} description
 * @property {string} descriptionEn
 * @property {string} thumbnailUrl
 * @property {string} entryUrl
 * @property {string} loadType
 * @property {string} orientation
 * @property {boolean} supportsMobile
 * @property {string} genre
 * @property {string[]} tags
 * @property {string} status
 * @property {boolean} [keyboard]
 * @property {boolean} [touch]
 * @property {string} [language]
 * @property {string} [playerMode]
 */

/**
 * @typedef {object} GamePublications
 * @property {PublicGameManifest[]} publicGames
 * @property {string[]} directOnly
 */

const PORTAL = resolve(dirname(fileURLToPath(import.meta.url)), '..');
// These two predate this contract and remain exclusively owned by versioned seeds.
export const LEGACY_METADATA = new Set(['last-lift', 'sheath-watch']);
const historicalSlugs = new Set(JSON.parse(readFileSync(new URL('./game-publication-legacy-slugs.json', import.meta.url), 'utf8')));
const slugPattern = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
export const REPEATABLE_NAME = 'R__public_game_manifests.sql';
// Hex UTF-8 literals avoid MySQL backslash/sql_mode differences, including JSON strings.
export const sqlString = value => `CONVERT(X'${Buffer.from(String(value), 'utf8').toString('hex')}' USING utf8mb4)`;
function assertSlugOwnership(folder, slug) {
  const ownsHistoricalFolder = folder === slug && LEGACY_STATIC.has(folder);
  if ((historicalSlugs.has(slug) || LEGACY_STATIC.has(slug)) && !ownsHistoricalFolder) {
    throw new Error(`${folder}: slug belongs to an unrelated historical game`);
  }
}

/** @returns {GamePublications} */
export function readPublicationInputs({ games = resolve(PORTAL, 'public/games'), validateAssets = true } = {}) {
  if (!existsSync(games) || readdirSync(games).every(name => name.startsWith('.'))) {
    throw new Error('Initialize the pinned games checkout before packaging');
  }
  const publicGames = [];
  const directOnly = [];
  const seen = new Set();
  const directories = readdirSync(games, { withFileTypes: true })
    .filter(dir => dir.isDirectory() && !dir.name.startsWith('.'))
    .sort((a, b) => a.name < b.name ? -1 : a.name > b.name ? 1 : 0);
  for (const dir of directories) {
    if (LEGACY_METADATA.has(dir.name)) continue;
    const base = resolve(games, dir.name);
    const metadata = resolve(base, 'metadata.json');
    const hasEntry = existsSync(resolve(base, 'index.html'));
    if (!existsSync(metadata)) {
      if (hasEntry && !LEGACY_STATIC.has(dir.name)) {
        throw new Error(`${dir.name}: playable upload needs metadata.json with BETA, PUBLISHED or DIRECT_ONLY status`);
      }
      continue;
    }
    const m = JSON.parse(readFileSync(metadata, 'utf8'));
    if (!hasEntry && !['BETA', 'PUBLISHED', 'DIRECT_ONLY'].includes(m.status)) continue;
    if (m.status === 'DIRECT_ONLY') {
      if (m.slug !== undefined && (typeof m.slug !== 'string' || !slugPattern.test(m.slug) || seen.has(m.slug))) {
        throw new Error(`${dir.name}: invalid or duplicate direct-only slug`);
      }
      if (m.slug) {
        assertSlugOwnership(dir.name, m.slug);
        seen.add(m.slug);
        directOnly.push(m.slug);
      }
      continue;
    }
    if (!['BETA', 'PUBLISHED'].includes(m.status)) {
      throw new Error(`${dir.name}: invalid publication status`);
    }
    if (typeof m.slug !== 'string' || !slugPattern.test(m.slug) || seen.has(m.slug)) {
      throw new Error(`${dir.name}: invalid or duplicate public slug`);
    }
    assertSlugOwnership(dir.name, m.slug);
    seen.add(m.slug);
    for (const key of ['title', 'titleEn', 'description', 'descriptionEn', 'thumbnailUrl']) {
      if (typeof m[key] !== 'string' || !m[key].trim()) throw new Error(`${dir.name}: missing ${key}`);
    }
    if (m.loadType !== 'IFRAME' || !['LANDSCAPE', 'PORTRAIT', 'BOTH'].includes(m.orientation) || typeof m.supportsMobile !== 'boolean') {
      throw new Error(`${dir.name}: invalid publication metadata`);
    }
    if (!['ACTION', 'ARCADE', 'CASUAL', 'DECIDER', 'DEFENSE', 'PUZZLE', 'RPG', 'STRATEGY', 'VERSUS'].includes(m.genre)) {
      throw new Error(`${dir.name}: invalid genre`);
    }
    if (!Array.isArray(m.tags) || m.tags.some(tag => !slugPattern.test(tag))) {
      throw new Error(`${dir.name}: invalid tags`);
    }
    if (!/\.(png|jpe?g|webp|avif)$/i.test(m.thumbnailUrl)) {
      throw new Error(`${dir.name}: thumbnail must be a raster social image`);
    }
    if (typeof m.entryUrl !== 'string' || !m.entryUrl.endsWith('.html')) {
      throw new Error(`${dir.name}: entryUrl must point to HTML`);
    }
    for (const key of ['entryUrl', 'thumbnailUrl']) {
      const prefix = `/games/${dir.name}/`;
      if (!m[key].startsWith(prefix) || m[key].includes('..') || m[key].includes('\\')) {
        throw new Error(`${dir.name}: unsafe ${key}`);
      }
      const asset = resolve(base, m[key].slice(prefix.length));
      if (validateAssets && (!existsSync(asset) || !statSync(asset).isFile())) {
        throw new Error(`${dir.name}: missing ${key}`);
      }
    }
    publicGames.push(m);
  }
  return { publicGames, directOnly };
}

export function readPublications(options) { return readPublicationInputs(options).publicGames; }
// Frozen historical static folders are exemptions, never discovery input.
const LEGACY_STATIC = new Set(JSON.parse(readFileSync(new URL('./game-publication-legacy.json', import.meta.url), 'utf8')));
export function registrationSql(m) {
  const q = sqlString;
  const columns = ['slug','title','description','title_en','description_en','thumbnail_url','cover_url','engine_type','load_type','entry_url','orientation','supports_mobile','developer_name','sdk_integrated','status','genre','tags','released_at','content_updated_at','created_at','updated_at'];
  const values = [m.slug,m.title,m.description,m.titleEn,m.descriptionEn,m.thumbnailUrl,m.thumbnailUrl,'HTML5','IFRAME',m.entryUrl,m.orientation,m.supportsMobile ? 1 : 0,'kgd',0,m.status,m.genre,JSON.stringify(m.tags)];
  const mutable = ['title','description','title_en','description_en','thumbnail_url','cover_url','entry_url','orientation','supports_mobile','genre','tags'];
  // Never write an existing status/release/counter. Even DRAFT/retired rows stay private.
  // Assign timestamps before fields: compare old values, so unrelated manifests don't refresh dates.
  const changed = mutable.map(c => `NOT (${c} <=> VALUES(${c}))`).join(' OR ');
  return `INSERT INTO game (${columns.join(', ')})
VALUES (${values.map(q).join(', ')}, @game_publication_now, @game_publication_now, @game_publication_now, @game_publication_now)
ON DUPLICATE KEY UPDATE content_updated_at=IF(${changed}, @game_publication_now, content_updated_at), updated_at=IF(${changed}, @game_publication_now, updated_at), ${mutable.map(c => `${c}=VALUES(${c})`).join(', ')};

INSERT INTO game_stats (game_id, play_count, rating_sum, rating_count, weekly_play_count)
SELECT id,0,0,0,0 FROM game WHERE slug=${q(m.slug)}
ON DUPLICATE KEY UPDATE play_count=play_count;

DELETE FROM game_tag_map WHERE game_id IN (SELECT id FROM game WHERE slug=${q(m.slug)});
INSERT INTO game_tag_map (game_id, tag_slug)
SELECT g.id,t.slug FROM game g JOIN game_tag t ON t.slug IN (${m.tags.length ? m.tags.map(q).join(', ') : 'NULL'})
WHERE g.slug=${q(m.slug)}
ON DUPLICATE KEY UPDATE tag_slug=VALUES(tag_slug);
`;
}
export function repeatableSql(manifests, directOnly = []) {
  return '-- Generated from opted-in game metadata; never edit build output.\nSET @game_publication_now = NOW(6);\n\n' + manifests.map(registrationSql).join('\n') + directOnly.map(slug => `\nUPDATE game SET status='DRAFT', updated_at=@game_publication_now WHERE slug=${sqlString(slug)} AND status IN ('BETA','PUBLISHED');\n`).join('');
}
export function generatePublications({ games, sqlOutput, frontendOutput, validateAssets = true } = {}) {
  const inputs = readPublicationInputs({ games, validateAssets });
  const manifests = inputs.publicGames;
  for (const [path, body] of [[sqlOutput, repeatableSql(manifests, inputs.directOnly)], [frontendOutput, JSON.stringify(inputs, null, 2)+'\n']]) {
    if (path) { mkdirSync(dirname(path), { recursive:true }); writeFileSync(path, body); }
  }
  return manifests;
}
function revisionMetadata(games, revision) {
  const paths = execFileSync('git', ['ls-tree', '-r', '--name-only', revision], { cwd: games, encoding: 'utf8' })
    .trim().split('\n').filter(path => /^[^/]+\/metadata\.json$/.test(path)).sort();
  return paths.map(path => ({
    path,
    raw: execFileSync('git', ['show', `${revision}:${path}`], { cwd: games, encoding: 'utf8' }),
  }));
}

export function publicationFingerprint(games, revision) {
  const hash = createHash('sha256');
  for (const { path, raw } of revisionMetadata(games, revision)) {
    if (!LEGACY_METADATA.has(path.split('/')[0])) hash.update(path + '\0').update(raw);
  }
  return hash.digest('hex');
}

/** Only a newly declared slug absent from the previous pinned metadata can bootstrap SEO. */
export function firstPublicationSlugs(games, before, after) {
  const previous = new Set([...historicalSlugs, ...LEGACY_STATIC]);
  for (const { raw } of revisionMetadata(games, before)) {
    const metadata = JSON.parse(raw);
    if (metadata.slug) previous.add(metadata.slug);
  }
  return revisionMetadata(games, after).flatMap(({ path, raw }) => {
    const metadata = JSON.parse(raw);
    const optedIn = !LEGACY_METADATA.has(path.split('/')[0]) && ['BETA', 'PUBLISHED'].includes(metadata.status);
    return optedIn && slugPattern.test(metadata.slug) && !previous.has(metadata.slug) ? [metadata.slug] : [];
  });
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const args = process.argv.slice(2);
  const opt = name => {
    const index = args.indexOf(name);
    return index < 0 ? undefined : args[index + 1];
  };
  const games = resolve(PORTAL, 'public/games');
  if (args.includes('--first-publications')) {
    console.log(JSON.stringify(firstPublicationSlugs(games, opt('--before'), opt('--after'))));
  } else if (args.includes('--changed')) {
    const changed = publicationFingerprint(games, opt('--before')) !== publicationFingerprint(games, opt('--after'));
    console.log(changed ? 'changed' : 'unchanged');
  } else {
    const manifests = generatePublications({
      sqlOutput: opt('--sql-output'),
      frontendOutput: opt('--frontend-output'),
      validateAssets: !args.includes('--metadata-only'),
    });
    console.log(`Game publication gate passed (${manifests.length} public manifests)`);
  }
}
