# Support pool commands for an existing session

Tickets remain in the account service pool until a user-opened session explicitly claims one. This CLI does not start Codex, call a model API, process a batch, install a launcher or register a schedule. A user-scheduled session can invoke the same commands when its own task explicitly calls for them; this directory supplies no scheduling mechanism.

Configure `SUPPORT_WORKER_URL` as an existing private account endpoint exposed on literal loopback, for example `http://127.0.0.1:18081`. No public gateway route, redirects or environment HTTP proxies are used. Set `SUPPORT_TOKEN_FILE` to an absolute, user-owned regular file with mode 0600 containing the existing worker token (at least 32 URL-safe characters). Do not put the credential in command arguments, committed files, prompts or stdout. The CLI does not load or change ownership-key configuration.

Set `SUPPORT_STATE_DIR` to a separate absolute user-owned directory with mode 0700 **for each existing session**. Do not reuse another live session's directory or a shared default. Commands intentionally address the one lease in that directory; a second session using the same directory could otherwise complete the first session's lease. A nonblocking lock serializes overlapping commands within a directory; the server leases arbitrate independent directories/hosts. Keep the directory until its lease is completed or safely expired.

```sh
python3 scripts/support/consume.py claim
python3 scripts/support/consume.py show
python3 scripts/support/consume.py finish CHECK_LOADING
# Alternative to finish (do not run both): postpone the current review:
python3 scripts/support/consume.py retry
```

`claim` makes one claim request and prints only the four registered service/page/category/problem selections, a fixed state and allowed result codes. Neither ticket ids nor lease tokens appear in stdout or arguments. The private mode-0600 state stores only those selections, the server lease/id, grant flag, local expiry and any fixed completion intent. Human title/body, account identity and free text are rejected and never retained. `targets.json` must stay aligned with the domain registry.

The current session reviews the selections itself and may read local code within its authorized scope. The CLI neither analyzes nor modifies source. Ordinary accounts and usage, advertising or partnership requests allow `NOTIFY_OPERATOR` or `REVIEW_REQUIRED`. Explicitly granted BUG/IMPROVEMENT requests on eligible presentation targets may allow `CHECK_LOADING`, `CHECK_CONTENT`, `REVIEW_NAVIGATION`, `PROFILE_PERFORMANCE`, `EVALUATE_FEATURE` or `LOW_RISK_SUGGESTION`. Authentication, permissions, payments, data changes, deployments and ambiguous reports require human judgment. No result code means that a fix was applied. Server grant checks run again at completion and remain authoritative after revocation.

`finish <code>` posts one operator-only recommendation for the stored lease and clears local state after acknowledgement. Public replies are a separate administrator action. `retry` posts `REVIEW_PENDING` with `retry=true`; it means the review remains pending, with the server's delayed retry and five-attempt limit. `finish REVIEW_PENDING` is unavailable. No command retries automatically.

Local leases expire after 540 seconds, before the server's 600-second lease. `show` returns `STALE` after local expiry and completion is then blocked. `forget` clears only expired or server-rejected state; it never deletes server data or abandons an active known/uncertain lease. After a conflict, use `forget`, then explicitly `claim` again if needed. A lost claim response retains an uncertainty marker for 610 seconds to avoid accidentally claiming another job. A lost completion response retains the exact completion intent; repeat the same finish/retry command within the local lease window. Switching its result after an uncertain response is blocked. Server completion remains idempotent. If the local window expires, forget the local state and allow the server's lease/retry policy to recover the job.

There is no model/provider configuration, dependency install, telemetry configuration, database access or deploy step here. Live endpoint access, worker-secret provisioning and an optional user-created scheduled session require the user's existing authorization. Nothing in these commands publishes or deploys a change.

## Offline verification

```sh
python3 -m unittest discover -s scripts/support -p 'test_*.py' -v
```

Tests use stub endpoints and temporary private state; they never invoke a model, Codex, a real database or a scheduler.
