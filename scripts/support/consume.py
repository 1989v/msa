#!/usr/bin/env python3
"""One manually requested claim/result in an existing session. No model or scheduler."""
import fcntl
import json
import os
from pathlib import Path
import re
import sys
import argparse
import stat
import time
import urllib.error
import urllib.parse
import urllib.request

TARGETS = json.loads(Path(__file__).with_name("targets.json").read_text())
CATEGORIES = {"BUG", "IMPROVEMENT", "USAGE", "PARTNERSHIP", "ADVERTISING"}
PROBLEMS = {"NOT_LOADING", "WRONG_CONTENT", "HARD_TO_USE", "TOO_SLOW", "MISSING_FEATURE", "AD_PLACEMENT", "OTHER"}
RECOMMENDATIONS = {"LOW_RISK_SUGGESTION", "REVIEW_REQUIRED", "CHECK_LOADING", "CHECK_CONTENT",
               "REVIEW_NAVIGATION", "PROFILE_PERFORMANCE", "EVALUATE_FEATURE"}
OPAQUE = re.compile(r"[A-Za-z0-9_-]{16,128}\Z")
MAX_BYTES = 32768


class WorkerError(Exception):
    pass


class StaleLease(WorkerError):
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
        except urllib.error.HTTPError as error:
            if error.code == 409:
                raise StaleLease("stale lease") from None
            raise WorkerError("worker API failed") from None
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


def private_file(path, flags=os.O_RDONLY):
    descriptor = os.open(path, flags | os.O_NOFOLLOW, 0o600)
    info = os.fstat(descriptor)
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077 or info.st_nlink != 1:
        os.close(descriptor)
        raise WorkerError("private regular file required")
    return descriptor


class Session:
    def __init__(self, directory, api, now=time.time):
        self.directory, self.api, self.now = Path(directory), api, now
        self.path = self.directory / "claim.json"

    def load(self):
        try:
            with os.fdopen(private_file(self.path)) as source:
                raw = source.read(MAX_BYTES + 1)
        except FileNotFoundError:
            return None
        if len(raw) > MAX_BYTES:
            raise WorkerError("invalid private state")
        value = json.loads(raw)
        if not isinstance(value, dict) or type(value.get("expiresAt")) not in (int, float):
            raise WorkerError("invalid private state")
        if value.get("claim") is not None:
            validate_claim(value["claim"])
        return value

    def save(self, value):
        # Same-directory atomic replacement leaves the old state intact on failed writes.
        temporary = self.directory / ("state-" + os.urandom(16).hex())
        with os.fdopen(private_file(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL), "w") as target:
            json.dump(value, target)
            target.flush()
            os.fsync(target.fileno())
        os.replace(temporary, self.path)

    def display(self, state):
        if state is None:
            return {"state": "EMPTY"}
        if state["expiresAt"] <= self.now() or state.get("stale"):
            return {"state": "STALE"}
        if state.get("claim") is None:
            return {"state": "CLAIM_UNCERTAIN"}
        claim = state["claim"]
        submission = validate_claim(claim)
        allowed = {"NOTIFY_OPERATOR", "REVIEW_REQUIRED"}
        if claim["autoFixAllowed"] and submission["category"] in {"BUG", "IMPROVEMENT"}:
            if submission["service"] in {"portal", "game", "place", "blog", "rank"} and submission["page"] not in {"login", "other"} and submission["problem"] != "OTHER":
                allowed |= RECOMMENDATIONS
        return {"state": "COMPLETION_UNCERTAIN" if state.get("intent") else "CLAIMED", "submission": submission, "allowedCodes": sorted(allowed)}

    def execute(self, action, code=None):
        state = self.load()
        if action == "show":
            return self.display(state)
        if action == "forget":
            if state and state["expiresAt"] > self.now() and not state.get("stale"):
                raise WorkerError("active or uncertain lease cannot be forgotten")
            if state:
                self.path.unlink()
            return {"state": "EMPTY"}
        if action == "claim":
            if state:
                raise WorkerError("finish or forget existing state first")
            # A lost response must not cause a second claim before the server lease expires.
            state = {"expiresAt": self.now() + 610, "claim": None}
            self.save(state)
            value = self.api.post("/internal/support/jobs/claim", {})
            if value is None:
                self.path.unlink()
                return {"state": "EMPTY"}
            validate_claim(value)
            # Expire locally before the server's 600-second lease; no renewal or automatic retry.
            state = {"expiresAt": self.now() + 540, "claim": value}
            self.save(state)
            return self.display(state)
        if not state or state["expiresAt"] <= self.now() or state.get("stale") or not state.get("claim"):
            raise WorkerError("no active local lease")
        claim = state["claim"]
        retry = action == "retry"
        code = "REVIEW_PENDING" if retry else code
        if not retry and code not in self.display(state)["allowedCodes"]:
            raise WorkerError("recommendation requires human review")
        intent = {"code": code, "retry": retry}
        if state.get("intent") and state["intent"] != intent:
            raise WorkerError("repeat the same completion after an uncertain response")
        state["intent"] = intent
        self.save(state)
        try:
            result = self.api.post("/internal/support/jobs/" + claim["id"] + "/result", {"leaseToken": claim["leaseToken"], **intent})
            if result is not True:
                raise StaleLease("result rejected")
        except StaleLease:
            state["stale"] = True
            self.save(state)
            raise
        self.path.unlink()
        return {"state": "REVIEW_PENDING" if retry else "FINISHED"}


def main():
    parser = argparse.ArgumentParser(description="Manually handle one support lease in the current session; no model or schedule.")
    subcommands = parser.add_subparsers(dest="action", required=True)
    for action in ("claim", "show", "retry", "forget"):
        subcommands.add_parser(action)
    subcommands.add_parser("finish").add_argument("code", choices=sorted(RECOMMENDATIONS | {"NOTIFY_OPERATOR"}))
    args = parser.parse_args()
    try:
        directory = Path(os.environ.get("SUPPORT_STATE_DIR", ""))
        info = directory.lstat()
        if not directory.is_absolute() or not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise WorkerError("private state directory required")
        token_path = Path(os.environ.get("SUPPORT_TOKEN_FILE", ""))
        if not token_path.is_absolute():
            raise WorkerError("private token file required")
        with os.fdopen(private_file(token_path)) as source:
            token = source.read(1024).strip()
        api = WorkerAPI(os.environ.get("SUPPORT_WORKER_URL", ""), token)
        with os.fdopen(private_file(directory / "session.lock", os.O_RDWR | os.O_CREAT), "w") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise WorkerError("another command holds the local session") from None
            result = Session(directory, api).execute(args.action, getattr(args, "code", None))
        print(json.dumps(result, sort_keys=True))
        return 0
    except (WorkerError, OSError, ValueError, TypeError, KeyError):
        # No raw values, server bodies, lease keys or credential errors reach stdout/stderr.
        print("Support command stopped. Check private configuration; use show for local lease state.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
