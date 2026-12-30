"""Offline guard tests: no credentials, HTTP, OCI or GitHub writes."""
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

SPEC = importlib.util.spec_from_file_location('ocir_prune', Path(__file__).with_name('ocir-prune.py'))
p = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(p)


def digest(value):
    return 'sha256:' + hashlib.sha256(str(value).encode()).hexdigest()


def leaf(number, size=100, shared=None):
    return {'schemaVersion': 2, 'layers': [{'digest': shared or digest('blob-' + str(number)), 'size': size}],
            'config': {'digest': digest('config-' + str(number)), 'size': 10}}


def index(*children):
    return {'schemaVersion': 2, 'manifests': [{'digest': child, 'size': 42} for child in children]}


class FakeRegistry:
    def __init__(self, tags, documents):
        self.tagged = {'app': dict(tags)}
        self.documents = dict(documents)
        self.deleted, self.reads = [], []
        self.fail_delete, self.fail_read = set(), set()
        self.released, self.fail_head = set(), None
        self.write = False

    def repos(self):
        return sorted(self.tagged)

    def tags(self, repo):
        return sorted(self.tagged[repo])

    def manifest(self, repo, ref, missing_ok=False):
        self.reads.append((repo, ref))
        key = self.tagged.get(repo, {}).get(ref, ref)
        if ref in self.fail_read or key not in self.documents:
            if missing_ok and key not in self.documents:
                return None, None
            raise RuntimeError('manifest read failed')
        return key, self.documents[key]

    def blob_exists(self, repo, key):
        if self.fail_head:
            raise self.fail_head
        return key not in self.released

    def delete(self, repo, key):
        if key in self.fail_delete:
            raise RuntimeError('delete failed')
        self.deleted.append((repo, key))
        self.documents.pop(key)
        self.tagged[repo] = {tag: value for tag, value in self.tagged[repo].items() if value != key}


def fixture():
    tags = ['aaaaaaa', 'bbbbbbb', 'ccccccc', 'ddddddd', 'eeeeeee']
    roots = {tag: digest(tag) for tag in tags}
    reg = FakeRegistry(roots, {value: leaf(tag) for tag, value in roots.items()})
    return reg, {tag: number for number, tag in enumerate(tags)}


def plan(reg, order, **kwargs):
    options = dict(deployed=set(), previous=set(), pins=set(), keep=2)
    options.update(kwargs)
    return p.plan_retention(reg, 'app', reg.tags('app'), order, **options)


class GraphRetentionTests(unittest.TestCase):
    def test_two_builds_deployed_rollback_and_explicit_pin_survive(self):
        reg, order = fixture()
        result = plan(reg, order, deployed={'ccccccc'}, previous={'ddddddd'}, pins={'eeeeeee'})
        self.assertEqual(result.kept, set(reg.tags('app')))
        self.assertEqual(result.delete_digests, [])

    def test_non_build_and_unknown_commit_tags_remain(self):
        reg, order = fixture()
        reg.tagged['app'].update({'latest': digest('latest'), 'release-1': digest('release'), 'fffffff': digest('unknown')})
        for value in reg.tagged['app'].values():
            reg.documents.setdefault(value, leaf(value))
        result = plan(reg, order)
        self.assertTrue({'latest', 'release-1', 'fffffff'} <= result.kept)
        self.assertEqual(result.doomed, {'ccccccc', 'ddddddd', 'eeeeeee'})

    def test_full_commit_order_recognizes_short_build_tag(self):
        reg, order = fixture()
        full = {tag + '0' * 33: number for tag, number in order.items()}
        self.assertEqual(plan(reg, full).kept, {'aaaaaaa', 'bbbbbbb'})

    def test_ambiguous_commit_prefix_is_retained(self):
        reg, order = fixture()
        order = {'ccccccc' + '1' * 33: 0, 'ccccccc' + '2' * 33: 1}
        self.assertIn('ccccccc', plan(reg, order).kept)

    def test_digest_alias_of_non_build_tag_cannot_be_deleted(self):
        reg, order = fixture()
        reg.tagged['app']['stable'] = reg.tagged['app']['eeeeeee']
        result = plan(reg, order)
        self.assertIn('eeeeeee', result.kept)
        self.assertNotIn(reg.tagged['app']['eeeeeee'], result.delete_digests)

    def test_nested_retained_index_protects_shared_children_and_child_alias(self):
        reg, order = fixture()
        shared, nested, unique = digest('shared'), digest('nested'), digest('unique')
        reg.documents[shared], reg.documents[unique] = leaf('shared'), leaf('unique')
        reg.documents[nested] = index(shared)
        reg.documents[reg.tagged['app']['aaaaaaa']] = index(nested)
        reg.documents[reg.tagged['app']['ccccccc']] = index(shared, unique)
        reg.tagged['app']['ddddddd'] = shared
        result = plan(reg, order)
        self.assertIn('ddddddd', result.kept)
        self.assertNotIn(shared, result.delete_digests)
        self.assertNotIn(nested, result.delete_digests)
        self.assertIn(unique, result.delete_digests)
        self.assertLess(result.delete_digests.index(reg.tagged['app']['ccccccc']), result.delete_digests.index(unique))

    def test_digest_pin_retains_all_aliases(self):
        reg, order = fixture()
        value = reg.tagged['app']['eeeeeee']
        self.assertIn('eeeeeee', plan(reg, order, pins={value}).kept)

    def test_missing_explicit_pin_fails(self):
        reg, order = fixture()
        with self.assertRaisesRegex(RuntimeError, 'Pinned tag missing'):
            plan(reg, order, pins={'missing'})
        self.assertEqual(reg.deleted, [])

    def test_absent_historical_rollback_warns_but_does_not_block_recovery(self):
        reg, order = fixture()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            result = plan(reg, order, previous={'6738dee'})
        self.assertIn('Historical rollback tag already absent', out.getvalue())
        self.assertEqual(result.kept, {'aaaaaaa', 'bbbbbbb'})

    def test_missing_child_read_is_fatal_and_no_delete_occurs(self):
        reg, order = fixture()
        reg.documents[reg.tagged['app']['aaaaaaa']] = index(digest('absent'))
        with self.assertRaisesRegex(RuntimeError, 'manifest read failed'):
            plan(reg, order)
        self.assertEqual(reg.deleted, [])

    def test_missing_blob_size_is_fatal(self):
        reg, order = fixture()
        del reg.documents[reg.tagged['app']['aaaaaaa']]['layers'][0]['size']
        with self.assertRaisesRegex(RuntimeError, 'size'):
            plan(reg, order)

    def test_missing_manifest_digest_and_unsupported_shape_fail(self):
        reg, _ = fixture()
        with mock.patch.object(reg, 'manifest', return_value=(None, None)):
            with self.assertRaises(RuntimeError):
                p.Graph(reg, 'app', ['aaaaaaa'])
        reg.documents[reg.tagged['app']['aaaaaaa']] = {'unexpected': 'format'}
        with self.assertRaisesRegex(RuntimeError, 'Unsupported'):
            p.Graph(reg, 'app', ['aaaaaaa'])

    def test_cycle_is_fatal(self):
        root = digest('cycle')
        reg = FakeRegistry({'tag': root}, {root: index(root)})
        with self.assertRaisesRegex(RuntimeError, 'Cycle'):
            p.Graph(reg, 'app', ['tag'])

    def test_layer_dedup_includes_manifest_config_and_artifact_blobs(self):
        shared = digest('blob')
        reg = FakeRegistry({'a': digest('a'), 'b': digest('b')},
                           {digest('a'): leaf('a', shared=shared), digest('b'): leaf('b', shared=shared)})
        graph = p.Graph(reg, 'app', ['a', 'b'])
        self.assertEqual(graph.bytes(['a', 'b']), 120 + sum(len(json.dumps(reg.documents[value]).encode()) for value in graph.documents))
        reg.documents[digest('b')]['layers'][0]['size'] = 101
        with self.assertRaisesRegex(RuntimeError, 'Conflicting size'):
            p.repo_bytes(reg, 'app', ['a', 'b'])
        reg.documents[digest('b')] = {'blobs': [{'digest': digest('artifact'), 'size': 123}]}
        self.assertGreater(p.repo_bytes(reg, 'app', ['b']), 123)

    def test_apply_deduplicates_and_freshly_verifies_kept_tags(self):
        reg, order = fixture()
        result = plan(reg, order)
        p.apply_plan(reg, result)
        self.assertEqual(reg.tags('app'), ['aaaaaaa', 'bbbbbbb'])
        self.assertEqual(len(reg.deleted), 3)

    def test_noop_apply_plan_does_not_repeat_repository_graph_reads(self):
        reg, order = fixture()
        result = plan(reg, order, pins=set(reg.tags('app')))
        before = list(reg.reads)
        p.apply_plan(reg, result)
        self.assertEqual(reg.reads, before)
        self.assertEqual(reg.deleted, [])

    def test_missing_current_build_is_fatal_but_external_version_tag_is_not(self):
        reg, order = fixture()
        with self.assertRaisesRegex(RuntimeError, 'Current deployment tag missing'):
            plan(reg, order, deployed={'6738dee'})
        self.assertEqual(reg.deleted, [])
        self.assertTrue(plan(reg, order, deployed={'upstream-3.3.0'}).kept)

    def test_tag_race_aborts_before_deletion(self):
        reg, order = fixture()
        result = plan(reg, order)
        reg.tagged['app']['new-pin'] = reg.tagged['app']['eeeeeee']
        with self.assertRaisesRegex(RuntimeError, 'Tags changed'):
            p.apply_plan(reg, result)
        self.assertEqual(reg.deleted, [])

    def test_child_delete_failure_is_fatal(self):
        reg, order = fixture()
        child = digest('failing-child')
        root = reg.tagged['app']['eeeeeee']
        reg.documents[child] = leaf('child')
        reg.documents[root] = index(child)
        result = plan(reg, order)
        reg.fail_delete.add(child)
        with self.assertRaisesRegex(RuntimeError, 'delete failed'):
            p.apply_plan(reg, result)
        self.assertIn(('app', root), reg.deleted)

    def test_successful_delete_response_but_tag_still_present_fails(self):
        reg, order = fixture()
        result = plan(reg, order)
        with mock.patch.object(reg, 'delete'):
            with self.assertRaisesRegex(RuntimeError, 'still present'):
                p.apply_plan(reg, result)


class RegistryTests(unittest.TestCase):
    def test_tags_read_error_is_not_empty_inventory(self):
        reg = p.Registry('region', 'tenant', 'test', 'not-a-secret')
        reg._cache['app'] = 'fixture'
        with mock.patch.object(p, 'req', return_value=(403, {}, b'{}')):
            with self.assertRaisesRegex(RuntimeError, 'Cannot read tags'):
                reg.tags('app')

    def test_pagination_counts_all_tags_and_catalog_filters_namespace(self):
        reg = p.Registry('region', 'tenant', 'test', 'not-a-secret')
        responses = [(200, {'Link': '</v2/tenant/app/tags/list?n=1000&last=a>; rel="next"'}, b'{"tags":["a"]}'),
                     (200, {}, b'{"tags":["b"]}')]
        with mock.patch.object(p, 'req', side_effect=responses):
            self.assertEqual(reg._pages(reg.base + '/v2/tenant/app/tags/list?n=1000', 'fixture', 'tags'), ['a', 'b'])
        with mock.patch.object(reg, '_token', return_value='fixture'), mock.patch.object(reg, '_pages', return_value=['tenant/app', 'other/do-not-touch']):
            self.assertEqual(reg.repos(), ['app'])

    def test_foreign_repeated_and_unrecognized_pagination_links_fail(self):
        reg = p.Registry('region', 'tenant', 'test', 'not-a-secret')
        for link in ['<https://other.invalid/v2/tenant/app/tags/list>; rel="next"', 'invalid',
                     '</v2/tenant/app/tags/list>; rel="next"']:
            with self.subTest(link=link), mock.patch.object(p, 'req', return_value=(200, {'Link': link}, b'{"tags":[]}')):
                with self.assertRaises(RuntimeError):
                    reg._pages(reg.base + '/v2/tenant/app/tags/list', 'fixture', 'tags')

    def test_audit_auth_requests_only_pull_and_delete_is_disabled(self):
        reg = p.Registry('region', 'tenant', 'test', 'not-a-secret')
        with mock.patch.object(reg, '_token', return_value='fixture') as token:
            reg.token('app')
            token.assert_called_once_with('repository:tenant/app:pull')
        with self.assertRaisesRegex(RuntimeError, 'Read-only'):
            reg.delete('app', digest('a'))

    def test_manifest_missing_is_optional_only_for_cache_lookup_and_digest_is_verified(self):
        reg = p.Registry('region', 'tenant', 'test', 'not-a-secret')
        reg._cache['app'] = 'fixture'
        with mock.patch.object(p, 'req', return_value=(404, {}, b'{}')):
            self.assertEqual(reg.manifest('app', 'buildcache', missing_ok=True), (None, None))
            with self.assertRaises(RuntimeError):
                reg.manifest('app', 'missing')
        with mock.patch.object(p, 'req', return_value=(200, {'Docker-Content-Digest': digest('wrong')}, b'{"layers":[]}')):
            with self.assertRaisesRegex(RuntimeError, 'digest mismatch'):
                reg.manifest('app', 'a')

    def test_delete_404_and_500_fail_instead_of_succeeding(self):
        reg = p.Registry('region', 'tenant', 'test', 'not-a-secret', write=True)
        reg._cache['app'] = 'fixture'
        for status in [404, 500]:
            with mock.patch.object(p, 'req', return_value=(status, {}, b'')):
                with self.assertRaisesRegex(RuntimeError, 'Delete failed'):
                    reg.delete('app', digest('old'))


    def test_blob_existence_accepts_only_200_and_404(self):
        reg = p.Registry('region', 'ns', 'user', 'password')
        with mock.patch.object(reg, 'token', return_value='token'):
            for status, expected in [(200, True), (404, False)]:
                with mock.patch.object(p, 'req', return_value=(status, {}, b'')) as request:
                    self.assertIs(reg.blob_exists('app', digest('blob')), expected)
                self.assertEqual(request.call_args.kwargs['method'], 'HEAD')
            for status in (401, 429, 500):
                with mock.patch.object(p, 'req', return_value=(status, {}, b'')), self.assertRaises(RuntimeError):
                    reg.blob_exists('app', digest('blob'))


class CommandTests(unittest.TestCase):
    def run_command(self, reg, args):
        env = {'OCIR_REGION': 'fixture', 'OCIR_NAMESPACE': 'fixture', 'OCIR_USERNAME': 'fixture', 'OCIR_TOKEN': 'fixture'}
        with mock.patch.dict(p.os.environ, env, clear=True), mock.patch.object(p, 'Registry', return_value=reg), \
                mock.patch.object(p, 'git_order', return_value={tag: i for i, tag in enumerate(['aaaaaaa', 'bbbbbbb', 'ccccccc', 'ddddddd', 'eeeeeee'])}), \
                mock.patch.object(p, 'deployed_tags', return_value={'app': {'aaaaaaa'}}), \
                mock.patch.object(p, 'previous_deployed_tags', return_value={'app': {'bbbbbbb'}}), contextlib.redirect_stdout(io.StringIO()):
            return p.main(args)

    def test_default_and_preflight_never_delete(self):
        for args in [[], ['--dry-run'], ['--preflight']]:
            reg, _ = fixture()
            self.assertEqual(self.run_command(reg, args), 0)
            self.assertEqual(reg.deleted, [])

    def test_recovery_above_cap_is_allowed_only_if_retained_projection_fits(self):
        reg, _ = fixture()
        for document in reg.documents.values():
            document['layers'][0]['size'] = 1.5 * p.GIB
            document['layers'][0]['size'] = int(document['layers'][0]['size'])
        self.assertEqual(self.run_command(reg, ['--preflight']), 0)
        self.assertEqual(reg.deleted, [])
        self.assertEqual(self.run_command(reg, ['--apply']), 0)
        self.assertEqual(len(reg.deleted), 3)

    def test_projected_over_cap_fails_before_any_delete(self):
        reg, _ = fixture()
        reg.documents[reg.tagged['app']['aaaaaaa']]['layers'][0]['size'] = 8 * p.GIB
        with self.assertRaisesRegex(RuntimeError, 'exceeds'):
            self.run_command(reg, ['--apply'])
        self.assertEqual(reg.deleted, [])

    def test_daily_audit_checks_current_not_projection_and_never_deletes(self):
        reg, _ = fixture()
        reg.documents[reg.tagged['app']['eeeeeee']]['layers'][0]['size'] = 8 * p.GIB
        with self.assertRaisesRegex(RuntimeError, 'current storage'):
            self.run_command(reg, ['--audit'])
        self.assertEqual(reg.deleted, [])

    def test_empty_catalogue_fails_for_audit_and_preflight(self):
        reg, _ = fixture()
        reg.tagged.clear()
        for args in [['--audit'], ['--preflight'], ['--apply']]:
            with self.assertRaisesRegex(RuntimeError, 'Empty namespace catalogue'):
                self.run_command(reg, args)
        self.assertEqual(reg.deleted, [])

    def test_current_deployment_repository_missing_fails_before_apply(self):
        reg, _ = fixture()
        reg.tagged = {'different-repo': {}}
        with self.assertRaisesRegex(RuntimeError, 'Current deployment repository missing'):
            self.run_command(reg, ['--apply'])
        self.assertEqual(reg.deleted, [])

    def test_repo_filter_does_not_bypass_global_current_deployment_check(self):
        reg, _ = fixture()
        reg.tagged['app'].pop('aaaaaaa')
        reg.tagged['other'] = {'latest': digest('other')}
        reg.documents[digest('other')] = leaf('other')
        with self.assertRaisesRegex(RuntimeError, 'Current deployment tag missing'):
            self.run_command(reg, ['--apply', '--repo', 'other'])
        self.assertEqual(reg.deleted, [])

    def test_noop_apply_still_rechecks_final_inventory_and_retained_tags(self):
        reg, _ = fixture()
        calls = 0
        original = reg.repos
        def changing_inventory():
            nonlocal calls
            calls += 1
            if calls == 2:
                reg.tagged['app'].pop('aaaaaaa')
            return original()
        reg.repos = changing_inventory
        pins = [item for tag in reg.tags('app') for item in ['--pin', 'app:' + tag]]
        with self.assertRaisesRegex(RuntimeError, 'Retained tag changed/missing in final inventory'):
            self.run_command(reg, ['--apply', *pins])
        self.assertEqual(reg.deleted, [])
        self.assertEqual(calls, 2)

    def test_post_cleanup_budget_is_fresh_not_cached(self):
        reg, _ = fixture()
        delete = reg.delete
        def growing_delete(repo, value):
            delete(repo, value)
            reg.documents[reg.tagged['app']['aaaaaaa']]['layers'][0]['size'] = 8 * p.GIB
        reg.delete = growing_delete
        with self.assertRaisesRegex(RuntimeError, 'verified after cleanup'):
            self.run_command(reg, ['--apply'])

    def test_cache_drop_shared_retained_child_is_never_deleted(self):
        reg, _ = fixture()
        child = digest('retained-child')
        reg.documents[child] = leaf('child')
        reg.documents[reg.tagged['app']['aaaaaaa']] = index(child)
        self.assertEqual(self.run_command(reg, ['--apply', '--drop', 'app', child]), 0)
        self.assertEqual(reg.deleted, [])

    def test_cache_drop_default_is_dry_run_and_child_failures_propagate(self):
        reg, _ = fixture()
        orphan, child = digest('orphan'), digest('orphan-child')
        reg.documents[orphan], reg.documents[child] = index(child), leaf('child')
        self.run_command(reg, ['--drop', 'app', orphan])
        self.assertEqual(reg.deleted, [])
        reg.fail_delete.add(child)
        with self.assertRaisesRegex(RuntimeError, 'delete failed'):
            self.run_command(reg, ['--apply', '--drop', 'app', orphan])

    def test_warning_and_hard_limit_boundaries(self):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            p.check_budget({'app': int(6.5 * p.GIB)})
        self.assertIn('::warning::', output.getvalue())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(p.check_budget({'app': 7 * p.GIB}), 7)
            with self.assertRaises(RuntimeError):
                p.check_budget({'app': 7 * p.GIB + 1})

    def test_deployment_parser_and_missing_overlay_fail_closed(self):
        text = 'newName: example.ocir.io/tenant/search-embed\n  newTag: "6738dee"\n'
        self.assertEqual(p.parse_deployments(text), {'search-embed': {'6738dee'}})
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(RuntimeError, 'No deployment'):
                p.deployed_tags(directory)

    def test_current_and_nearest_distinct_rollback_from_fresh_git_ref(self):
        with tempfile.TemporaryDirectory() as directory:
            run = subprocess.run
            def git(*args):
                return run(['git', '-C', directory, *args], check=True, capture_output=True, text=True)
            git('init', '-q')
            git('config', 'user.name', 'Offline fixture')
            git('config', 'user.email', 'fixture@example.invalid')
            root = Path(directory) / 'k8s/overlays/oci-arm'
            root.mkdir(parents=True)
            path = root / 'kustomization.yaml'
            for tag in ['aaaaaaa', 'bbbbbbb', 'bbbbbbb', 'ccccccc']:
                path.write_text(f'images:\n- newName: region.ocir.io/tenant/app\n  newTag: {tag}\n')
                git('add', '.')
                git('commit', '-q', '--allow-empty', '-m', 'fixture')
            git('update-ref', 'refs/remotes/origin/main', 'HEAD')
            path.write_text('images:\n- newName: region.ocir.io/tenant/app\n  newTag: aaaaaaa\n')
            def in_fixture(args, **kwargs):
                return run(['git', '-C', directory, *args[1:]], **kwargs)
            with mock.patch.object(p.subprocess, 'run', side_effect=in_fixture):
                current = p.deployed_tags(ref='origin/main')
                self.assertEqual(current, {'app': {'ccccccc'}})
                self.assertEqual(p.previous_deployed_tags(current, ref='origin/main'), {'app': {'bbbbbbb'}})

    def stored(self, reg, args, ledger):
        """Run with a ledger and return (output, pending GiB per repository left in the ledger)."""
        with contextlib.redirect_stdout(io.StringIO()) as output:
            with mock.patch.object(contextlib, 'redirect_stdout', return_value=contextlib.nullcontext()):
                self.assertEqual(self.run_command(reg, [*args, '--pending-ledger', str(ledger)]), 0)
        blobs = json.loads(ledger.read_text())['blobs']
        return output.getvalue(), {repo: sum(sizes.values()) / p.GIB for repo, sizes in blobs.items()}

    def test_deleted_layers_count_as_stored_until_the_registry_releases_them(self):
        reg, _ = fixture()
        shared = digest('shared-layer')
        for tag, value in reg.tagged['app'].items():
            reg.documents[value]['layers'] = [{'digest': shared, 'size': p.GIB}, {'digest': digest('layer-' + tag), 'size': p.GIB}]
            reg.documents[value]['config']['size'] = 0
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / 'ledger.json'
            output, pending = self.stored(reg, ['--apply'], ledger)
            self.assertIn('storage held by earlier deletions is not included', output)
            self.assertIn('Stored including unreleased deletions: 6.000 GiB', output)
            self.assertAlmostEqual(pending['app'], 3)
            reg.released = {digest('layer-ccccccc'), digest('layer-ddddddd')}
            with mock.patch.object(p.time, 'time', return_value=p.time.time() + p.RELEASE_SECONDS):
                output, pending = self.stored(reg, ['--apply'], ledger)
            self.assertNotIn('not included', output)
            self.assertIn('Stored including unreleased deletions: 4.000 GiB', output)
            self.assertAlmostEqual(pending['app'], 1)
            reg.documents[reg.tagged['app']['aaaaaaa']]['layers'].append({'digest': digest('layer-eeeeeee'), 'size': p.GIB})
            self.assertEqual(self.stored(reg, ['--apply'], ledger)[1], {'app': 0})

    def test_stored_excess_warns_on_publication_and_fails_the_audit(self):
        reg, _ = fixture()
        for tag in ('ccccccc', 'ddddddd', 'eeeeeee'):
            reg.documents[reg.tagged['app'][tag]]['layers'][0]['size'] = 3 * p.GIB
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / 'ledger.json'
            output, _ = self.stored(reg, ['--apply'], ledger)
            self.assertIn('::warning::OCIR stored 9.000 GiB', output)
            with self.assertRaisesRegex(RuntimeError, 'including unreleased deletions exceeds 8.8 GiB'):
                self.run_command(reg, ['--audit', '--pending-ledger', str(ledger)])

    def test_measurement_failure_keeps_the_ledger_and_never_blocks_publication(self):
        for error in (RuntimeError('head failed'), TimeoutError('read timed out'), json.JSONDecodeError('bad token response', '', 0)):
            reg, _ = fixture()
            reg.fail_head = error
            with tempfile.TemporaryDirectory() as directory:
                ledger = Path(directory) / 'ledger.json'
                output, pending = self.stored(reg, ['--apply'], ledger)
                self.assertIn('::warning::Cannot measure unreleased deletions', output)
                self.assertGreater(pending['app'], 0)
                self.assertEqual(len(reg.deleted), 3)
                with self.assertRaisesRegex(RuntimeError, 'Cannot measure'):
                    self.run_command(reg, ['--audit', '--pending-ledger', str(ledger)])

    def test_slow_measurement_keeps_unchecked_layers_and_finishes_in_later_runs(self):
        reg, _ = fixture()
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / 'ledger.json'
            left = lambda: len(json.loads(ledger.read_text())['blobs'].get('app', {}))
            clock = iter(range(1000))
            with mock.patch.object(p, 'MEASURE_SECONDS', 2), mock.patch.object(p.time, 'monotonic', side_effect=lambda: next(clock)):
                self.assertIn('4 deleted layers not checked', self.stored(reg, ['--apply'], ledger)[0])
                self.assertEqual(left(), 6)
                reg.blob_exists = lambda repo, key: False
                self.assertIn('4 deleted layers not checked', self.stored(reg, ['--apply'], ledger)[0])
                self.assertEqual(left(), 4)
                self.assertIn('2 deleted layers not checked', self.stored(reg, ['--apply'], ledger)[0])
                self.assertIn('Stored including', self.stored(reg, ['--apply'], ledger)[0])
            self.assertEqual(left(), 0)

    def test_failed_save_is_not_followed_by_trusting_the_older_ledger(self):
        reg, _ = fixture()
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / 'ledger.json'
            ledger.write_text('{"since": 1, "blobs": {}}')
            with mock.patch.object(Path, 'replace', side_effect=OSError('disk full')):
                self.run_command(reg, ['--apply', '--drop', 'app', self.orphan(reg), '--pending-ledger', str(ledger)])
            self.assertIn('not included', self.stored(reg, ['--apply'], ledger)[0])

    def test_unusable_ledger_never_stops_cleanup_but_fails_the_audit(self):
        for content in (None, '', '{"since": ', '[]', 'null', '{"since": 1, "blobs": {"app": []}}', '{"since": 1, "blobs": {"app": {"x": 1}}}',
                        '{"since": 1, "blobs": {"app": {"%s": 1e309}}}' % digest('blob')):
            reg, _ = fixture()
            with self.subTest(content), tempfile.TemporaryDirectory() as directory:
                ledger = Path(directory) / 'ledger.json'
                if content is not None:
                    ledger.write_text(content)
                with self.assertRaisesRegex(RuntimeError, 'no usable pending-deletion ledger'):
                    self.run_command(reg, ['--audit', '--pending-ledger', str(ledger)])
                self.run_command(reg, ['--apply', '--drop', 'app', self.orphan(reg), '--pending-ledger', str(ledger)])
                # The loss stays visible in later runs, not only in the first one.
                self.assertIn('not included', self.stored(reg, ['--apply'], ledger)[0])
                self.assertIn('not included', self.stored(reg, ['--audit'], ledger)[0])
        reg, _ = fixture()
        self.assertEqual(self.run_command(reg, ['--apply', '--pending-ledger', '/nonexistent/ledger.json']), 0)
        self.assertEqual(len(reg.deleted), 3)

    def orphan(self, reg):
        reg.documents[digest('orphan')] = leaf('orphan', size=p.GIB)
        return digest('orphan')

    def test_interrupted_cleanup_and_cache_drop_leave_their_blobs_listed(self):
        reg, _ = fixture()
        orphan = self.orphan(reg)
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / 'ledger.json'
            self.run_command(reg, ['--drop', 'app', orphan, '--pending-ledger', str(ledger)])
            self.assertFalse(ledger.exists())
            self.run_command(reg, ['--apply', '--drop', 'app', orphan, '--pending-ledger', str(ledger)])
            self.assertIn(digest('blob-orphan'), json.loads(ledger.read_text())['blobs']['app'])
            reg.fail_delete.add(reg.tagged['app']['ccccccc'])
            with self.assertRaisesRegex(RuntimeError, 'delete failed'):
                self.run_command(reg, ['--apply', '--pending-ledger', str(ledger)])
            self.assertLessEqual({digest('blob-orphan'), digest('blob-ccccccc')}, json.loads(ledger.read_text())['blobs']['app'].keys())

    def test_workflows_carry_the_ledger_between_releases_and_into_the_audit(self):
        root = Path(__file__).parents[1]
        images = (root / '.github/workflows/images.yml').read_text()
        audit = (root / '.github/workflows/ocir-audit.yml').read_text()
        path = 'path: ${{ runner.temp }}/ocir-pending.json'
        restore, save = images.index('actions/cache/restore@'), images.index('actions/cache/save@')
        self.assertLess(restore, images.index('--drop "$svc" "$OLD_CACHE"'))
        self.assertLess(images.index('--apply "${ARGS[@]}"'), save)
        self.assertIn('always()', images[images.rindex('- name:', 0, save):save])
        self.assertEqual(images.count(path), 2)
        self.assertEqual(images.count('--pending-ledger "$RUNNER_TEMP/ocir-pending.json"'), 2)
        self.assertIn('actions/cache/restore@', audit)
        self.assertNotIn('actions/cache/save@', audit)
        self.assertIn(path, audit)
        self.assertIn('--pending-ledger "$RUNNER_TEMP/ocir-pending.json"', audit)

    def test_workflow_order_is_preflight_cleanup_then_publication(self):
        root = Path(__file__).parents[1]
        workflow = (root / '.github/workflows/images.yml').read_text()
        self.assertLess(workflow.index('--preflight'), workflow.index('Update oci-arm manifest'))
        self.assertLess(workflow.index('--apply "${ARGS[@]}"'), workflow.index('Update oci-arm manifest'))
        self.assertNotIn('--budget-gib 8', workflow)
        self.assertNotIn('--drop "$svc" "$OLD_CACHE" || true', workflow)
        self.assertIn('git fetch --quiet origin main\n          ARGS=(--deployment-ref origin/main --keep 2 --warn-gib 6.5 --budget-gib 7)', workflow)
        audit = (root / '.github/workflows/ocir-audit.yml').read_text()
        self.assertIn('--audit --warn-gib 6.5 --budget-gib 7', audit)
        self.assertNotIn('--apply', audit)
        self.assertIn('fetch-depth: 0', audit)
        self.assertIn("run.status !== 'completed'", audit)
        self.assertNotIn('group: images-ocir-', audit)


if __name__ == '__main__':
    unittest.main()
