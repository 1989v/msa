#!/usr/bin/env python3
"""Fail-closed OCIR retention and tagged-reachability budget guard.

Default is read-only. Deletion requires --apply. Registry v2 cannot enumerate
untagged orphan manifests or report billing/garbage-collection completion; this
measures all tagged manifest graphs, conservatively deduplicated per repository.

Deleted layers stay stored until OCIR releases them. A blob HEAD still answers 200
until then, so --pending-ledger remembers what this script deleted and measures it.
"""
import argparse
import base64
import contextlib
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ACCEPT = ','.join([
    'application/vnd.oci.image.index.v1+json',
    'application/vnd.docker.distribution.manifest.list.v2+json',
    'application/vnd.oci.image.manifest.v1+json',
    'application/vnd.docker.distribution.manifest.v2+json',
    'application/vnd.oci.artifact.manifest.v1+json',
])
SHA_TAG = re.compile(r'^[0-9a-f]{7,40}$')
DIGEST = re.compile(r'^sha256:[0-9a-f]{64}$')
GIB = 2 ** 30
RELEASE_SECONDS = 48 * 3600  # OCIR releases deleted layers within 48 hours.
MEASURE_SECONDS = 300


def req(url, method='GET', token=None, user=None, pw=None, accept=None):
    request = urllib.request.Request(url, method=method)
    if token:
        request.add_header('Authorization', f'Bearer {token}')
    elif user is not None:
        basic = base64.b64encode(f'{user}:{pw}'.encode()).decode()
        request.add_header('Authorization', f'Basic {basic}')
    if accept:
        request.add_header('Accept', accept)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, response.headers, response.read()
    except urllib.error.HTTPError as error:
        return error.code, error.headers, error.read()


def checked_digest(value):
    if not isinstance(value, str) or not DIGEST.fullmatch(value):
        raise RuntimeError(f'Invalid or missing sha256 digest: {value!r}')
    return value


class Registry:
    def __init__(self, region, ns, user, token, write=False):
        self.base = f'https://{region}.ocir.io'
        self.realm = f'{self.base}/20180419/docker/token'
        self.service = f'{region}.ocir.io'
        self.ns, self.user, self.pw, self.write = ns, user, token, write
        self._cache = {}
        self.manifest_sizes = {}

    def _token(self, scope=None):
        query = {'service': self.service}
        if scope:
            query['scope'] = scope
        status, _, body = req(self.realm + '?' + urllib.parse.urlencode(query),
                              user=self.user, pw=self.pw)
        if status != 200:
            raise RuntimeError(f'Registry authentication failed (HTTP {status})')
        data = json.loads(body)
        token = data.get('token') or data.get('access_token')
        if not token:
            raise RuntimeError('Registry authentication returned no token')
        return token

    def token(self, repo):
        if repo not in self._cache:
            actions = 'pull,push' if self.write else 'pull'
            self._cache[repo] = self._token(f'repository:{self.ns}/{repo}:{actions}')
        return self._cache[repo]

    def _pages(self, url, token, field):
        result, visited = [], set()
        original = urllib.parse.urlparse(url)
        while url:
            if url in visited:
                raise RuntimeError(f'Repeated pagination URL for {field}')
            visited.add(url)
            status, headers, body = req(url, token=token)
            if status != 200:
                raise RuntimeError(f'Cannot read {field} (HTTP {status})')
            data = json.loads(body)
            if field not in data or data[field] is not None and not isinstance(data[field], list):
                raise RuntimeError(f'Invalid {field} response')
            result.extend(data[field] or [])
            link = headers.get('Link', '')
            following = re.findall(r'<([^>]+)>\s*;\s*rel=["\']?next["\']?', link)
            if link and not following:
                raise RuntimeError(f'Unrecognized pagination Link for {field}')
            if len(following) > 1:
                raise RuntimeError(f'Ambiguous pagination Link for {field}')
            url = urllib.parse.urljoin(url, following[0]) if following else None
            if url:
                next_url = urllib.parse.urlparse(url)
                if (next_url.scheme, next_url.netloc, next_url.path) != (original.scheme, original.netloc, original.path):
                    raise RuntimeError('Registry pagination left the requested resource')
        if any(not isinstance(value, str) or not value for value in result):
            raise RuntimeError(f'Invalid entry in {field}')
        return sorted(set(result))

    def repos(self):
        full = self._pages(f'{self.base}/v2/_catalog?n=1000', self._token(), 'repositories')
        repos = sorted(name[len(self.ns) + 1:] for name in full if name.startswith(self.ns + '/'))
        if not repos:
            raise RuntimeError('Empty namespace catalogue; refusing an unmeasured budget')
        return repos

    def tags(self, repo):
        path = urllib.parse.quote(f'{self.ns}/{repo}', safe='/')
        return self._pages(f'{self.base}/v2/{path}/tags/list?n=1000', self.token(repo), 'tags')

    def manifest(self, repo, ref, missing_ok=False):
        path = urllib.parse.quote(f'{self.ns}/{repo}', safe='/')
        reference = urllib.parse.quote(ref, safe=':')
        status, headers, body = req(f'{self.base}/v2/{path}/manifests/{reference}',
                                    token=self.token(repo), accept=ACCEPT)
        if status == 404 and missing_ok:
            return None, None
        if status != 200:
            raise RuntimeError(f'Cannot read {repo}:{ref} (HTTP {status})')
        digest = checked_digest(headers.get('Docker-Content-Digest'))
        if digest != 'sha256:' + hashlib.sha256(body).hexdigest():
            raise RuntimeError(f'Manifest digest mismatch: {repo}:{ref}')
        self.manifest_sizes[repo, digest] = len(body)
        return digest, json.loads(body)

    def blob_exists(self, repo, digest):
        checked_digest(digest)
        path = urllib.parse.quote(f'{self.ns}/{repo}', safe='/')
        status, _, _ = req(f'{self.base}/v2/{path}/blobs/{digest}',
                            method='HEAD', token=self.token(repo))
        if status not in (200, 404):
            raise RuntimeError(f'Cannot check blob {repo}@{digest} (HTTP {status})')
        return status == 200

    def delete(self, repo, digest):
        if not self.write:
            raise RuntimeError('Read-only registry client cannot delete')
        checked_digest(digest)
        path = urllib.parse.quote(f'{self.ns}/{repo}', safe='/')
        status, _, _ = req(f'{self.base}/v2/{path}/manifests/{digest}',
                            method='DELETE', token=self.token(repo))
        if status not in (200, 202):
            raise RuntimeError(f'Delete failed: {repo}@{digest} (HTTP {status})')


class Graph:
    """A complete repository snapshot, including nested index/attestation graphs."""
    def __init__(self, registry, repo, tags):
        self.registry, self.repo = registry, repo
        self.roots, self.children, self.blobs, self.documents = {}, {}, {}, {}
        self.postorder, self.active = [], set()
        for tag in tags:
            self.roots[tag] = self.load(tag)

    def load(self, ref, expected=None):
        if ref in self.documents:
            return ref
        digest, manifest = self.registry.manifest(self.repo, ref)
        checked_digest(digest)
        if expected and digest != expected:
            raise RuntimeError(f'Child digest mismatch: {self.repo}@{expected}')
        if not isinstance(manifest, dict):
            raise RuntimeError(f'Missing manifest: {self.repo}:{ref}')
        if digest in self.active:
            raise RuntimeError(f'Cycle in manifest graph: {self.repo}@{digest}')
        if digest in self.documents:
            if manifest != self.documents[digest]:
                raise RuntimeError(f'Conflicting manifest digest: {self.repo}@{digest}')
            return digest
        if not any(key in manifest for key in ('manifests', 'layers', 'blobs', 'config')):
            raise RuntimeError(f'Unsupported manifest shape: {self.repo}:{ref}')
        self.active.add(digest)
        children = manifest.get('manifests', [])
        layers = manifest.get('layers', []) + manifest.get('blobs', [])
        if manifest.get('config') is not None:
            layers.append(manifest['config'])
        if not isinstance(children, list):
            raise RuntimeError(f'Invalid children: {self.repo}:{ref}')
        self.blobs[digest] = {}
        # Include manifest bytes as well as payload blobs. Actual HTTP body
        # lengths are recorded by Registry; fixtures use their serialized JSON.
        size = getattr(self.registry, 'manifest_sizes', {}).get((self.repo, digest))
        self.blobs[digest][digest] = size if size is not None else len(json.dumps(manifest).encode())
        for descriptor in layers:
            blob, amount = self.descriptor(descriptor)
            if blob in self.blobs[digest] and self.blobs[digest][blob] != amount:
                raise RuntimeError(f'Conflicting size for {self.repo}@{blob}')
            self.blobs[digest][blob] = amount
        self.children[digest] = []
        for descriptor in children:
            child, _ = self.descriptor(descriptor)
            self.children[digest].append(self.load(child, expected=child))
        self.documents[digest] = manifest
        self.active.remove(digest)
        self.postorder.append(digest)
        return digest

    @staticmethod
    def descriptor(descriptor):
        if not isinstance(descriptor, dict):
            raise RuntimeError('Invalid blob/manifest descriptor')
        digest = checked_digest(descriptor.get('digest'))
        size = descriptor.get('size')
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            raise RuntimeError(f'Missing/invalid size for {digest}')
        return digest, size

    def reachable(self, roots):
        found, pending = set(), list(roots)
        while pending:
            digest = pending.pop()
            if digest not in found:
                found.add(digest)
                pending.extend(self.children[digest])
        return found

    def bytes(self, tags):
        blobs = {}
        for digest in self.reachable(self.roots[tag] for tag in tags):
            for blob, size in self.blobs[digest].items():
                if blob in blobs and blobs[blob] != size:
                    raise RuntimeError(f'Conflicting size for {self.repo}@{blob}')
                blobs[blob] = size
        return sum(blobs.values())


def repo_bytes(reg, repo, tags):
    return Graph(reg, repo, tags).bytes(tags)


def git_order():
    commits = subprocess.run(['git', 'log', '--format=%H'], capture_output=True,
                             text=True, check=True).stdout.split()
    return {commit: index for index, commit in enumerate(commits)}


IMAGE = re.compile(r'newName:\s*["\']?\S*?ocir\.io/[\w.-]+/([\w./-]+)["\']?\s*\n\s*newTag:\s*["\']?([\w.-]+)')


def parse_deployments(text):
    found = {}
    for repo, tag in IMAGE.findall(text):
        found.setdefault(repo, set()).add(tag)
    return found


def deployment_documents(root, ref=None):
    if ref:
        listing = subprocess.run(['git', 'ls-tree', '-r', '--name-only', ref, '--', root],
                                 capture_output=True, text=True, check=True).stdout.splitlines()
        return {path: subprocess.run(['git', 'show', f'{ref}:{path}'], capture_output=True,
                                     text=True, check=True).stdout for path in listing
                if path.endswith(('.yaml', '.yml'))}
    directory = Path(root)
    if not directory.is_dir():
        raise RuntimeError(f'Deployment overlay missing: {root}')
    return {str(path): path.read_text() for path in sorted(directory.rglob('*'))
            if path.suffix in ('.yaml', '.yml')}


def deployed_tags(root='k8s/overlays/oci-arm', ref=None):
    found = {}
    for text in deployment_documents(root, ref).values():
        for repo, tags in parse_deployments(text).items():
            found.setdefault(repo, set()).update(tags)
    if not found:
        raise RuntimeError('No deployment image tags found; refusing unprotected retention')
    return found


def previous_deployed_tags(current, root='k8s/overlays/oci-arm', ref=None):
    """Keep the nearest different historical deployment, if it still exists."""
    paths = [path for path, text in deployment_documents(root, ref).items() if parse_deployments(text)]
    history = subprocess.run(['git', 'log', '--format=%H', *([ref] if ref else []), '--', *paths],
                             capture_output=True, text=True, check=True).stdout.split()
    previous = {}
    pending = {repo for repo, tags in current.items() if any(SHA_TAG.fullmatch(tag) for tag in tags)}
    for commit in history:
        if not pending:
            break
        for path in paths:
            result = subprocess.run(['git', 'show', f'{commit}:{path}'], capture_output=True, text=True)
            if result.returncode:
                # The current image file may not exist before its creation.
                # A tree lookup distinguishes that case from a failed Git read.
                listing = subprocess.run(['git', 'ls-tree', commit, '--', path],
                                         capture_output=True, text=True, check=True)
                if listing.stdout:
                    raise RuntimeError(f'Cannot read historical overlay: {commit}:{path}')
                continue
            for repo, tags in parse_deployments(result.stdout).items():
                different = tags - current.get(repo, set())
                if repo in pending and different:
                    previous[repo] = different
                    pending.remove(repo)
    return previous


@dataclass
class Plan:
    graph: Graph
    kept: set
    doomed: set
    delete_digests: list

    @property
    def projected_bytes(self):
        return self.graph.bytes(self.kept)


def plan_retention(reg, repo, tags, order, deployed, previous, pins, keep=2):
    missing_deployed = {tag for tag in deployed if SHA_TAG.fullmatch(tag)} - set(tags)
    if missing_deployed:
        raise RuntimeError(f'Current deployment tag missing: {repo}: {sorted(missing_deployed)}')
    graph = Graph(reg, repo, tags)
    def position(tag):
        matches = [index for commit, index in order.items() if commit.startswith(tag)]
        return matches[0] if len(matches) == 1 else None
    builds = [(position(tag), tag) for tag in tags if SHA_TAG.fullmatch(tag)]
    builds = sorted((index, tag) for index, tag in builds if index is not None)
    recognized = {tag for _, tag in builds}
    kept = (set(tags) - recognized) | {tag for _, tag in builds[:keep]}
    kept.update(set(tags) & (set(deployed) | set(previous)))
    for ref in pins:
        if ref in graph.roots:
            kept.add(ref)
        elif DIGEST.fullmatch(ref):
            aliases = {tag for tag, digest in graph.roots.items() if digest == ref}
            if not aliases:
                raise RuntimeError(f'Pin {repo}@{ref} has no tagged root; cannot verify retention')
            kept.update(aliases)
        else:
            raise RuntimeError(f'Pinned tag missing: {repo}:{ref}')
    for ref in set(previous) - set(tags):
        print(f'::warning::Historical rollback tag already absent: {repo}:{ref}; no deletion planned for it')
    protected = graph.reachable(graph.roots[tag] for tag in kept)
    # Registry deletion is by digest, not tag. Retained aliases/children protect
    # every matching build tag; a doomed tag alone never grants deletion rights.
    kept.update(tag for tag, digest in graph.roots.items() if digest in protected)
    doomed = set(tags) - kept
    candidates = graph.reachable(graph.roots[tag] for tag in doomed) - protected
    deletion = [digest for digest in reversed(graph.postorder) if digest in candidates]
    return Plan(graph, kept, doomed, deletion)


def apply_plan(reg, plan):
    if not plan.delete_digests:
        return
    repo = plan.graph.repo
    fresh = Graph(reg, repo, reg.tags(repo))
    if fresh.roots != plan.graph.roots:
        raise RuntimeError(f'Tags changed after preflight: {repo}; refusing stale deletion plan')
    for digest in plan.delete_digests:
        reg.delete(repo, digest)
    remaining = Graph(reg, repo, reg.tags(repo))
    for tag in plan.kept:
        if remaining.roots.get(tag) != plan.graph.roots[tag]:
            raise RuntimeError(f'Retained tag changed/missing after deletion: {repo}:{tag}')
    if plan.doomed & remaining.roots.keys():
        raise RuntimeError(f'Deleted tags still present: {repo}')


def check_budget(sizes, budget=7, warn=6.5, label='Projected retained'):
    total = sum(sizes.values()) / GIB
    top = ', '.join(f'{repo} {size / GIB:.3f}' for repo, size in sorted(sizes.items(), key=lambda item: -item[1])[:5])
    print(f'{label} tagged reachability: {total:.3f} GiB (warning {warn:g}, limit {budget:g}); {top}')
    if total > budget:
        raise RuntimeError(f'OCIR {label.lower()} storage {total:.3f} GiB exceeds {budget:g} GiB')
    if total >= warn:
        print(f'::warning::OCIR {label.lower()} storage {total:.3f} GiB reached warning {warn:g} GiB')
    return total


class PendingLedger:
    """Blobs whose last reference this script deleted: {repo: {digest: bytes}}, recorded since a time.

    Bookkeeping only. A ledger that cannot be read or written must never stop a release or a deletion.
    """
    def __init__(self, path):
        self.path, self.loaded, self.since, self.blobs = Path(path), False, time.time(), {}
        try:
            data = json.loads(self.path.read_text())
            self.blobs = {repo: {checked_digest(blob): int(size) for blob, size in blobs.items()}
                          for repo, blobs in data['blobs'].items()}
            self.since, self.loaded = float(data['since']), True
        except Exception:  # Missing or damaged in any way: start over, and say so in every report.
            self.blobs = {}

    def save(self):
        partial = self.path.with_name(self.path.name + '.partial')
        try:
            partial.write_text(json.dumps({'since': self.since, 'blobs': self.blobs}, sort_keys=True))
            partial.replace(self.path)
        except OSError as error:
            print(f'::warning::Cannot save pending-deletion ledger: {error}')
            with contextlib.suppress(OSError):
                self.path.unlink()  # The old copy lacks these deletions; the next load must not trust it.

    def record(self, graph, deleted):
        """Call before deleting, so an interrupted cleanup still leaves its blobs listed.
        Blobs shared with a kept image may be listed too; measure() drops tagged ones."""
        for digest in deleted:
            for blob, size in graph.blobs[digest].items():
                if blob not in graph.documents:
                    self.blobs.setdefault(graph.repo, {})[blob] = size
        if deleted:
            self.save()

    def measure(self, reg, graphs):
        """Bytes still stored per repository. Released and re-tagged blobs leave the ledger, also
        when time runs out, so the next run continues instead of failing at the same place."""
        remaining, unchecked, deadline = {}, 0, time.monotonic() + MEASURE_SECONDS
        for repo, blobs in self.blobs.items():
            tagged = set().union(*graphs[repo].blobs.values()) if repo in graphs else set()
            for blob, size in blobs.items():
                if blob in tagged:
                    continue
                late = time.monotonic() > deadline
                unchecked += late
                if late or reg.blob_exists(repo, blob):
                    remaining.setdefault(repo, {})[blob] = size
        self.blobs = remaining
        if unchecked:
            raise RuntimeError(f'{unchecked} deleted layers not checked within {MEASURE_SECONDS}s')
        return {repo: sum(blobs.values()) for repo, blobs in remaining.items()}


def report_stored(ledger, reg, graphs, tagged, budget, enforce):
    """Tagged plus not-yet-released storage. Publication only warns: blocking a deployment
    releases nothing. The daily audit fails, which is what notifies someone."""
    try:
        if enforce and not ledger.loaded:
            raise RuntimeError('no usable pending-deletion ledger')
        pending = ledger.measure(reg, graphs)
        total = (sum(tagged.values()) + sum(pending.values())) / GIB
        top = ', '.join(f'{repo} {size / GIB:.3f}' for repo, size in sorted(pending.items(), key=lambda item: -item[1])[:5])
        if time.time() - ledger.since < RELEASE_SECONDS:
            since = time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(ledger.since))
            print(f'::warning::Ledger starts at {since}; storage held by earlier deletions is not included')
        print(f'Stored including unreleased deletions: {total:.3f} GiB (limit {budget:g}); pending {sum(pending.values()) / GIB:.3f} GiB: {top or "none"}')
    except Exception as error:  # A side measurement: whatever goes wrong must not stop a release.
        if enforce:
            raise RuntimeError(f'Cannot measure unreleased deletions: {error}') from error
        print(f'::warning::Cannot measure unreleased deletions: {error}')
        return
    if total > budget:
        message = f'OCIR stored {total:.3f} GiB including unreleased deletions exceeds {budget:g} GiB'
        if enforce:
            raise RuntimeError(message)
        print(f'::warning::{message}')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--keep', type=int, default=2)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--apply', action='store_true', help='Explicitly permit deletion')
    mode.add_argument('--dry-run', action='store_true', help='Read-only retention projection (default)')
    mode.add_argument('--audit', action='store_true', help='Read-only current storage check; never delete')
    mode.add_argument('--preflight', action='store_true', help='Read-only projected retention budget gate')
    parser.add_argument('--deployment-ref', help='Fresh Git ref holding deployment/rollback tags (CI: origin/main)')
    parser.add_argument('--repo', action='append', help='Restrict retention, never the global budget')
    parser.add_argument('--pin', action='append', default=[], metavar='REPO:REF')
    parser.add_argument('--cache-digest', metavar='REPO')
    parser.add_argument('--drop', nargs=2, metavar=('REPO', 'DIGEST'))
    parser.add_argument('--budget-gib', type=float, default=7)
    parser.add_argument('--warn-gib', type=float, default=6.5)
    parser.add_argument('--pending-ledger', metavar='FILE', help='Track deleted blobs until the registry releases them')
    parser.add_argument('--stored-budget-gib', type=float, default=8.8,
                        help='Tagged plus unreleased storage; the bucket shares the same free 10 GB')
    args = parser.parse_args(argv)
    if args.keep < 2 or not 0 < args.warn_gib <= args.budget_gib:
        parser.error('keep must be >=2 and 0 < warning <= budget')
    required = ['OCIR_REGION', 'OCIR_NAMESPACE', 'OCIR_USERNAME', 'OCIR_TOKEN']
    if any(not os.environ.get(key) for key in required):
        raise RuntimeError('Missing required OCIR environment variables')
    reg = Registry(*(os.environ[key] for key in required), write=args.apply)
    ledger = PendingLedger(args.pending_ledger) if args.pending_ledger else None
    if args.cache_digest:
        if args.drop or args.apply or args.audit or args.preflight:
            parser.error('--cache-digest is a standalone read-only operation')
        digest, _ = reg.manifest(args.cache_digest, 'buildcache', missing_ok=True)
        print(digest or '')
        return 0
    if args.drop:
        if args.audit or args.preflight or args.pin:
            parser.error('--drop is a standalone cache operation')
        repo, digest = args.drop
        checked_digest(digest)
        graph = Graph(reg, repo, reg.tags(repo))
        reachable = graph.reachable(graph.roots.values())
        if digest in reachable:
            print(f'Cache digest still referenced; retained: {repo}@{digest}')
            return 0
        # Read first: missing/error must not be mistaken for a successful delete.
        graph.load(digest, expected=digest)
        candidates = graph.reachable([digest]) - reachable
        if args.apply and ledger:
            ledger.record(graph, candidates)
        for candidate in reversed(graph.postorder):
            if candidate not in candidates:
                continue
            if args.apply:
                reg.delete(repo, candidate)
            else:
                print(f'Dry-run cache deletion: {repo}@{candidate}')
        return 0
    repos = reg.repos()
    if not repos:
        raise RuntimeError('Empty namespace catalogue; refusing an unmeasured budget')
    if args.repo and set(args.repo) - set(repos):
        raise RuntimeError('Requested retention repository missing from catalogue')
    pins = {}
    for value in args.pin:
        if ':' not in value:
            parser.error('--pin expects REPO:REF')
        repo, ref = value.split(':', 1)
        pins.setdefault(repo, set()).add(ref)
    if set(pins) - set(repos):
        raise RuntimeError('Pinned repository missing from catalogue')
    current, previous = {}, {}
    if not args.audit:
        current = deployed_tags(ref=args.deployment_ref)
        previous = previous_deployed_tags(current, ref=args.deployment_ref)
        missing_repos = {repo for repo, tags in current.items() if any(SHA_TAG.fullmatch(tag) for tag in tags)} - set(repos)
        if missing_repos:
            raise RuntimeError(f'Current deployment repository missing: {sorted(missing_repos)}')
    order = git_order() if not args.audit else {}
    plans, current_sizes, projected, audited = [], {}, {}, {}
    for repo in repos:
        tags = reg.tags(repo)
        missing_deployed = {tag for tag in current.get(repo, set()) if SHA_TAG.fullmatch(tag)} - set(tags)
        if missing_deployed:
            raise RuntimeError(f'Current deployment tag missing: {repo}: {sorted(missing_deployed)}')
        if args.audit or args.repo and repo not in args.repo:
            graph = audited[repo] = Graph(reg, repo, tags)
            current_sizes[repo] = projected[repo] = graph.bytes(tags)
        else:
            plan = plan_retention(reg, repo, tags, order, current.get(repo, set()),
                                  previous.get(repo, set()), pins.get(repo, set()), args.keep)
            plans.append(plan)
            current_sizes[repo] = plan.graph.bytes(tags)
            projected[repo] = plan.projected_bytes
            print(f'[{repo}] keep {len(plan.kept)}, remove {len(plan.doomed)} tag(s), {len(plan.delete_digests)} manifest(s)')
    if args.audit:
        check_budget(current_sizes, args.budget_gib, args.warn_gib, 'Current')
        if ledger:
            report_stored(ledger, reg, audited, current_sizes, args.stored_budget_gib, enforce=True)
        return 0
    print(f'Current tagged reachability: {sum(current_sizes.values()) / GIB:.3f} GiB')
    # Permit recovery from an existing excess only if the complete, protected
    # post-retention graph fits. No deletion happens when projection is over cap.
    check_budget(projected, args.budget_gib, args.warn_gib)
    if not args.apply:
        print('Read-only: no registry changes made')
        return 0
    for plan in plans:
        if ledger:
            ledger.record(plan.graph, set(plan.delete_digests))
        apply_plan(reg, plan)
    # No cached kept-tag list: inventory and read every surviving graph afresh.
    final_repos = reg.repos()
    if not final_repos:
        raise RuntimeError('Empty namespace catalogue after cleanup')
    final_graphs = {repo: Graph(reg, repo, reg.tags(repo)) for repo in final_repos}
    for plan in plans:
        graph = final_graphs.get(plan.graph.repo)
        for tag in plan.kept:
            if graph is None or graph.roots.get(tag) != plan.graph.roots[tag]:
                raise RuntimeError(f'Retained tag changed/missing in final inventory: {plan.graph.repo}:{tag}')
    fresh = {repo: graph.bytes(graph.roots) for repo, graph in final_graphs.items()}
    check_budget(fresh, args.budget_gib, args.warn_gib, 'Verified after cleanup')
    if ledger:
        report_stored(ledger, reg, final_graphs, fresh, args.stored_budget_gib, enforce=False)
        ledger.save()
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (RuntimeError, ValueError, TypeError, KeyError, urllib.error.URLError) as error:
        print(f'::error::{error}', file=sys.stderr)
        sys.exit(1)
