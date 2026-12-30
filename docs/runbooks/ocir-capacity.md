<!-- source: scripts/ocir-prune.py, scripts/test_ocir_prune.py, portal-fe/scripts/split-games-layer.mjs, .github/workflows/images.yml, .github/workflows/ocir-audit.yml -->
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

## Storage held by deleted images

OCIR keeps the layers of a deleted image for up to 48 hours. They leave every tag, so tagged
reachability drops at once while the stored amount does not: a day with many builds can hold
several GiB that the 7 GiB cap never sees.

The registry cannot list those layers, but a blob `HEAD` answers 200 until they are released and
404 afterwards. `--pending-ledger FILE` records the blobs of each manifest before deleting it and,
on every later run, asks the registry which of them still exist. The report line is
`Stored including unreleased deletions`. `images.yml` carries the file between runs in the Actions
cache (`ocir-pending-*`) and saves it even when cleanup fails halfway.

The limit is **8.8 GiB** (`--stored-budget-gib`): the free 10 GB is shared with Object Storage, and
the bucket holds up to three database dumps plus the market images, about 1.1 GiB. OCI reports and
charges this quantity in GiB (past invoices match the GiB sum minus 10), so no decimal conversion
applies. Recheck the number when a dump grows.

- During publication an excess, or a failed measurement, is only a warning. Blocking a deployment
  releases nothing; the layers expire on their own.
- The daily audit fails on an excess, on a failed measurement and on a missing or damaged ledger,
  and that failure is the notification.
- Billing uses the monthly average, so one day above the limit is not yet a charge.

The ledger carries its start time. Until it is 48 hours old, every report warns that earlier
deletions are not included, so losing it stays visible in later runs. Unreadable or unwritable
ledgers and a slow registry never stop a deletion or a release. Not covered: deletions made outside
this script, deletions made by `v*` tag runs (their cache is invisible to `main`), images replaced
by pushing the same tag again, and deletions of a run that could not save the cache (a killed runner
or a cache service error).
The ledger lives in the Actions cache, so a manual `--audit` without it shows tagged storage only.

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
untagged orphan manifests or expose OCI billing totals; the ledger above only covers
blobs this script deleted. Consequently this guard is not evidence that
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

## Separate portal payload layers

The portal image separates stable immediate
`dist/dioramas/gyeongju/regional/*.bin` payloads from the volatile `viewer.*`
and `exhibits.*` runtimes. The split runs after the unchanged Vite, prerender,
HTML and previous-asset retention steps. nginx receives the stable tree first
and the remaining dist tree second, at the original paths. Binary content is
never rewritten; stable staging metadata is canonical so a volatile rebuild can
reuse the same independent layer. The release asset lists and `.prev-release`
handling stay unchanged.

`split-games-layer.mjs` does the same for everything under `dist/games` except HTML. The build
stamps only game HTML, so images, compressed engine output and scripts are byte-identical until the
games submodule or the minifier changes. Outside Unity `Build/` their names carry no content hash
and nginx derives the ETag from modification time and size, so the modification time is computed
from the content: an edit gets a new ETag (two same-size versions share one with a chance of 1 in
600 million), and an unchanged file keeps its ETag across deployments.

These dates are years old. Without `Cache-Control` a browser estimates freshness from them and may
not ask again for months, so `nginx.conf` sets it for every path under `/games/`.

Repeat the local partition/reassembly checks with:

```bash
node --test portal-fe/scripts/split-diorama-layer.test.mjs portal-fe/scripts/split-games-layer.test.mjs
```

The diorama tests include every checked-in Gyeongju file and verify its final URL and
SHA256 after combining both output trees. They also vary runtime files and input
mtimes across builds while checking identical stable bytes/metadata. Image-layer
and physical registry savings depend on BuildKit cache reuse and garbage
collection; the stable byte count is an estimate of payload duplication avoided
per additional retained volatile-only build, not a claim of billed reclamation.

## OCI 일일 비용·사용량 점검

OCI CLI의 DEFAULT 프로필과 계정 홈 리전을 사용하는 PAYG 계정용 도구입니다.
기존 자격 증명으로 사용량과 비용을 조회합니다. 자격 증명은 복사하지 않으며 리소스나 결제 설정도 바꾸지 않습니다.
Python 3.11 이상이 필요합니다. 실행 전 `scripts/oci-cost-monitor.py`의 한도와 단위를 계정의 요금 조건과 대조하세요.

월초부터 집계가 끝난 날까지는 실제 사용량을 씁니다. 남은 날짜에는 월초부터의 하루 평균과
최근 3일, 7일 평균 중 가장 큰 값을 적용합니다. 이미 확인된 사용량이 그날 예상보다 크면 확인한 값을 씁니다.
이미지와 객체 저장 공간은 두 자료가 모두 집계된 날짜를 기준으로 각각 계산합니다. 예상치는 최종 청구액과 다를 수 있습니다.

실제 사용량과 월말 예상치가 한도의 80%, 90%, 95%에 도달하거나 한도를 초과할 것으로 예상되면 알립니다.
모든 서비스의 비용을 통화별로 확인하며, 비용이 처음 잡히거나 경고가 해제될 때도 알립니다.
월이 바뀌거나 경고 단계가 달라지면 새로 알립니다. 금액만 달라졌을 때는 같은 경고를 반복하지 않습니다.

등록 직후 한 번, 이후 매일 오전 9시 15분에 Mac의 현지 시각을 기준으로 실행합니다.
기본 기록은 `~/Library/Application Support/oci-cost-monitor/monitor.log`에, 오류 출력은 같은 폴더의
`error.log`에 남습니다. 이미 설치된 terminal-notifier의 실행 파일을 지정하면 macOS 알림도 받을 수 있습니다.
외부 알림 채널은 사용하지 않습니다.

집계 누락과 단위 불일치, 조회·기록·알림 실패는 오류로 처리합니다. 정상적으로 확인한 경고는 기록 후 종료 코드 0을 반환합니다.
Mac이 꺼져 있거나 로그인하지 않았을 때는 실행되지 않으므로 로그의 최신 집계일도 확인하세요.

```sh
# 상태를 저장하거나 알림을 보내지 않고 조회
python3 scripts/oci-cost-monitor.py --dry-run
python3 scripts/oci-cost-monitor-launchd.py install --dry-run

# 아래 두 등록 방법 중 하나를 선택
python3 scripts/oci-cost-monitor-launchd.py install --confirm
python3 scripts/oci-cost-monitor-launchd.py install --confirm --notify --notifier-path /absolute/path/terminal-notifier.app/Contents/MacOS/terminal-notifier

# 등록 해제 후에도 로컬 로그와 상태 기록은 유지
python3 scripts/oci-cost-monitor-launchd.py uninstall --confirm

python3 -m unittest discover -s scripts -p 'test_oci_cost_monitor.py'
```
