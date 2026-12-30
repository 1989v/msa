#!/usr/bin/env python3
"""Build destination-level Odii texts from reviewed, local API snapshots. No network."""
import argparse
import csv
import json
import re
from pathlib import Path
from odii import clean_text, write_json, IngestionError, SOURCE

ROOT = Path(__file__).resolve().parents[2]


def build(csv_path, cache, sites_path, output, manifest):
    sites = json.loads(sites_path.read_text())
    documents, index, seen = {}, {}, set()
    for row in csv.DictReader(csv_path.read_text(encoding='utf-8-sig').splitlines()):
        matches = [s for s in sites if s['title'] == row['3D 명소']]
        if len(matches) != 1:
            raise IngestionError('Destination name must match exactly once')
        site = matches[0]
        tid = row['한국어 테마 ID']
        if not tid.isdigit() or not re.fullmatch(r'[a-z0-9-]+', site['id']) or site['id'] in seen:
            raise IngestionError('Invalid or duplicate destination identity')
        seen.add(site['id'])
        counts = {}
        for lang in ('ko', 'en'):
            files = list(cache.glob(f'{lang}-{tid}-*.json'))
            if len(files) > 1:
                raise IngestionError('Ambiguous theme language')
            if not files:
                continue
            records = json.loads(files[0].read_text())
            stories, ids = [], set()
            for item in records:
                identity = tuple(str(item.get(k, '')) for k in ('langCode', 'tid', 'tlid', 'stid', 'stlid'))
                if identity[:2] != (lang, tid) or not all(k.isdigit() for k in identity[1:]):
                    raise IngestionError('Theme/story identity mismatch')
                if files[0].name != f'{lang}-{tid}-{identity[2]}.json' or identity in ids:
                    raise IngestionError('Duplicate or mismatched story identity')
                ids.add(identity)
                script = item.get('script')
                if identity[:4] == ('en', '233', '650', '969') and isinstance(script, str):
                    # Reviewed literal poem title; normalize brackets only for this source identity.
                    script = script.replace('<The Good Old Seongsanpo Sea>', '〈The Good Old Seongsanpo Sea〉')
                text = clean_text(script)
                title = clean_text(item.get('storyTitle') or item.get('title'))
                stories.append(dict(zip(('lang', 'tid', 'tlid', 'stid', 'stlid'), identity),
                                    title=title, text=text))
            if stories:
                counts[lang] = len(stories)
                documents[f'{site["id"]}-{lang}'] = {'siteId': site['id'], 'lang': lang,
                    'association': 'theme', 'source': SOURCE, 'stories': stories}
        if counts:
            index[site['id']] = counts
    for path in output.glob('*.json'):
        old = json.loads(path.read_text())
        if old.get('lang') in ('ko', 'en', 'ja', 'zh-CN') and old.get('source') == SOURCE:
            for story in old['stories']:
                clean_text(story['title'])
                clean_text(story['text'])
            if path.stem not in documents:
                documents[path.stem] = old
                index.setdefault(old['siteId'], {})[old['lang']] = len(old['stories'])
    # All validation completes before public writes. This directory is dedicated to this generator.
    for name, document in documents.items():
        write_json(output / f'{name}.json', document)
    for path in output.glob('*.json'):
        if path.stem not in documents:
            path.unlink()
    write_json(manifest, index)
    return {'sites': len(index), 'ko': sum(x.get('ko', 0) for x in index.values()),
            'en': sum(x.get('en', 0) for x in index.values())}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', type=Path, required=True)
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--sites', type=Path, default=ROOT / 'src/pages/place/tour3d/sites.json')
    parser.add_argument('--output', type=Path, default=ROOT / 'public/destination-stories')
    parser.add_argument('--manifest', type=Path, default=ROOT / 'src/pages/place/odii-site-stories.json')
    args = parser.parse_args()
    print(json.dumps(build(args.csv, args.cache, args.sites, args.output, args.manifest)))
