#!/usr/bin/env python3
"""Local review only. No replies, patches, installation or remote model calls."""
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

TARGETS = json.loads(Path(__file__).with_name("targets.json").read_text())
CATEGORIES = {"BUG", "IMPROVEMENT", "USAGE", "PARTNERSHIP", "ADVERTISING"}
PROBLEMS = {"NOT_LOADING", "WRONG_CONTENT", "HARD_TO_USE", "TOO_SLOW", "MISSING_FEATURE", "AD_PLACEMENT", "OTHER"}
MODEL_CODES = {"LOW_RISK_SUGGESTION", "REVIEW_REQUIRED", "CHECK_LOADING", "CHECK_CONTENT",
               "REVIEW_NAVIGATION", "PROFILE_PERFORMANCE", "EVALUATE_FEATURE"}
OPAQUE = re.compile(r"[A-Za-z0-9_-]{16,128}\Z")
MAX_JOBS = 10
MAX_BYTES = 32768


class WorkerError(Exception):
    pass


def localhost_url(value):
    parsed = urllib.parse.urlsplit(value)
    if (parsed.scheme != "http" or parsed.hostname != "127.0.0.1" or
            parsed.username or parsed.password or parsed.path not in ("", "/") or
            parsed.query or parsed.fragment):
        raise WorkerError("loopback URL required")
    try:
        if parsed.port is None:
            raise WorkerError("explicit port required")
    except ValueError:
        raise WorkerError("invalid port") from None
    return value.rstrip("/")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise WorkerError("redirect rejected")


class WorkerAPI:
    def __init__(self, base, token):
        self.base = localhost_url(base)
        if len(token) < 32 or not re.fullmatch(r"[A-Za-z0-9_-]+", token):
            raise WorkerError("invalid worker token")
        self.token = token
        self.client = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())

    def post(self, path, body):
        request = urllib.request.Request(self.base + path, data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json", "X-Support-Worker-Token": self.token}, method="POST")
        try:
            with self.client.open(request, timeout=10) as response:
                raw = response.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                raise WorkerError("response too large")
            value = json.loads(raw)
            if not isinstance(value, dict) or "data" not in value:
                raise WorkerError("invalid API response")
            return value["data"]
        except (urllib.error.URLError, ValueError, OSError):
            raise WorkerError("worker API failed") from None


def validate_claim(value):
    if not isinstance(value, dict) or set(value) != {"id", "submission", "leaseToken", "autoFixAllowed"}:
        raise WorkerError("invalid claim")
    for key in ("id", "leaseToken"):
        if not isinstance(value[key], str) or not OPAQUE.fullmatch(value[key]):
            raise WorkerError("invalid claim key")
    submission = value["submission"]
    if type(value["autoFixAllowed"]) is not bool or not isinstance(submission, dict) or set(submission) != {"service", "page", "category", "problem"}:
        raise WorkerError("invalid submission")
    if any(not isinstance(v, str) for v in submission.values()):
        raise WorkerError("invalid selection")
    if (submission["service"] not in TARGETS["services"] or
            submission["page"] not in TARGETS["pages"] + (TARGETS["game_pages"] if submission["service"] == "game" else []) or
            submission["category"] not in CATEGORIES or submission["problem"] not in PROBLEMS):
        raise WorkerError("unknown selection")
    return submission


def local_review(submission, *, codex, repository, model, model_url):
    """Only the validated four enum selections enter the model process."""
    localhost_url(model_url)
    if not re.fullmatch(r"[A-Za-z0-9_.:/-]{1,128}", model):
        raise WorkerError("invalid local model")
    if not Path(codex).is_absolute() or not Path(codex).is_file():
        raise WorkerError("absolute Codex executable required")
    if not Path(repository).is_dir():
        raise WorkerError("repository required")
    schema = {"type": "object", "properties": {"code": {"type": "string", "enum": sorted(MODEL_CODES)}}, "required": ["code"], "additionalProperties": False}
    prompt = ("Review only the enum selections below against the local repository. Read only; do not write, run tests, "
              "use network tools, open credentials, or apply changes. Evaluate whether a small presentation-only bug or "
              "usability improvement could be proposed. Authentication, payments, permissions, data changes, deployment, "
              "ambiguous evidence and changes requiring new design need REVIEW_REQUIRED. LOW_RISK_SUGGESTION is only "
              "a potential proposal for a human, never a completed fix. Return only the schema.\n" + json.dumps(submission, sort_keys=True))
    with tempfile.TemporaryDirectory(prefix="support-review-") as directory:
        root = Path(directory)
        (root / "schema.json").write_text(json.dumps(schema))
        env = {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "HOME": directory, "CODEX_HOME": str(root / "codex"),
               "TMPDIR": directory, "OLLAMA_BASE_URL": model_url, "DO_NOT_TRACK": "1"}
        command = [codex, "exec", "--oss", "--local-provider", "ollama", "--ephemeral", "--sandbox", "read-only",
                   "--skip-git-repo-check", "--model", model, "--cd", str(Path(repository).resolve()),
                   "-c", 'approval_policy="never"', "-c", 'web_search="disabled"',
                   "-c", 'otel.exporter="none"', "-c", 'otel.trace_exporter="none"', "-c", 'otel.log_user_prompt=false',
                   "-c", 'model_providers.ollama.base_url=' + json.dumps(model_url + "/v1"),
                   "-c", 'shell_environment_policy.inherit="none"',
                   "--output-schema", str(root / "schema.json"), "--output-last-message", str(root / "result.json"), "-"]
        try:
            with open(os.devnull, "wb") as sink:
                result = subprocess.run(command, input=prompt.encode(), stdout=sink, stderr=sink, env=env, timeout=90, check=False)
            output = root / "result.json"
            if result.returncode != 0 or not output.is_file() or output.stat().st_size > MAX_BYTES:
                raise WorkerError("local review failed")
            value = json.loads(output.read_text())
            if not isinstance(value, dict) or set(value) != {"code"} or value["code"] not in MODEL_CODES:
                raise WorkerError("invalid model result")
            return value["code"]
        except (subprocess.TimeoutExpired, OSError, ValueError, TypeError):
            raise WorkerError("local review failed") from None


def consume(api, review):
    completed = 0
    for _ in range(MAX_JOBS):
        claim = api.post("/internal/support/jobs/claim", {})
        if claim is None:
            break
        submission = validate_claim(claim)
        code, retry = "NOTIFY_OPERATOR", False
        if claim["autoFixAllowed"] and submission["category"] in {"BUG", "IMPROVEMENT"}:
            if submission["service"] not in {"portal", "game", "place", "blog", "rank"} or submission["page"] in {"login", "other"} or submission["problem"] == "OTHER":
                code = "REVIEW_REQUIRED"
            else:
                try:
                    code = review(submission)
                    if code not in MODEL_CODES:
                        raise WorkerError("invalid review result")
                except WorkerError:
                    code, retry = "LOCAL_MODEL_UNAVAILABLE", True
        result = api.post("/internal/support/jobs/" + claim["id"] + "/result", {"leaseToken": claim["leaseToken"], "code": code, "retry": retry})
        if result is not True:
            raise WorkerError("result rejected")
        completed += 1
    return completed


def main():
    try:
        # Remove the credential before spawning any model process.
        token = os.environ.pop("SUPPORT_WORKER_TOKEN", "")
        api = WorkerAPI(os.environ.get("SUPPORT_WORKER_URL", ""), token)
        options = {"codex": os.environ.get("SUPPORT_CODEX_BIN", ""), "repository": os.environ.get("SUPPORT_REPOSITORY", ""),
                   "model": os.environ.get("SUPPORT_LOCAL_MODEL", ""), "model_url": localhost_url(os.environ.get("SUPPORT_MODEL_URL", ""))}
        state = Path(os.environ.get("SUPPORT_STATE_DIR", ""))
        if not state.is_absolute() or not state.is_dir() or state.stat().st_uid != os.getuid() or state.stat().st_mode & 0o077:
            raise WorkerError("private state directory required")
        with (state / "consumer.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return 0
            count = consume(api, lambda submission: local_review(submission, **options))
        print("support review completed: " + str(count))
        return 0
    except (WorkerError, OSError, ValueError):
        # Never print request values, identifiers, credentials, model output or exception text.
        print("support review stopped; check local configuration or worker availability", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
