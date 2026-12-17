<!-- source: scripts/ocir-prune.py, scripts/test_ocir_prune.py, .github/workflows/images.yml, .github/workflows/ocir-audit.yml -->
# OCIR retention and capacity gate

Image publication retains at least two known Git build tags per repository, the
current overlay image, its nearest different historical overlay image, explicit
`--pin REPO:REF` references, all non-build tags, and unrecognized/ambiguous SHA
tags. These protections are additive, so a rollback or pin can retain more than
two builds. A historical rollback tag already absent from the registry produces
a warning; the guard does not recreate it or silently delete another image in
its place.

Retention operates on complete manifest graphs. An index, nested index,
platform image or attestation reachable from any kept reference protects its
digest from deletion, including aliases under old build tags. Old buildcache
graphs are deleted only when no current tagged graph retains them. Every delete
must return success; missing manifests, invalid/missing blob sizes, pagination
errors, conflicting sizes and failed child deletes fail the job. A tag race
between planning and application aborts deletion for that repository.

## Publication order

`images.yml` tests the guard, builds the requested images, then runs a read-only
retention preflight before editing or committing deployment manifests. It pins
all just-published service tags and freshly fetches `origin/main` to protect the
latest deployment and its previous distinct rollback, even for a queued build
whose original checkout predates another manifest publication. The projected protected graph must fit **7 GiB**;
**6.5 GiB** emits a GitHub warning. An existing excess may recover only when the
protected post-retention projection fits the cap. Thus an illustrative existing 8 GiB
inventory does not alone prohibit a verified plan below 7 GiB; it also does not
authorize deleting a protected rollback to force that outcome.

A missing current workflow-maintained SHA deployment tag or an empty namespace
catalogue fails before deletion; external non-build version tags are not treated
as workflow build tags. Historical rollback absence remains a warning.

After a passing preflight, explicit `--apply` performs cleanup and independently
reads the complete registry catalogue/tags/manifest graphs again. The fresh
post-cleanup measurement also rechecks every retained tag, including repositories
whose no-op plans skip redundant per-repository reads, and must meet the same cap before manifest publication.
`set -euo pipefail` preserves failures through the step-summary pipeline. Cache
lookup/deletion errors are no longer discarded.

OCIR image mutations serialize across main and release tags. The independent
daily audit has a separate queue and checks for active/pending image workflows
first; it defers rather than displacing a queued production release. It uses
only existing `OCIR_REGION`, `OCIR_NAMESPACE`, `OCIR_USERNAME`, `OCIR_TOKEN`
secrets, a pull-scoped registry token and read-only GitHub permissions. A new
release can start after that check; the audit itself never mutates the registry.

## Read-only checks

```bash
python3 -m unittest discover -s scripts -p 'test_ocir_prune.py' -v
python3 scripts/ocir-prune.py --audit --warn-gib 6.5 --budget-gib 7
python3 scripts/ocir-prune.py --preflight --keep 2 --pin portal-fe:COMMIT_TAG
# Omitting a mode or using --dry-run also makes no registry writes.
```

Do not put credentials in command arguments or logs. Provide existing secret
environment variables through the normal CI/operator session. `--repo` restricts
which repositories may be pruned; it never narrows the global budget inventory.
Deletion requires explicit `--apply`. A failed preflight leaves all tags intact.
A failure after an index delete is reported, never counted as fully successful;
rerun a read-only audit and investigate the failed digest before any further cleanup.

## Measurement limits

The report is **tagged reachability**, with blobs deduplicated per repository
and HTTP manifest bytes included. It recursively reads nested manifests and
attestations rather than trusting top-level sizes. Registry v2 cannot enumerate
untagged orphan manifests, expose OCI billing totals, or confirm asynchronous
physical garbage collection. Consequently this guard is not evidence that
physical/billed storage was reclaimed. Compare it with the independent OCI
storage/cost monitor, and investigate any discrepancy. A child digest returning
404 makes the graph incomplete and fails the guard; it is never assigned zero
bytes, even when described as an attestation.

## Missing-child recovery

A platform digest shared by multiple indexes must never be deleted while any
kept index references it. The guard now protects that complete graph. Existing
broken graphs still need separate recovery: multiple indexes can reference the
same unavailable platform child digest. A 404 even with the descriptor's exact media type is missing
data, not a zero-byte attestation.

Preserve the affected index/descriptor evidence. Restore the exact missing
manifest and blobs from an authoritative image/archive if available, or publish
and verify a replacement image and retire damaged indexes only after deployment/rollback protection is
resolved. Do not add an audit
skip, treat 404 as success, or delete a protected shared child to unblock CI.
The script performs none of these recovery mutations automatically.

## Immutable portal payload layer

The portal image separates stable immediate
`dist/dioramas/gyeongju/regional/*.bin` payloads from the volatile `viewer.*`
and `exhibits.*` runtimes. The split runs after the unchanged Vite, prerender,
HTML and previous-asset retention steps. nginx receives the stable tree first
and the remaining dist tree second, at the original paths. Binary content is
never rewritten; stable staging metadata is canonical so a volatile rebuild can
reuse the same independent layer. The release asset lists and `.prev-release`
handling stay unchanged.

Repeat the local partition/reassembly checks with:

```bash
node --test portal-fe/scripts/split-diorama-layer.test.mjs
```

The tests include every checked-in Gyeongju file and verify its final URL and
SHA256 after combining both output trees. They also vary runtime files and input
mtimes across builds while checking identical stable bytes/metadata. Image-layer
and physical registry savings depend on BuildKit cache reuse and garbage
collection; the stable byte count is an estimate of payload duplication avoided
per additional retained volatile-only build, not a claim of billed reclamation.
