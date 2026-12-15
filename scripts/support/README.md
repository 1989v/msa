# Local private support reviewer

This directory contains a consumer and an **uninstalled** launchd template. It does not install a schedule, start Codex, fetch a model, migrate a database, publish replies or apply patches automatically during setup or tests.

Each invocation claims at most 10 jobs from the account service, one at a time. The example schedule runs every 1800 seconds. A nonblocking lock prevents overlapping local invocations. Server leases, completion tokens and bounded attempts remain authoritative across hosts. HTTP errors stop the invocation; model failures post `LOCAL_MODEL_UNAVAILABLE` with `retry=true`. The server owns delayed retries and their limit. A rejected completion is never retried with another lease.

Ordinary accounts and usage, advertising or partnership requests produce `NOTIFY_OPERATOR` without invoking the model. Only explicitly permitted BUG/IMPROVEMENT selections can reach local evaluation. Account, commerce, trading, login and ambiguous selections produce `REVIEW_REQUIRED`. For eligible selections the local model evaluates potential changes against the repository, returning an allowlisted recommendation: `CHECK_LOADING`, `CHECK_CONTENT`, `REVIEW_NAVIGATION`, `PROFILE_PERFORMANCE`, `EVALUATE_FEATURE`, `LOW_RISK_SUGGESTION`, or `REVIEW_REQUIRED`. These are operator-only recommendations; none claims a fix was applied. A human chooses any public response separately.

The worker projects each claim down to four registered enum selections before composing its prompt. Ticket identifiers, lease tokens, account information, worker credentials, free text and unknown fields never enter the model prompt or model environment. `targets.json` mirrors the domain's registered service/page values; update it when `SupportTarget` changes. Unknown values stop processing without acknowledgement and must be investigated locally.

The model subprocess uses `codex exec --oss --local-provider ollama --ephemeral --sandbox read-only`, approval policy `never`, disabled web search and disabled OpenTelemetry exporters. HOME, CODEX_HOME and TMPDIR are temporary; the inherited environment is replaced with a small allowlist. No cloud credentials, worker token, user Codex config, or telemetry environment variables are inherited. Only the temporary result's allowlisted enum is sent back to the server; stdout/stderr from the model are discarded. Read-only is mandatory and no generated patch is executed. The model process has a 90-second timeout, below the server's 600-second lease.

## Configuration and activation

Activation requires separate approval. Keep the template in the repository unmodified; make a private copy only after approval. Provision an existing local-only Ollama instance and preload an approved model separately. Use a Codex version supporting all listed flags; incompatible CLI/model output fails closed and is reported as unavailable. Model download and real Codex execution are not part of the stub tests.

Set these variables in the private launchd copy:

| Variable | Meaning |
| --- | --- |
| `SUPPORT_WORKER_URL` | Direct account service or prearranged local tunnel, e.g. `http://127.0.0.1:18081`; an explicit port is required |
| `SUPPORT_WORKER_TOKEN` | At least 32 URL-safe characters, matching the account service worker secret; no fallback |
| `SUPPORT_MODEL_URL` | Existing local Ollama root URL, e.g. `http://127.0.0.1:11434` |
| `SUPPORT_LOCAL_MODEL` | Explicit preloaded local model name; no default model |
| `SUPPORT_CODEX_BIN` | Absolute path to a trusted existing Codex executable |
| `SUPPORT_REPOSITORY` | Absolute local repository path for read-only evaluation |
| `SUPPORT_STATE_DIR` | Existing absolute directory owned by the current user with mode 0700 |

Both endpoints must use literal `127.0.0.1`, HTTP and an explicit port. Redirects and environment HTTP proxies are disabled for worker requests. Keep the worker API off the public gateway. Protect the private plist, state directory and logs with user-only permissions; never commit credentials. Server ownership keys and the worker token are separate secrets. Do not enable telemetry, usage upload, hooks or new LaunchAgents as part of setup without authorization.

After approval, substitute the absolute Python/script/state paths, store a private plist with mode 0600 and install it using the normal local launchd process. First run once against a synthetic isolated account service and verify an operator-only analysis code, then enable the interval. A real run may read repository source through the local model; only approved local models/endpoints may be used. Stop by unloading the approved launchd job before changing server routing or secrets. Do not remove the server queue or alter leases; unfinished jobs become reclaimable after lease expiry.

## Offline checks

```sh
python3 -m unittest discover -s scripts/support -p 'test_*.py' -v
```

Tests use in-process stubs and a mocked subprocess, with no real Codex, model service, database or schedule. They cover the 10-job cap, filtering, malformed input/output, local endpoint restrictions, result errors and isolation of model credentials. Live CLI compatibility and deployment connectivity require a separately approved smoke test.
