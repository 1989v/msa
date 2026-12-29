#!/usr/bin/env python3
"""Bounded official Odii transcript ingestion. Offline unless --fetch is explicit."""
import argparse
import hashlib
import html
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.parse import parse_qs, unquote, urlencode, urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler

SOURCE = 'https://www.data.go.kr/data/15101971/openapi.do'
ENDPOINT = 'https://apis.data.go.kr/B551011/Odii/storyBasedList'
ROOT = Path(__file__).resolve().parents[2]
MAX_TEXT = 50000


class IngestionError(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise IngestionError('API redirect refused')


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    temporary.replace(path)


def targets(sites):
    result = []
    for site in sites:
        if not re.fullmatch(r'[a-z0-9-]+', site['id']):
            raise IngestionError('Unsafe site ID')
        for point in site['points']:
            for lang, field in [('ko', 'audioUrl'), ('en', 'audioUrlEn')]:
                url = urlsplit(point.get(field, ''))
                if url.hostname != 'www.odii.kr':
                    continue
                query = parse_qs(url.query)
                keys = ['tid', 'tlid', 'sid', 'slid']
                if query.get('lang') != [lang] or any(
                    len(query.get(k, [])) != 1 or not query[k][0].isdigit() for k in keys
                ):
                    raise IngestionError('Invalid Odii binding')
                result.append(dict(siteId=site['id'], pointId=point['id'], lang=lang,
                                   **{k: query[k][0] for k in keys}))
    return result


def clean_text(value):
    if not isinstance(value, str) or not value.strip() or len(value) > MAX_TEXT:
        raise IngestionError('Missing or oversized transcript')
    # Line breaks are normalized; Korean book-title brackets remain plain text.
    value = re.sub(r'<br\s*/?>', '\n', value, flags=re.I)
    value = html.unescape(value).replace('\r\n', '\n').strip()
    checked = re.sub(r'<<[가-힣][^<>\n]{0,200}>>|<[가-힣][^<>\n]{0,200}>', '', value)
    if '<' in checked or '>' in checked or any(ord(c) < 32 and c not in '\n\t' for c in value):
        raise IngestionError('Unsupported transcript markup/control characters')
    if not value or len(value) > MAX_TEXT:
        raise IngestionError('Invalid transcript length')
    return value


def page_items(payload, group, page):
    try:
        response = payload['response']
        if str(response['header']['resultCode']) != '0000' and str(response['header']['resultCode']) != '00':
            raise IngestionError('API returned an error status')
        body = response['body']
        if any(not re.fullmatch(r'[0-9]+', str(body[k]))
               for k in ['totalCount', 'pageNo', 'numOfRows']):
            raise IngestionError('Invalid API pagination number')
        total = int(body['totalCount'])
        expected_rows = min(100, max(0, total - (page - 1) * 100))
        reported_rows = int(body['numOfRows'])
        if total < 0 or int(body['pageNo']) != page or reported_rows not in (100, expected_rows):
            raise IngestionError('Invalid API pagination')
        container = body.get('items')
        if container not in (None, '') and not isinstance(container, dict):
            raise IngestionError('Invalid API items container')
        items = container.get('item', []) if isinstance(container, dict) else []
        if isinstance(items, dict):
            items = [items]
        if not isinstance(items, list) or len(items) != expected_rows:
            raise IngestionError('Invalid API items')
        normalized = []
        for item in items:
            if not isinstance(item, dict):
                raise IngestionError('Invalid API item')
            if tuple(str(item.get(k, '')) for k in ['langCode', 'tid', 'tlid']) != group:
                raise IngestionError('API locale or theme mismatch')
            if not all(str(item.get(k, '')).isdigit() for k in ['stid', 'stlid']):
                raise IngestionError('Invalid API story identity')
            record = {k: str(item[k]) for k in ['langCode', 'tid', 'tlid', 'stid', 'stlid']}
            record['script'] = item.get('script')
            normalized.append(record)
        return total, normalized
    except (KeyError, TypeError, ValueError):
        raise IngestionError('Unsupported API response schema') from None


class Client:
    def __init__(self, cache, fetch=False, max_requests=100, delay=0.3):
        self.cache, self.fetch = cache, fetch
        self.remaining, self.delay, self.last = max_requests, max(delay, 0.2), 0.0

    def page(self, group, page):
        parameters = dict(zip(['langCode', 'tid', 'tlid'], group))
        parameters.update(pageNo=page, numOfRows=100, MobileOS='ETC', MobileApp='Tour3D', _type='json')
        token = hashlib.sha256(json.dumps(parameters, sort_keys=True).encode()).hexdigest()
        path = self.cache / (token + '.json')
        if not self.fetch:
            if not path.exists():
                raise IngestionError('Offline cache incomplete; fetch with ODII_API_KEY first')
            payload = json.loads(path.read_text())
            page_items(payload, group, page)
            return payload
        if self.remaining <= 0:
            raise IngestionError('Request budget exhausted')
        key = os.environ.get('ODII_API_KEY', '').strip()
        if not key:
            raise IngestionError('ODII_API_KEY is required for --fetch')
        self.remaining -= 1
        time.sleep(max(0, self.delay - (time.monotonic() - self.last)))
        parameters['serviceKey'] = unquote(key)
        try:
            request = Request(ENDPOINT + '?' + urlencode(parameters), headers={'Accept': 'application/json'})
            with build_opener(NoRedirect()).open(request, timeout=25) as response:
                raw = response.read(8_000_001)
            if len(raw) > 8_000_000:
                raise IngestionError('API response exceeded size limit')
            payload = json.loads(raw)
            total, items = page_items(payload, group, page)
            # Cache only documented data fields, never request URLs, keys, or error bodies.
            payload = {'response': {'header': {'resultCode': '0000'}, 'body': {
                'totalCount': total, 'pageNo': page, 'numOfRows': 100, 'items': {'item': items}}}}
            write_json(path, payload)
            return payload
        except IngestionError:
            raise
        except Exception:
            # urllib errors include the full URL and credential: deliberately suppress them.
            raise IngestionError('API request failed; no public output changed') from None
        finally:
            self.last = time.monotonic()


def ingest(sites, client, output, manifest, max_pages=10):
    bindings = targets(sites)
    records = {}
    for group in sorted({(x['lang'], x['tid'], x['tlid']) for x in bindings}):
        gathered, expected = [], None
        for page in range(1, max_pages + 1):
            total, items = page_items(client.page(group, page), group, page)
            if expected is not None and total != expected:
                raise IngestionError('API changed during pagination')
            expected = total
            gathered.extend(items)
            if len(gathered) >= total:
                break
            if not items:
                raise IngestionError('Incomplete pagination')
        if len(gathered) != expected:
            raise IngestionError('Page budget exhausted or inconsistent total')
        for item in gathered:
            identity = (item['langCode'], item['tid'], item['tlid'], item['stid'], item['stlid'])
            if identity in records:
                raise IngestionError('Duplicate API identity')
            records[identity] = item
    documents = {}
    for binding in bindings:
        identity = tuple(binding[k] for k in ['lang', 'tid', 'tlid', 'sid', 'slid'])
        item = records.get(identity)
        if item is None:
            continue
        story = {k: binding[k] for k in ['pointId', 'lang', 'tlid', 'slid']}
        story['text'] = clean_text(item['script'])
        documents.setdefault(binding['siteId'], []).append(story)
    # Complete validation precedes any public mutation. Empty responses cannot erase valid data.
    if bindings and not documents:
        raise IngestionError('No matched transcripts; refusing empty publication')
    for site_id, stories in sorted(documents.items()):
        existing = output / f'{site_id}.json'
        if existing.exists():
            old = json.loads(existing.read_text())
            if old.get('source') == SOURCE and old.get('siteId') == site_id:
                stories.extend(s for s in old.get('stories', []) if s.get('lang') in ('ja', 'zh-CN'))
        write_json(output / (site_id + '.json'), {
            'siteId': site_id, 'source': SOURCE,
            'rights': {'provider': 'Korea Tourism Organization', 'license': 'No usage restrictions',
                       'licenseSource': SOURCE, 'endpoint': ENDPOINT},
            'stories': stories})
    for path in output.glob('*.json'):
        if path.stem not in documents:
            path.unlink()
    write_json(manifest, sorted(documents))
    return {'eligible': len(bindings), 'matched': sum(map(len, documents.values())),
            'sites': len(documents), 'missing': len(bindings) - sum(map(len, documents.values()))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sites', type=Path, default=ROOT / 'src/pages/place/tour3d/sites.json')
    parser.add_argument('--output', type=Path, default=ROOT / 'public/dioramas/odii')
    parser.add_argument('--manifest', type=Path, default=ROOT / 'src/pages/place/tour3d/odii-available.json')
    parser.add_argument('--cache', type=Path, required=True, help='Local non-public response cache')
    parser.add_argument('--fetch', action='store_true', help='Refresh from official HTTPS API')
    parser.add_argument('--max-requests', type=int, default=100)
    parser.add_argument('--max-pages', type=int, default=10)
    args = parser.parse_args()
    if not 1 <= args.max_requests <= 500 or not 1 <= args.max_pages <= 20:
        parser.error('Budgets must be 1..500 requests and 1..20 pages')
    try:
        print(json.dumps(ingest(json.loads(args.sites.read_text()),
                               Client(args.cache, args.fetch, args.max_requests),
                               args.output, args.manifest, args.max_pages)))
    except (IngestionError, OSError, ValueError) as error:
        print('Odii ingestion failed: ' + (str(error) if isinstance(error, IngestionError) else 'invalid local input'), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
