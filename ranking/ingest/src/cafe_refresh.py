"""Bounded incremental official cafe refresh; never calls the replace-brand bulk API."""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import gzip
import hashlib
import importlib
import json
import multiprocessing
import ssl
import os
from pathlib import Path
import re
import threading
import time
from urllib.parse import urlparse, urlencode, urljoin
from urllib.request import Request, build_opener, HTTPRedirectHandler, HTTPSHandler, urlopen
import uuid
from urllib.error import HTTPError
from zoneinfo import ZoneInfo

from src import cafe_public_nutrition

STATES = {'ok', 'partial', 'review', 'failed', 'unknown'}
KST = ZoneInfo('Asia/Seoul')

def today():
    return datetime.now(KST).date().isoformat()

def request_key(url, data=None):
    body = data if isinstance(data, bytes) else str(data or '').encode()
    return url if not body else url + '#body=' + hashlib.sha256(body).hexdigest()

def rotate(items, cursor, key):
    items = list(items)
    keys = [key(item) for item in items]
    if cursor in keys:
        index = keys.index(cursor) + 1
        return items[index:] + items[:index]
    return items

class BudgetError(RuntimeError):
    pass

class SafeRedirect(HTTPRedirectHandler):
    def __init__(self, hosts=None):
        self.hosts = hosts
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        # Every hop must return to Fetcher for validation/accounting/throttling.
        return None

# Intermediates that official servers omit from the handshake; each chains to a root already in the system store.
EXTRA_INTERMEDIATES = Path(__file__).parent / 'certs'

def tls_context():
    context = ssl.create_default_context()
    for certificate in sorted(EXTRA_INTERMEDIATES.glob('*.pem')):
        context.load_verify_locations(certificate)
    return context

def _network_worker(url, data, headers, timeout, limit, conn):
    try:
        with build_opener(SafeRedirect(), HTTPSHandler(context=tls_context())).open(Request(url, data=data, headers=headers), timeout=timeout) as response:
            conn.send(('ok', response.read(limit + 1), dict(response.headers)))
    except HTTPError as error:
        conn.send(('http', error.code, dict(error.headers)))
    except Exception as error:
        conn.send(('error', type(error).__name__))
    finally:
        conn.close()

def bounded_http(url, data, headers, timeout, limit, deadline):
    """Terminate the whole HTTP operation at an absolute deadline, even slow-drip headers/body."""
    remaining = min(timeout, deadline - time.monotonic())
    if remaining <= 0:
        raise BudgetError('http_deadline')
    ctx = multiprocessing.get_context('spawn')
    parent, child = ctx.Pipe()
    process = ctx.Process(target=_network_worker, args=(url, data, headers, remaining, limit, child))
    process.start(); child.close()
    try:
        if not parent.poll(max(0, min(remaining, deadline-time.monotonic()))):
            raise BudgetError('http_deadline')
        result = parent.recv()
        if result[0] == 'http':
            raise HTTPError(url, result[1], 'official_http_status', result[2], None)
        if result[0] != 'ok':
            raise BudgetError(result[1])
        return result[1], result[2]
    finally:
        if process.is_alive(): process.terminate()
        process.join(timeout=1)
        parent.close()

class Fetcher:
    """Host locks live in the parent; terminating a parser cannot strand a shared host lock."""
    def __init__(self, interval=1.3, timeout=10, max_requests=1500, max_response=4*1024*1024, max_bytes=64*1024*1024, opener_factory=None):
        self.interval, self.timeout = interval, timeout
        self.max_requests, self.max_response, self.max_bytes = max_requests, max_response, max_bytes
        self.locks, self.last, self.guard = {}, {}, threading.Lock()
        self.opener_factory = opener_factory
    def fetch(self, url, data, headers, hosts, budget, deadline, hops=0, restricted_paths=None):
        if hops > 5: raise BudgetError('redirect_limit')
        parsed = urlparse(url)
        if parsed.scheme != 'https' or parsed.hostname not in hosts or parsed.username or parsed.port not in (None, 443):
            raise BudgetError('outside_official_hosts')
        if parsed.hostname in (restricted_paths or {}) and (parsed.path not in restricted_paths[parsed.hostname] or parsed.query or parsed.fragment):
            raise BudgetError('outside_official_reference_paths')
        if budget['requests'] >= self.max_requests or budget['bytes'] >= self.max_bytes or time.monotonic() >= deadline:
            raise BudgetError('brand_budget_exhausted')
        with self.guard:
            lock = self.locks.setdefault(parsed.hostname, threading.Lock())
        remaining = deadline - time.monotonic()
        if remaining <= 0 or not lock.acquire(timeout=remaining):
            raise BudgetError('host_wait_deadline')
        try:
            wait = self.interval - (time.monotonic() - self.last.get(parsed.hostname, 0))
            if wait > 0:
                if time.monotonic() + wait >= deadline:
                    raise BudgetError('host_rate_deadline')
                time.sleep(wait)
            self.last[parsed.hostname] = time.monotonic()
            budget['requests'] += 1
            if hops == 0: budget['cursor'] = request_key(url, data)
            payload = data.encode() if isinstance(data, str) else data
            request_headers = {'User-Agent': 'Mozilla/5.0', 'Accept-Encoding': 'identity'}
            request_headers.update(headers or {})
            req = Request(url, data=payload, headers=request_headers)
            redirect = None
            try:
                if self.opener_factory:  # Offline deterministic test transport.
                    with self.opener_factory(hosts).open(req, timeout=min(self.timeout, max(.1, deadline-time.monotonic()))) as response:
                        content, response_headers = response.read(self.max_response + 1), response.headers
                else:
                    content, response_headers = bounded_http(url, payload, request_headers, self.timeout, self.max_response, deadline)
            except HTTPError as error:
                if error.code not in (301, 302, 303, 307, 308) or not error.headers.get('Location'):
                    raise
                redirect = urljoin(url, error.headers['Location'])
                redirect_data = payload if error.code in (307, 308) else None
            if redirect is None:
                if len(content) > self.max_response:
                    raise BudgetError('response_too_large')
                if response_headers.get('Content-Encoding') == 'gzip':
                    import io
                    content = gzip.GzipFile(fileobj=io.BytesIO(content)).read(self.max_response + 1)
                if len(content) > self.max_response or budget['bytes'] + len(content) > self.max_bytes:
                    raise BudgetError('response_bytes_exhausted')
                budget['bytes'] += len(content)
                return content
        finally:
            lock.release()
        # Release source host before acquiring the redirected host (possibly the same host).
        return self.fetch(redirect, redirect_data, headers, hosts, budget, deadline, hops + 1, restricted_paths)

def _collect_worker(module_name, brand, previous, cursor, conn):
    def fetch(url, *, data=None, headers=None):
        conn.send(('fetch', url, data, headers))
        kind, value = conn.recv()
        if kind == 'error':
            raise BudgetError(value)
        return value
    store_cursor = None
    if isinstance(cursor, str) and cursor.startswith('{'):
        try:
            saved = json.loads(cursor)
            cursor, store_cursor = saved.get('menu'), saved.get('store')
        except (ValueError, AttributeError):
            pass
    fetch.order_store_urls = lambda urls: rotate(urls, store_cursor, lambda url: request_key(url))
    fetch.order_urls = lambda urls: rotate(urls, cursor, lambda url: request_key(url))
    fetch.order_requests = lambda requests: rotate(requests, cursor, lambda item: request_key(item[0], item[1]))
    try:
        if module_name in ('src.cafe_brands_a', 'src.cafe_brands_b'):
            from .cafe_native import collect as collect_native
            conn.send(('native', collect_native(brand, fetch, previous)))
        result = importlib.import_module(module_name).collect(brand, fetch, previous)
        conn.send(('result', result))
    except BaseException as error:
        conn.send(('error', type(error).__name__))
    finally:
        conn.close()

def collect_brand(module_name, brand, config, previous, fetcher, seconds, cursor=None, global_deadline=None):
    started = time.monotonic()
    deadline = min(started + seconds, global_deadline or float('inf'))
    hosts = set(config.get('hosts', []))
    hosts.update(urlparse(url).hostname for url in config.get('seeds', []) if urlparse(url).hostname)
    budget = {'requests': 0, 'bytes': 0, 'cursor': cursor}
    observations = []
    fallback = {'rows': [], 'milk': [], 'observations': [], 'status': 'failed', 'details': {}}
    if started >= deadline:
        return {**fallback, 'details': {'reason': 'run_deadline', 'cursor': cursor}}
    parent, child = multiprocessing.get_context('spawn').Pipe()
    process = multiprocessing.get_context('spawn').Process(target=_collect_worker, args=(module_name, brand, previous, cursor, child))
    process.start(); child.close()
    result = None
    native = {}
    fetch_deadline = deadline - min(5, max(.2, seconds / 10))
    try:
        while time.monotonic() < deadline:
            if not parent.poll(.1):
                if not process.is_alive():
                    break
                continue
            try:
                event = parent.recv()
            except EOFError:
                break
            if event[0] == 'fetch':
                _, url, data, headers = event
                try:
                    body = fetcher.fetch(url, data, headers, hosts, budget, fetch_deadline, restricted_paths=config.get('restrictedPaths'))
                    quote = re.sub(r'<[^>]+>', ' ', body.decode('utf-8', errors='replace'))
                    quote = re.sub(r'\s+', ' ', quote)[:500]
                    observations.append({'sourceUrl': url, 'requestKey': request_key(url, data), 'checkedAt': today(), 'kind': 'official_page', 'sha256': hashlib.sha256(body).hexdigest(), 'bytes': len(body), 'quote': quote})
                    parent.send(('ok', body))
                except Exception as error:
                    observations.append({'sourceUrl': url, 'checkedAt': today(), 'kind': 'fetch_failed', 'error': type(error).__name__, **({'httpStatus': error.code} if isinstance(error, HTTPError) else {})})
                    parent.send(('error', type(error).__name__ + ': ' + str(error)[:100]))
            elif event[0] == 'native':
                native = event[1]
                budget['cursor'] = cursor  # Targeted checks do not advance the fair discovery cursor.
            elif event[0] == 'result':
                result = event[1]; break
            else:
                fallback['details']['reason'] = event[1]; break
        if result is None:
            result = {**fallback, 'status': 'partial' if observations else 'failed'}
            result['details'] = {**fallback['details'], 'reason': fallback['details'].get('reason', 'brand_deadline')}
        if native:
            combined = {m['drinkKey']: m for m in native.get('milk', [])}
            for item in result.get('milk', []):
                if item.get('drinkKey'): combined[item['drinkKey']] = item
            result['milk'] = list(combined.values()) + [m for m in result.get('milk', []) if not m.get('drinkKey')]
            result['observations'] = native.get('observations', []) + result.get('observations', [])
            if combined: result.setdefault('details', {})['milkStatus'] = 'partial'
        if result.get('status') not in STATES:
            result['status'] = 'review'
        details = dict(result.get('details') or {})
        details.update({'cursor': budget['cursor'], 'requestCount': budget['requests'], 'bytes': budget['bytes'], 'elapsedSeconds': round(time.monotonic()-started, 3)})
        if details.get('storeCursor'):
            details['cursor'] = json.dumps({'menu': budget['cursor'], 'store': details['storeCursor']}, sort_keys=True)
        if budget['requests'] >= fetcher.max_requests or time.monotonic() >= deadline:
            result['status'] = 'partial'
            details['coverage'] = 'partial_budget'
        return {**result, 'details': details, 'observations': (list(result.get('observations') or []) + observations)[:1000]}
    finally:
        if process.is_alive():
            process.terminate()
        process.join(timeout=2)
        parent.close()

def api_json(base, path, payload=None, timeout=10):
    body = None if payload is None else json.dumps(payload, ensure_ascii=False, sort_keys=True).encode()
    data, _ = bounded_http(base.rstrip('/') + path, body, {'Content-Type': 'application/json'}, timeout, 16*1024*1024, time.monotonic()+timeout)
    if len(data) > 16*1024*1024:
        raise BudgetError('api_response_too_large')
    result = json.loads(data)
    if not result.get('success'):
        raise RuntimeError('internal_api_rejected')
    return result.get('data')

def previous_rows(base, brand, timeout=10, deadline=None):
    rows = []
    for page in range(50):
        remaining = min(timeout, (deadline or float('inf')) - time.monotonic())
        if remaining <= 0: raise BudgetError('previous_catalogue_deadline')
        response = api_json(base, '/api/v1/ranking/cafe/drinks?' + urlencode({'brand': brand, 'size': 200, 'page': page}), timeout=remaining)
        rows.extend(response['content'])
        if len(rows) >= response['totalElements']:
            return rows
    raise BudgetError('previous_catalogue_too_large')

def without_observation_nulls(value):
    """Unknown optional observational fields are absent, never null map members."""
    if isinstance(value, dict):
        return {key: without_observation_nulls(item) for key, item in value.items() if item is not None}
    if isinstance(value, (list, tuple)):
        return [without_observation_nulls(item) for item in value if item is not None]
    return value

def normalize_result(run_id, brand, result):
    details = dict(result.get('details') or {})
    status = result.get('status') if result.get('status') in STATES else 'review'
    rows = []
    for row in result.get('rows') or []:
        if row.get('drinkKey') and 'fields' in row:
            fields = dict(row['fields'])
            raw = fields.pop('rawNutrition', row.get('rawNutrition'))
            rows.append({'drinkKey': row['drinkKey'], 'fields': {key: str(value) if value is not None else None for key, value in fields.items()}, 'rawNutrition': raw, 'sourceUrl': row.get('sourceUrl'), 'checkedAt': row.get('checkedAt', today())})
        else:
            rows.append({'newRow': row})
    recipe_milk, scope_observations = [], []
    for milk in result.get('milk') or []:
        if milk.get('scope') == 'recipe' and milk.get('drinkKey'):
            allowed = {'drinkKey', 'sourceUrl', 'checkedAt', 'status', 'options', 'quote', 'scope', 'temperature', 'sizeLabel', 'volumeMl', 'kcal', 'sugarG', 'caffeineMg', 'caffeineStatus', 'nativeMilk', 'lactoseFreeRecipeKey', 'oatRecipeKey'}
            recipe_milk.append({key: value for key, value in milk.items() if key in allowed})
        else:
            scope_observations.append({'kind': 'milk_scope_observation', **milk})
    observations = scope_observations + list(result.get('observations') or [])
    details['observationCount'] = len(observations)
    return {'runId': run_id, 'brandSlug': brand, 'status': status,
            'menuStatus': details.get('menuStatus') if details.get('menuStatus') in STATES else status,
            'milkStatus': details.get('milkStatus') if details.get('milkStatus') in STATES else ('partial' if result.get('milk') else 'unknown'),
            'rows': rows, 'milk': recipe_milk, 'observations': without_observation_nulls(observations[:1000]), 'details': without_observation_nulls(details)}

# Brands whose own site restricts reuse; cafe_public_nutrition supplies these from the public dataset.
PUBLIC_DATA_BRANDS = frozenset(cafe_public_nutrition.BRANDS)

def registry():
    result = {}
    for name in ('src.cafe_brands_a', 'src.cafe_brands_b'):
        module = importlib.import_module(name)
        for brand, config in module.BRANDS.items():
            if brand in result:
                raise ValueError('duplicate_brand:' + brand)
            result[brand] = (name, config)
    return result

def write_report(path, report):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    temporary.replace(path)

def run(args):
    brands = registry()
    selected = args.brands.split(',') if args.brands else sorted(set(brands) - PUBLIC_DATA_BRANDS)
    if any(brand not in brands for brand in selected):
        raise ValueError('unknown_brand')
    run_id = args.run_id or str(uuid.uuid4())
    report = {'runId': run_id, 'dryRun': args.dry_run, 'startedAt': datetime.now(KST).isoformat(), 'brands': {}}
    write_report(args.report, report)
    try:
        latest = api_json(args.base_url, '/internal/ranking/cafe/refresh', timeout=args.request_timeout) or []
        cursors = {item['result']['brandSlug']: item.get('details', {}).get('cursor') for item in latest}
    except Exception:
        cursors = {}
    fetcher = Fetcher(args.min_interval, args.request_timeout, args.max_requests)
    deadline = time.monotonic() + args.run_timeout
    def one(brand):
        if time.monotonic() >= deadline:
            return {'collection': {'status': 'failed', 'details': {'reason': 'run_deadline'}}, 'publication': 'failed', 'publishedRows': 0}
        module, config = brands[brand]
        try:
            prior = previous_rows(args.base_url, brand, min(args.api_timeout, 30), min(deadline, time.monotonic()+60))
            previous_ok = True
        except Exception:
            prior, previous_ok = [], False
        result = collect_brand(module, brand, config, prior, fetcher, args.brand_timeout, cursors.get(brand), deadline)
        if not previous_ok:
            result.setdefault('details', {})['menuStatus'] = 'review'
            result['details']['previousCatalogue'] = 'unavailable'
        payload = normalize_result(run_id, brand, result)
        published = None
        if not args.dry_run:
            for attempt in range(2):
                try:
                    published = api_json(args.base_url, '/internal/ranking/cafe/refresh', payload, min(args.api_timeout, max(1, deadline-time.monotonic())))
                    break
                except Exception as error:
                    result.setdefault('details', {})['publicationError'] = type(error).__name__
                    if isinstance(error, HTTPError) and error.code < 500 or time.monotonic() >= deadline or attempt == 1:
                        break
                    # Same run ID and body make timeout/5xx retries transactionally idempotent.
                    time.sleep(1)
        return {'collection': result, 'published': published, 'publication': 'dry_run' if args.dry_run else 'committed' if published is not None else 'failed', 'discoveredRows': len(result.get('rows') or []), 'publishedRows': published.get('changedRows', 0) if published else 0}
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        pending = {executor.submit(one, brand): brand for brand in selected}
        for future in as_completed(pending):
            brand = pending[future]
            try:
                report['brands'][brand] = future.result()
            except Exception as error:
                report['brands'][brand] = {'collection': {'status': 'failed', 'details': {'error': type(error).__name__}}, 'publication': 'failed', 'publishedRows': 0}
            write_report(args.report, report)
            item = report['brands'][brand]
            print(f"{brand}: {item['collection'].get('status')} discovered={item.get('discoveredRows', 0)} published={item['publishedRows']} ({item['publication']})", flush=True)
    report['finishedAt'] = datetime.now(KST).isoformat(); write_report(args.report, report)
    return report

def unsuccessful(items):
    return any(item['publication'] == 'failed' or 'transaction_rolled_back' in (item.get('published') or {}).get('errors', []) for item in items) or bool(items) and all(item['collection'].get('status') == 'failed' for item in items)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', default=os.environ.get('RANKING_API', 'http://content:8097'))
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--brands', help='comma-separated exact slugs; default all registered brands')
    parser.add_argument('--report', default='/tmp/cafe-refresh-report.json')
    parser.add_argument('--run-id')
    parser.add_argument('--brand-timeout', type=float, default=900)
    parser.add_argument('--run-timeout', type=float, default=6000)
    parser.add_argument('--request-timeout', type=float, default=10)
    parser.add_argument('--api-timeout', type=float, default=120)
    parser.add_argument('--min-interval', type=float, default=1.3)
    parser.add_argument('--max-requests', type=int, default=1500)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    if not (0 < args.brand_timeout <= 1800 and 0 < args.run_timeout <= 6600 and 0 < args.request_timeout <= 30 and 0 < args.api_timeout <= 180 and args.min_interval >= 1.3 and 1 <= args.workers <= 4 and 1 <= args.max_requests <= 3000):
        parser.error('finite safe limits required')
    report = run(args)
    items = list(report['brands'].values())
    if unsuccessful(items):
        raise SystemExit(1)

if __name__ == '__main__':
    main()
