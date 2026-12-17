import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

s = importlib.util.spec_from_file_location(
    "monitor", Path(__file__).with_name("oci-cost-monitor.py")
)
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)


class Monitor(unittest.TestCase):
    def fixture(self):
        rows = [
            {
                "service": "test",
                "sku-name": n,
                "unit": u,
                "computed-quantity": {
                    "cpu": 96,
                    "memory": 576,
                    "outbound": 1,
                    "storage": 0.01,
                }[k],
                "computed-amount": 0,
                "currency": "SGD",
                "time-usage-started": f"2026-12-{d:02}T00:00:00Z",
            }
            for n, u, _, k in m.SKUS
            for d in range(1, 17)
        ]
        return {
            k: {"data": {"items": [dict(r) for r in rows]}} for k in ("USAGE", "COST")
        }

    def test_forecast(self):
        r = m.analyze(self.fixture(), m.stamp("2026-12-17T13:00:00Z"))
        self.assertFalse(r["incomplete"])
        self.assertEqual(r["metrics"]["cpu"]["forecast"], 2976)
        self.assertAlmostEqual(r["metrics"]["storage"]["forecast"], 0.62)

    def test_notification_precedence_and_cost_recovery(self):
        r = m.analyze(self.fixture(), m.stamp("2026-12-17T13:00:00Z"))
        r["metrics"]["storage"].update(forecast=9.7, forecast_level=95)
        title, body = m.notification_text(r)
        self.assertIn("저장 공간", body)
        r["charges"] = {"USD": "0.01"}
        r["nonzero_cost_rows"] = True
        title, body = m.notification_text(r)
        self.assertIn("비용 내역", title)
        self.assertIn("USD", body)
        self.assertIn("0.01", body)
        r["incomplete"] = ["USAGE-lag"]
        title, body = m.notification_text(r)
        self.assertIn("끝내지", title)
        r["incomplete"] = []
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "state"
            self.assertTrue(m.record(r, path))
            r["charges"]["USD"] = "0.02"
            self.assertFalse(m.record(r, path))
            r["charges"]["USD"] = "0"
            r["nonzero_cost_rows"] = False
            self.assertTrue(m.record(r, path))
            self.assertFalse(m.record(r, path))

    def test_recent(self):
        f = self.fixture()
        for r in f["USAGE"]["data"]["items"]:
            if (
                r["sku-name"] == "Standard - A1"
                and int(r["time-usage-started"][8:10]) >= 14
            ):
                r["computed-quantity"] = 120
        self.assertEqual(
            m.analyze(f, m.stamp("2026-12-17T13:00:00Z"))["metrics"]["cpu"]["forecast"],
            3408,
        )

    def test_bad(self):
        for value in (None, "NaN", -1, True):
            f = self.fixture()
            f["USAGE"]["data"]["items"][0]["computed-quantity"] = value
            with self.assertRaises(ValueError):
                m.analyze(f, m.stamp("2026-12-17T13:00:00Z"))

    def test_charge_and_dedup(self):
        f = self.fixture()
        f["COST"]["data"]["items"][0]["computed-amount"] = 0.01
        r = m.analyze(f, m.stamp("2026-12-17T13:00:00Z"))
        self.assertTrue(r["nonzero_cost_rows"])
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "state"
            self.assertTrue(m.record(r, p))
            self.assertFalse(m.record(r, p))
            r["month"] = "2027-01"
            self.assertTrue(m.record(r, p))

    def complete(self, days, month="2026-12"):
        f = self.fixture()
        for k in f:
            base = [
                r
                for r in f[k]["data"]["items"]
                if r["time-usage-started"][8:10] == "01"
            ]
            f[k]["data"]["items"] = [
                dict(r, **{"time-usage-started": f"{month}-{d:02}T00:00:00Z"})
                for d in range(1, days + 1)
                for r in base
            ]
        return f

    def test_missing_lag_unit_truncation(self):
        now = m.stamp("2026-12-17T13:00:00Z")
        f = self.fixture()
        f["USAGE"]["data"]["items"] = [
            r
            for r in f["USAGE"]["data"]["items"]
            if not (
                r["sku-name"] == "Standard - A1"
                and r["time-usage-started"][8:10] == "08"
            )
        ]
        self.assertIn("cpu-coverage", m.analyze(f, now)["incomplete"])
        self.assertTrue(m.analyze(self.complete(13), now)["incomplete"])
        f = self.fixture()
        f["USAGE"]["data"]["items"][0]["unit"] = "unknown"
        self.assertTrue(m.analyze(f, now)["incomplete"])
        f = self.fixture()
        f["COST"]["data"]["items"] = (f["COST"]["data"]["items"] * 20)[:1000]
        with self.assertRaises(ValueError):
            m.analyze(f, now)
        with self.assertRaises(KeyError):
            m.analyze({"USAGE": self.fixture()["USAGE"]}, now)

    def test_partial_spike_midmonth(self):
        f = self.fixture()
        row = dict(f["USAGE"]["data"]["items"][0])
        row.update(
            {"time-usage-started": "2026-12-17T00:00:00Z", "computed-quantity": 200}
        )
        f["USAGE"]["data"]["items"].append(row)
        r = m.analyze(f, m.stamp("2026-12-17T13:00:00Z"))
        self.assertEqual(r["metrics"]["cpu"]["forecast"], 3080)
        self.assertTrue(r["metrics"]["cpu"]["exceeds"])

    def test_partial_floor_and_known_cost(self):
        f = self.complete(30)
        r = dict(f["USAGE"]["data"]["items"][0])
        r.update(
            {"time-usage-started": "2026-12-31T00:00:00Z", "computed-quantity": 200}
        )
        f["USAGE"]["data"]["items"].append(r)
        r = dict(
            r,
            **{
                "service": "Unbudgeted service",
                "sku-name": "Other SKU",
                "computed-amount": 0.02,
            },
        )
        f["COST"]["data"]["items"].append(r)
        result = m.analyze(f, m.stamp("2026-12-31T13:00:00Z"))
        self.assertEqual(result["metrics"]["cpu"]["actual"], 3080)
        self.assertGreaterEqual(result["metrics"]["cpu"]["forecast"], 3080)
        self.assertEqual(m.Decimal(result["charges"]["SGD"]), m.Decimal(".02"))
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "state"
            self.assertTrue(m.record(result, p))
            result["charges"]["SGD"] = ".03"
            self.assertFalse(m.record(result, p))

    def test_storage_common_cutoff_and_leap(self):
        f = self.complete(30)
        f["USAGE"]["data"]["items"] = [
            r
            for r in f["USAGE"]["data"]["items"]
            if not (
                r["sku-name"] == "Container Image Storage"
                and r["time-usage-started"][8:10] == "30"
            )
        ]
        r = m.analyze(f, m.stamp("2026-12-31T13:00:00Z"))
        self.assertEqual(r["metrics"]["storage"]["cutoff"], "2026-12-29")
        self.assertAlmostEqual(r["metrics"]["storage"]["forecast"], 0.62)
        r = m.analyze(self.complete(28, "2024-02"), m.stamp("2024-02-29T13:00:00Z"))
        self.assertEqual(r["metrics"]["cpu"]["forecast"], 2784)

    def test_failed_input_dry_run_never_writes(self):
        with tempfile.TemporaryDirectory() as d:
            state = Path(d) / "state"
            p = subprocess.run(
                [
                    sys.executable,
                    m.__file__,
                    "--input",
                    str(Path(d) / "missing"),
                    "--dry-run",
                    "--state",
                    str(state),
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(p.returncode, 0)
            self.assertFalse(state.exists())
            self.assertTrue(json.loads(p.stdout)["incomplete"])


if __name__ == "__main__":
    unittest.main()
