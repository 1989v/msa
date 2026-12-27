import gzip
import io
import json
from pathlib import Path
import tempfile
import ssl
import time
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from urllib.error import HTTPError
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading
from src.cafe_refresh import BudgetError, Fetcher, SafeRedirect, collect_brand, normalize_result, registry, request_key, rotate, write_report, run, tls_context, unsuccessful, bounded_http

class Response(io.BytesIO):
    def __init__(self, body, headers=None):
        super().__init__(body); self.headers = headers or {}
class Opener:
    def __init__(self, response, calls):
        self.response, self.calls = response, calls
    def open(self, request, timeout):
        self.calls.append((request.full_url, timeout)); return Response(*self.response)

class CafeRefreshRuntimeTest(unittest.TestCase):
    def test_default_run_leaves_public_data_brands_to_their_own_collector(self):
        collected = []
        def collect(module, brand, *_):
            collected.append(brand)
            return {'status': 'failed', 'rows': [], 'observations': [], 'details': {}}
        args = SimpleNamespace(brands=None, run_id='run', dry_run=True, report=str(Path(tempfile.mkdtemp()) / 'r.json'), base_url='http://fixture', request_timeout=1, min_interval=1.3, max_requests=1, run_timeout=60, brand_timeout=1, api_timeout=1, workers=1)
        with patch('src.cafe_refresh.api_json', return_value=[]), patch('src.cafe_refresh.collect_brand', side_effect=collect):
            run(args)
        self.assertEqual(set(registry()) - set(collected), {'starbucks', 'dalkomm', 'yogerpresso', 'hollys'})

    def test_extra_intermediates_keep_verification_on(self):
        context = tls_context()
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(context.check_hostname)
        names = [dict(part[0] for part in ca['subject']).get('commonName') for ca in context.get_ca_certs()]
        self.assertIn('GlobalSign GCC R3 DV TLS CA 2020', names)

    def test_registry_all_distinct_brands(self):
        self.assertEqual(len(registry()), 23)
        self.assertTrue(all(config['seeds'] and config['hosts'] for _, config in registry().values()))
    def test_patch_envelope_preserves_explicit_fields_and_raw_subset(self):
        payload = normalize_result('run', 'a', {'status': 'ok', 'rows': [{'drinkKey': 'exact', 'fields': {'kcal': 12, 'sugarG': None, 'rawNutrition': {'kcal': '12 kcal'}}, 'sourceUrl': 'https://official.example/menu'}]})
        self.assertEqual(payload['rows'][0]['fields'], {'kcal': '12', 'sugarG': None})
        self.assertEqual(payload['rows'][0]['rawNutrition'], {'kcal': '12 kcal'})
        self.assertNotIn('drinks', payload)
    def test_scope_evidence_is_observation_and_nested_optional_nulls_are_removed(self):
        payload = normalize_result('run', 'a', {'status': 'partial', 'milk': [{'scope': 'store', 'status': 'verified', 'options': ['oat'], 'sourcePublishedAt': None}, {'scope': 'recipe', 'drinkKey': 'exact', 'volumeMl': None}], 'observations': [{'nested': {'unknown': None, 'known': 0}, 'list': [None, {'missing': None}]}], 'details': {'optional': None}})
        self.assertEqual(len(payload['milk']), 1); self.assertIsNone(payload['milk'][0]['volumeMl'])
        self.assertEqual(payload['observations'][0]['scope'], 'store')
        self.assertNotIn('sourcePublishedAt', payload['observations'][0])
        self.assertEqual(payload['observations'][1]['nested'], {'known': 0})
        self.assertNotIn('optional', payload['details'])
    def test_get_and_post_rotation_cursors(self):
        self.assertEqual(rotate(['a', 'b', 'c'], 'b', str), ['c', 'a', 'b'])
        requests = [('https://official.example/post', b'id=1'), ('https://official.example/post', b'id=2')]
        self.assertNotEqual(request_key(*requests[0]), request_key(*requests[1]))
        self.assertEqual(rotate(requests, request_key(*requests[0]), lambda pair: request_key(*pair)), [requests[1], requests[0]])
    def test_store_cursor_rotates_independently_from_menu_cursor(self):
        from src.cafe_refresh import _collect_worker
        class Connection:
            events = []
            def send(self, event): self.events.append(event)
            def close(self): pass
        def collect(brand, fetch, previous):
            return {'menu': fetch.order_urls(['menu1', 'menu2']), 'stores': fetch.order_store_urls(['store1', 'store2'])}
        conn = Connection()
        with patch('src.cafe_refresh.importlib.import_module', return_value=SimpleNamespace(collect=collect)):
            _collect_worker('fixture', 'coffeebean', [], json.dumps({'menu':'menu1','store':'store1'}), conn)
        self.assertEqual(conn.events, [('result', {'menu':['menu2','menu1'], 'stores':['store2','store1']})])
    def test_native_checkpoint_precedes_normal_collector_failure(self):
        from src.cafe_refresh import _collect_worker
        class Connection:
            def __init__(self): self.events = []
            def send(self, event): self.events.append(event)
            def close(self): pass
        conn = Connection()
        native = {'rows': [], 'milk': [{'drinkKey': 'exact-native'}], 'observations': []}
        def fail(*args): raise RuntimeError('ordinary collector failed')
        with patch('src.cafe_native.collect', return_value=native), patch('src.cafe_refresh.importlib.import_module', return_value=SimpleNamespace(collect=fail)):
            _collect_worker('src.cafe_brands_b', 'coffeebanhada', [], None, conn)
        self.assertEqual(conn.events, [('native', native), ('error', 'RuntimeError')])

    def test_endorsed_reference_path_restriction_including_redirects(self):
        allowed = {'www.news1.kr':['/articles/4980677','/redirect/articles/4980677','/industry/distribution/4980677']}
        fetcher = Fetcher(interval=0, opener_factory=lambda hosts: Opener((b'body', {}), []))
        for url in ('https://www.news1.kr/articles/999', 'https://www.news1.kr/articles/4980677?override=1'):
            with self.assertRaises(BudgetError):
                fetcher.fetch(url, None, {}, {'www.news1.kr'}, {'requests':0,'bytes':0}, time.monotonic()+5, restricted_paths=allowed)
        data = fetcher.fetch('https://www.news1.kr/articles/4980677', None, {}, {'www.news1.kr'}, {'requests':0,'bytes':0}, time.monotonic()+5, restricted_paths=allowed)
        self.assertEqual(data, b'body')
        class RedirectOpener:
            def open(self, request, timeout):
                raise HTTPError(request.full_url, 308, '', {'Location':'/industry/distribution/999'}, None)
        redirected = Fetcher(interval=0, opener_factory=lambda hosts: RedirectOpener())
        with self.assertRaises(BudgetError):
            redirected.fetch('https://www.news1.kr/articles/4980677', None, {}, {'www.news1.kr'}, {'requests':0,'bytes':0}, time.monotonic()+5, restricted_paths=allowed)
    def test_host_redirect_count_and_decompression_bounds(self):
        calls = []; fetcher = Fetcher(interval=0, max_requests=1, opener_factory=lambda hosts: Opener((b'official', {}), calls))
        budget = {'requests': 0, 'bytes': 0, 'cursor': None}
        self.assertEqual(fetcher.fetch('https://official.example/one', None, {}, {'official.example'}, budget, time.monotonic()+5), b'official')
        with self.assertRaises(BudgetError): fetcher.fetch('https://official.example/two', None, {}, {'official.example'}, budget, time.monotonic()+5)
        self.assertEqual(len(calls), 1)
        self.assertIsNone(SafeRedirect().redirect_request(None, None, 302, '', {}, 'https://outside.example'))
        for bad in ['https://outside.example/a', 'https://official.example:8443/a']:
            with self.assertRaises(BudgetError): fetcher.fetch(bad, None, {}, {'official.example'}, {'requests': 0, 'bytes': 0}, time.monotonic()+5)
        fetcher = Fetcher(interval=0, max_response=50, opener_factory=lambda hosts: Opener((gzip.compress(b'x'*1000), {'Content-Encoding': 'gzip'}), []))
        with self.assertRaises(BudgetError): fetcher.fetch('https://official.example/one', None, {}, {'official.example'}, {'requests': 0, 'bytes': 0}, time.monotonic()+5)
    def test_process_bridge_and_partial_observation_survive_hard_deadline(self):
        fetcher = Fetcher(interval=0, opener_factory=lambda hosts: Opener((b'<html>Official menu</html>', {}), []))
        config = {'seeds': ['https://official.example/one'], 'hosts': ['official.example']}
        result = collect_brand('tests.refresh_adapter_fixture', 'normal', config, [{'drinkKey': 'prior'}], fetcher, 3, 'https://official.example/one')
        self.assertEqual(result['details']['order'][0], 'https://official.example/two')
        self.assertEqual(result['details']['previousCount'], 1)
        self.assertTrue(any(item['kind'] == 'official_page' for item in result['observations']))
        result = collect_brand('tests.refresh_adapter_fixture', 'deadline', config, [], fetcher, .8)
        self.assertEqual(result['status'], 'partial'); self.assertTrue(result['observations'])
        class BlockedOpener:
            def open(self, request, timeout): raise HTTPError(request.full_url, 403, '', {}, None)
        blocked = Fetcher(interval=0, opener_factory=lambda hosts: BlockedOpener())
        result = collect_brand('tests.refresh_adapter_fixture', 'normal', config, [], blocked, 3)
        self.assertEqual(result['observations'][0]['httpStatus'], 403)

    def test_redirect_hops_are_validated_and_counted(self):
        calls = []
        class RedirectOpener:
            def open(self, request, timeout):
                calls.append(request.full_url)
                raise HTTPError(request.full_url, 302, '', {'Location': 'https://official.example:8443/detail'}, None)
        fetcher = Fetcher(interval=0, opener_factory=lambda hosts: RedirectOpener())
        budget = {'requests': 0, 'bytes': 0}
        with self.assertRaises(BudgetError): fetcher.fetch('https://official.example/start', None, {}, {'official.example'}, budget, time.monotonic()+3)
        self.assertEqual(budget['requests'], 1); self.assertEqual(len(calls), 1)
        class LoopOpener:
            def open(self, request, timeout):
                calls.append(request.full_url)
                raise HTTPError(request.full_url, 302, '', {'Location': '/again'}, None)
        fetcher = Fetcher(interval=0, max_requests=2, opener_factory=lambda hosts: LoopOpener())
        budget = {'requests': 0, 'bytes': 0}
        with self.assertRaises(BudgetError): fetcher.fetch('https://official.example/start', None, {}, {'official.example'}, budget, time.monotonic()+3)
        self.assertEqual(budget['requests'], 2)
    def test_absolute_deadline_covers_slow_headers(self):
        class SlowHandler(BaseHTTPRequestHandler):
            def do_GET(self): time.sleep(3)
            def log_message(self, *args): pass
        server = ThreadingHTTPServer(('127.0.0.1', 0), SlowHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        started = time.monotonic()
        try:
            with self.assertRaises(BudgetError): bounded_http(f'http://127.0.0.1:{server.server_port}/', None, {}, 10, 1000, started+.5)
            self.assertLess(time.monotonic()-started, 1.5)
        finally: server.shutdown(); server.server_close()
    def test_blocked_source_audit_is_committed_and_retry_body_is_stable(self):
        with tempfile.TemporaryDirectory() as directory:
            args = SimpleNamespace(brands=None, run_id='weekly', dry_run=False, report=str(Path(directory)/'r.json'), base_url='http://local', request_timeout=10, api_timeout=120, min_interval=1.3, max_requests=10, run_timeout=30, workers=1, brand_timeout=5)
            posts = []
            def api(base, path, payload=None, timeout=10):
                if payload is None: return []
                posts.append(json.dumps(payload, sort_keys=True))
                if len(posts) == 1: raise TimeoutError()
                return {'status': payload['status'], 'changedRows': 0}
            def collect(module, brand, *args):
                return {'status': 'failed' if brand == 'blocked' else 'ok', 'rows': [], 'details': {'reason': 'HTTP403'} if brand == 'blocked' else {}}
            with patch('src.cafe_refresh.registry', return_value={'blocked': ('fixture', {}), 'healthy': ('fixture', {})}), patch('src.cafe_refresh.api_json', side_effect=api), patch('src.cafe_refresh.previous_rows', return_value=[]), patch('src.cafe_refresh.collect_brand', side_effect=collect), patch('src.cafe_refresh.time.sleep'):
                report = run(args)
            self.assertEqual(posts[0], posts[1])
            self.assertEqual(report['brands']['blocked']['publication'], 'committed')
            self.assertFalse(unsuccessful(list(report['brands'].values())))
            self.assertTrue(unsuccessful([report['brands']['blocked']]))
            self.assertTrue(unsuccessful([{'publication': 'committed', 'collection': {'status': 'ok'}, 'published': {'status': 'failed', 'errors': ['transaction_rolled_back']}}]))
            self.assertTrue(unsuccessful([{'publication': 'failed', 'collection': {'status': 'ok'}}]))
    def test_report_is_atomic_valid_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'report.json'; write_report(path, {'brands': {'a': {'publication': 'dry_run'}}})
            self.assertEqual(json.loads(path.read_text())['brands']['a']['publication'], 'dry_run')
            self.assertFalse(path.with_suffix('.json.tmp').exists())

if __name__ == '__main__': unittest.main()
