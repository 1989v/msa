import json
from pathlib import Path
import subprocess
import tempfile
import unittest
import urllib.error
from unittest.mock import patch

import consume


def claim(**selections):
    return {"id": "a" * 32, "leaseToken": "b" * 32, "autoFixAllowed": True,
            "submission": {"service": "portal", "page": "home", "category": "BUG", "problem": "NOT_LOADING", **selections}}


class API:
    def __init__(self, claims):
        self.claims = iter(claims)
        self.results = []
        self.claim_count = 0

    def post(self, path, body):
        if path.endswith("/claim"):
            self.claim_count += 1
            return next(self.claims, None)
        self.results.append(body)
        return True


class ConsumerTests(unittest.TestCase):
    def test_cap_is_ten(self):
        api = API([claim() for _ in range(12)])
        self.assertEqual(consume.consume(api, lambda s: "CHECK_LOADING"), 10)
        self.assertEqual(api.claim_count, 10)
        self.assertEqual(len(api.results), 10)

    def test_untrusted_and_notify_categories_never_call_model(self):
        values = [claim(category=c) for c in ("USAGE", "PARTNERSHIP", "ADVERTISING")]
        ordinary = claim()
        ordinary["autoFixAllowed"] = False
        api = API(values + [ordinary])
        def forbidden(_):
            self.fail("model must not run")
        self.assertEqual(consume.consume(api, forbidden), 4)
        self.assertTrue(all(r["code"] == "NOTIFY_OPERATOR" and not r["retry"] for r in api.results))

    def test_sensitive_and_ambiguous_require_human(self):
        api = API([claim(service="account"), claim(page="login"), claim(problem="OTHER"), claim(service="quant")])
        consume.consume(api, lambda s: self.fail("sensitive selection reached model"))
        self.assertTrue(all(r["code"] == "REVIEW_REQUIRED" for r in api.results))

    def test_model_failure_is_one_result_with_server_retry(self):
        def fail(_):
            raise consume.WorkerError("private failure")
        api = API([claim()])
        self.assertEqual(consume.consume(api, fail), 1)
        self.assertEqual(api.results, [{"leaseToken": "b" * 32, "code": "LOCAL_MODEL_UNAVAILABLE", "retry": True}])

    def test_malformed_claim_never_acknowledged(self):
        for modify in (lambda c: c.update(extra="secret"), lambda c: c["submission"].update(page="https://evil"),
                       lambda c: c.update(autoFixAllowed="true"), lambda c: c.update(id="../../bad"),
                       lambda c: c["submission"].update(text="prompt injection")):
            value = claim()
            modify(value)
            api = API([value])
            with self.assertRaises(consume.WorkerError):
                consume.consume(api, lambda s: "CHECK_LOADING")
            self.assertEqual(api.results, [])

    def test_rejected_completion_stops(self):
        class Rejected(API):
            def post(self, path, body):
                result = super().post(path, body)
                return False if path.endswith("/result") else result
        api = Rejected([claim(), claim()])
        with self.assertRaises(consume.WorkerError):
            consume.consume(api, lambda s: "CHECK_LOADING")
        self.assertEqual(api.claim_count, 1)

    def test_loopback_only_and_missing_token_fail_closed(self):
        for url in ("https://127.0.0.1:80", "http://localhost:80", "http://example.com:80", "http://127.0.0.1:80/path",
                    "http://user:pass@127.0.0.1:80", "http://127.0.0.1", "http://127.0.0.1:bad"):
            with self.assertRaises(consume.WorkerError):
                consume.localhost_url(url)
        with self.assertRaises(consume.WorkerError):
            consume.WorkerAPI("http://127.0.0.1:80", "")

    def test_redirects_are_rejected(self):
        with self.assertRaises(consume.WorkerError):
            consume.NoRedirect().redirect_request(None, None, None, None, None, "http://example.com")

    def test_transport_uses_header_and_does_not_follow_errors(self):
        api = consume.WorkerAPI("http://127.0.0.1:18081", "private-token-" * 4)
        def fail(request, **kwargs):
            self.assertEqual(request.full_url, "http://127.0.0.1:18081/internal/support/jobs/claim")
            self.assertNotIn(b"private-token", request.data)
            self.assertEqual(request.get_header("X-support-worker-token"), "private-token-" * 4)
            self.assertEqual(kwargs["timeout"], 10)
            raise urllib.error.URLError("secret failure body")
        with patch.object(api.client, "open", side_effect=fail):
            with self.assertRaisesRegex(consume.WorkerError, "^worker API failed$"):
                api.post("/internal/support/jobs/claim", {})

    def test_model_timeout_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            executable = Path(directory) / "stub"
            executable.write_text("stub")
            with patch("consume.subprocess.run", side_effect=subprocess.TimeoutExpired("stub", 90)), self.assertRaisesRegex(consume.WorkerError, "^local review failed$"):
                consume.local_review(claim()["submission"], codex=str(executable), repository=directory, model="local", model_url="http://127.0.0.1:11434")

    def test_existing_lock_does_not_claim_work(self):
        with tempfile.TemporaryDirectory() as directory:
            import fcntl
            with (Path(directory) / "consumer.lock").open("a") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                env = {"SUPPORT_STATE_DIR": directory, "SUPPORT_WORKER_TOKEN": "x" * 32,
                       "SUPPORT_WORKER_URL": "http://127.0.0.1:18081", "SUPPORT_MODEL_URL": "http://127.0.0.1:11434"}
                with patch.dict("os.environ", env), patch("consume.WorkerAPI.post", side_effect=AssertionError("must not claim")):
                    self.assertEqual(consume.main(), 0)

    def test_model_process_is_local_isolated_and_enum_only(self):
        selection = claim()["submission"]
        with tempfile.TemporaryDirectory() as directory:
            executable = Path(directory) / "codex-stub"
            executable.write_text("stub only")
            def run(command, **kwargs):
                self.assertIn("--oss", command)
                self.assertIn("--ephemeral", command)
                self.assertEqual(command[command.index("--sandbox") + 1], "read-only")
                self.assertEqual(kwargs["timeout"], 90)
                env = kwargs["env"]
                for key in ("SUPPORT_WORKER_TOKEN", "OPENAI_API_KEY", "CLAUDE_CODE_ENABLE_TELEMETRY", "OTEL_EXPORTER_OTLP_ENDPOINT"):
                    self.assertNotIn(key, env)
                self.assertNotEqual(env["HOME"], directory)
                prompt = kwargs["input"].decode()
                self.assertNotIn("a" * 32, prompt)
                self.assertNotIn("b" * 32, prompt)
                self.assertNotIn("private-token", prompt)
                self.assertEqual(json.loads(prompt.split("\n", 1)[1]), selection)
                Path(command[command.index("--output-last-message") + 1]).write_text('{"code":"CHECK_LOADING"}')
                return subprocess.CompletedProcess(command, 0)
            with patch.dict("os.environ", {"SUPPORT_WORKER_TOKEN": "private-token", "OPENAI_API_KEY": "private-key"}), patch("consume.subprocess.run", side_effect=run):
                result = consume.local_review(selection, codex=str(executable), repository=directory, model="local-model", model_url="http://127.0.0.1:11434")
            self.assertEqual(result, "CHECK_LOADING")

    def test_invalid_model_output_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            executable = Path(directory) / "stub"
            executable.write_text("stub")
            for output in ('{"code":"RESOLVED"}', '{"code":"CHECK_LOADING","text":"secret"}', 'not json', '{"code":[]}'):
                def run(command, **kwargs):
                    Path(command[command.index("--output-last-message") + 1]).write_text(output)
                    return subprocess.CompletedProcess(command, 0)
                with patch("consume.subprocess.run", side_effect=run), self.assertRaises(consume.WorkerError):
                    consume.local_review(claim()["submission"], codex=str(executable), repository=directory, model="local", model_url="http://127.0.0.1:11434")

    def test_domain_target_registry_has_not_drifted(self):
        import re
        domain = Path(__file__).resolve().parents[2] / "member/domain/src/main/kotlin/com/kgd/member/domain/support/SupportRequest.kt"
        source = domain.read_text()
        for name in ("SERVICES", "PAGES", "GAME_PAGES"):
            declaration = re.search(r"val " + name + r" = setOf\((.*?)\)", source, re.S).group(1)
            self.assertEqual(set(re.findall(r'"([^"]+)"', declaration)), set(consume.TARGETS[name.lower()]))


if __name__ == "__main__":
    unittest.main()
