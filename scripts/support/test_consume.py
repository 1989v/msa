import json
import os
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

import consume


def claim(category="BUG", allowed=True):
    return {"id": "a" * 32, "leaseToken": "b" * 32, "autoFixAllowed": allowed,
            "submission": {"service": "portal", "page": "home", "category": category, "problem": "NOT_LOADING"}}


class API:
    def __init__(self, value=None):
        self.value = value
        self.calls = []
        self.fail = None

    def post(self, path, body):
        self.calls.append((path, body))
        if self.fail:
            raise self.fail
        return self.value if path.endswith("/claim") else True


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.api = API(claim())
        self.clock = 1000
        self.session = consume.Session(self.temp.name, self.api, lambda: self.clock)

    def test_claims_one_without_model_or_identifiers_in_output(self):
        result = self.session.execute("claim")
        self.assertEqual(len(self.api.calls), 1)
        self.assertEqual(result["submission"], claim()["submission"])
        self.assertIn("CHECK_LOADING", result["allowedCodes"])
        for secret in ("a" * 32, "b" * 32, "leaseToken", "autoFixAllowed"):
            self.assertNotIn(secret, json.dumps(result))
        self.assertEqual(self.session.path.stat().st_mode & 0o777, 0o600)
        with self.assertRaises(consume.WorkerError):
            self.session.execute("claim")
        self.assertEqual(len(self.api.calls), 1)

    def test_finish_only_current_private_lease(self):
        self.session.execute("claim")
        self.assertEqual(self.session.execute("finish", "CHECK_LOADING"), {"state": "FINISHED"})
        self.assertFalse(self.session.path.exists())
        self.assertEqual(self.api.calls[-1][1], {"leaseToken": "b" * 32, "code": "CHECK_LOADING", "retry": False})

    def test_retry_means_pending_and_not_finished(self):
        self.session.execute("claim")
        with self.assertRaises(consume.WorkerError):
            self.session.execute("finish", "REVIEW_PENDING")
        self.assertEqual(self.session.execute("retry"), {"state": "REVIEW_PENDING"})
        self.assertEqual(self.api.calls[-1][1]["code"], "REVIEW_PENDING")
        self.assertTrue(self.api.calls[-1][1]["retry"])

    def test_untrusted_and_notification_only_claims_block_recommendations(self):
        for value in (claim(allowed=False), claim("USAGE"), claim("PARTNERSHIP"), claim("ADVERTISING")):
            self.api.value = value
            result = self.session.execute("claim")
            self.assertEqual(result["allowedCodes"], ["NOTIFY_OPERATOR", "REVIEW_REQUIRED"])
            with self.assertRaises(consume.WorkerError):
                self.session.execute("finish", "CHECK_LOADING")
            self.session.execute("finish", "NOTIFY_OPERATOR")

    def test_sensitive_targets_require_human(self):
        self.api.value["submission"]["service"] = "account"
        self.session.execute("claim")
        with self.assertRaises(consume.WorkerError):
            self.session.execute("finish", "CHECK_LOADING")
        self.session.execute("finish", "REVIEW_REQUIRED")

    def test_expired_state_cannot_complete_and_must_be_forgotten(self):
        self.session.execute("claim")
        with self.assertRaises(consume.WorkerError):
            self.session.execute("forget")
        self.clock += 541
        self.assertEqual(self.session.execute("show"), {"state": "STALE"})
        with self.assertRaises(consume.WorkerError):
            self.session.execute("finish", "CHECK_LOADING")
        self.session.execute("forget")
        self.assertEqual(len(self.api.calls), 1)

    def test_uncertain_claim_does_not_claim_another(self):
        self.api.fail = consume.WorkerError("network failure")
        with self.assertRaises(consume.WorkerError):
            self.session.execute("claim")
        self.assertEqual(self.session.execute("show"), {"state": "CLAIM_UNCERTAIN"})
        with self.assertRaises(consume.WorkerError):
            self.session.execute("claim")
        with self.assertRaises(consume.WorkerError):
            self.session.execute("forget")
        self.clock += 611
        self.session.execute("forget")

    def test_uncertain_completion_repeats_only_same_intent(self):
        self.session.execute("claim")
        self.api.fail = consume.WorkerError("lost response")
        with self.assertRaises(consume.WorkerError):
            self.session.execute("finish", "CHECK_LOADING")
        with self.assertRaises(consume.WorkerError):
            self.session.execute("retry")
        self.api.fail = None
        self.session.execute("finish", "CHECK_LOADING")
        self.assertEqual(self.api.calls[-1], self.api.calls[-2])

    def test_server_conflict_marks_state_stale(self):
        self.session.execute("claim")
        self.api.fail = consume.StaleLease("conflict")
        with self.assertRaises(consume.StaleLease):
            self.session.execute("finish", "CHECK_LOADING")
        self.assertEqual(self.session.execute("show"), {"state": "STALE"})
        self.session.execute("forget")

    def test_free_text_or_extra_claim_fields_are_not_stored(self):
        self.api.value["body"] = "private text"
        with self.assertRaises(consume.WorkerError):
            self.session.execute("claim")
        self.assertNotIn("private text", self.session.path.read_text())
        self.assertNotIn("a" * 32, self.session.path.read_text())

    def test_empty_pool_has_no_active_state(self):
        self.api.value = None
        self.assertEqual(self.session.execute("claim"), {"state": "EMPTY"})
        self.assertFalse(self.session.path.exists())

    def test_private_file_rejects_symlinks_and_public_modes(self):
        path = Path(self.temp.name) / "token"
        path.write_text("secret")
        path.chmod(0o644)
        with self.assertRaises(consume.WorkerError):
            consume.private_file(path)
        path.chmod(0o600)
        link = Path(self.temp.name) / "link"
        link.symlink_to(path)
        with self.assertRaises(OSError):
            consume.private_file(link)

    def test_loopback_only(self):
        for value in ("https://127.0.0.1:80", "http://localhost:80", "http://example.com:80", "http://127.0.0.1:80/path", "http://u:p@127.0.0.1:80"):
            with self.assertRaises(consume.WorkerError):
                consume.localhost_url(value)

    def test_existing_lock_blocks_a_second_command(self):
        import fcntl
        token = Path(self.temp.name) / "token"
        token.write_text("x" * 32)
        token.chmod(0o600)
        lock_path = Path(self.temp.name) / "session.lock"
        with os.fdopen(consume.private_file(lock_path, os.O_CREAT | os.O_RDWR), "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            environment = {"SUPPORT_STATE_DIR": self.temp.name, "SUPPORT_TOKEN_FILE": str(token), "SUPPORT_WORKER_URL": "http://127.0.0.1:18081"}
            with patch.dict("os.environ", environment), patch("sys.argv", ["consume.py", "claim"]), patch("consume.WorkerAPI.post", side_effect=AssertionError("no network")), patch("sys.stderr"):
                self.assertEqual(consume.main(), 1)

    def test_domain_registry_matches(self):
        domain = Path(__file__).resolve().parents[2] / "member/domain/src/main/kotlin/com/kgd/member/domain/support/SupportRequest.kt"
        for name in ("SERVICES", "PAGES", "GAME_PAGES"):
            declaration = re.search(r"val " + name + r"\s*=\s*setOf\((.*?)\)", domain.read_text(), re.S).group(1)
            self.assertEqual(set(re.findall(r'"([^"]+)"', declaration)), set(consume.TARGETS[name.lower()]))


if __name__ == "__main__":
    unittest.main()
