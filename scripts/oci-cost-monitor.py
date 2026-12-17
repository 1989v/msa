#!/usr/bin/env python3
import argparse
import calendar
import configparser
import datetime as D
import json
import math
import os
import shutil
import subprocess
import tempfile
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

U = D.UTC
SKUS = [
    ("Standard - A1", "OCPU Per Hour", 3000, "cpu"),
    ("Standard - A1 - Memory", "Gigabyte Per Hour", 18000, "memory"),
    ("Outbound Data Transfer Zone 2", "GB Months", 10240, "outbound"),
    ("Container Image Storage", "GB Months", 10, "storage"),
    ("Object Storage - Storage", "GB Months", 10, "storage"),
]


def stamp(s):
    if not isinstance(s, str):
        raise TypeError("timestamp must be text")
    t = D.datetime.fromisoformat(s)
    if t.tzinfo is None:
        raise ValueError("timezone")
    return t.astimezone(U)


def number(v):
    if isinstance(v, bool) or v is None:
        raise ValueError("number")
    n = float(v)
    if not math.isfinite(n) or n < 0:
        raise ValueError("quantity")
    return n


def fetch(kind, now):
    c = configparser.ConfigParser(interpolation=None)
    c.read(os.path.expanduser(os.environ.get("OCI_CLI_CONFIG_FILE", "~/.oci/config")))
    start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    end = now.replace(hour=0, minute=0, second=0, microsecond=0) + D.timedelta(days=1)
    cmd = [
        "oci",
        "usage-api",
        "usage-summary",
        "request-summarized-usages",
        "--profile",
        "DEFAULT",
        "--tenant-id",
        c.get("DEFAULT", "tenancy"),
        "--time-usage-started",
        start.isoformat(),
        "--time-usage-ended",
        end.isoformat(),
        "--granularity",
        "DAILY",
        "--query-type",
        kind,
        "--group-by",
        '["service","skuName","unit"]',
        "--limit",
        "1000",
    ]
    p = subprocess.run(cmd, check=False, capture_output=True, text=True, timeout=180)
    if p.returncode:
        raise ValueError("OCI request failed")
    return json.loads(p.stdout)


def level(x):
    return max([0] + [v for v in (80, 90, 95) if x >= v])


def analyze(data, now):
    today = now.date()
    days = calendar.monthrange(today.year, today.month)[1]
    month = today.isoformat()[:7]
    report = {
        "month": month,
        "incomplete": [],
        "metrics": {},
        "charges": {},
        "nonzero_cost_rows": False,
        "expected_A1_percent": {
            "cpu": 4 * 24 * days / 3000 * 100,
            "memory": 24 * 24 * days / 18000 * 100,
        },
    }
    errors = report["incomplete"]
    usage = defaultdict(lambda: defaultdict(float))
    dates = {}
    money = defaultdict(Decimal)
    for kind in ("USAGE", "COST"):
        doc = data[kind]
        body = doc["data"]
        rows = body["items"]
        if (
            not isinstance(rows, list)
            or not rows
            or len(rows) >= 1000
            or any(
                x.get(k) for x in (doc, body) for k in ("opc-next-page", "next-page")
            )
        ):
            raise ValueError("missing/truncated")
        dates[kind] = set()
        for r in rows:
            t = stamp(r["time-usage-started"])
            day = t.date()
            if (
                day.strftime("%Y-%m") != month
                or day > today
                or (t.hour, t.minute, t.second) != (0, 0, 0)
            ):
                raise ValueError("date")
            if not r.get("service") or not r.get("sku-name") or not r.get("unit"):
                raise ValueError("dimensions")
            if any(r["sku-name"] == n and r["unit"] != u for n, u, _, _ in SKUS):
                errors.append("known-sku-unit")
            dates[kind].add(day)
            if kind == "COST":
                value = r["computed-amount"]
                amount = Decimal(str(value))
                currency = r["currency"]
                if (
                    isinstance(value, bool)
                    or not amount.is_finite()
                    or not isinstance(currency, str)
                    or len(currency) != 3
                    or not currency.isalpha()
                ):
                    raise ValueError("cost")
                money[currency] += amount
                report["nonzero_cost_rows"] |= amount != 0
            else:
                usage[r["sku-name"], r["unit"]][day] += number(r["computed-quantity"])
    report["charges"] = {k: format(v.normalize(), "f") for k, v in money.items()}
    completed = {d for d in dates["USAGE"] if d < today}
    if not completed or not completed.issubset(dates["COST"]):
        errors.append("cost/usage-coverage")
    for key, reported_days in dates.items():
        complete = [d for d in reported_days if d < today]
        report[key + "_latest"] = max(complete).isoformat() if complete else None
        if not complete or (today - max(complete)).days > 2:
            errors.append(key + "-lag")
    groups = defaultdict(list)
    for name, unit, limit, key in SKUS:
        if any(n == name and u != unit for n, u in usage):
            errors.append(key + "-unit")
        groups[key].append((usage[name, unit], limit))
    for key, items in groups.items():
        latest = [
            max((d for d in values if d < today), default=None) for values, _ in items
        ]
        if None in latest:
            errors.append(key + "-missing")
            continue
        cutoff = min(latest)
        need = {D.date(today.year, today.month, d) for d in range(1, cutoff.day + 1)}
        if (today - cutoff).days > 2 or any(not need.issubset(v) for v, _ in items):
            errors.append(key + "-coverage")
        daily = {d: sum(v.get(d, 0) for v, _ in items) for d in need}
        actual = sum(sum(v.values()) for v, _ in items)
        observed = sum(daily.values())
        # Preserve spikes already observed after the last common complete day.
        # Project each storage component separately when their reporting lags differ.
        forecast = observed
        for values, _ in items:
            rate = max(
                sum(values.get(d, 0) for d in need) / cutoff.day,
                *(
                    sum(
                        values.get(d, 0)
                        for d in need
                        if d > cutoff - D.timedelta(days=w)
                    )
                    / min(w, cutoff.day)
                    for w in (3, 7)
                ),
            )
            forecast += sum(
                max(rate, values.get(D.date(today.year, today.month, day), 0))
                for day in range(cutoff.day + 1, days + 1)
            )
        forecast = max(actual, forecast)
        limit = items[0][1]
        report["metrics"][key] = {
            "actual": actual,
            "complete_actual": observed,
            "forecast": forecast,
            "current_day": sum(v.get(today, 0) for v, _ in items),
            "cutoff": cutoff.isoformat(),
            "coverage_days": len(need),
            "actual_level": level(actual / limit * 100),
            "forecast_level": level(forecast / limit * 100),
            "exceeds": forecast > limit,
        }
    return report


def record(report, path):
    current = {
        "month": report["month"],
        "incomplete": sorted(set(report["incomplete"])),
        "cost": report["nonzero_cost_rows"],
        "levels": {
            k: [v["actual_level"], v["forecast_level"], v["exceeds"]]
            for k, v in report["metrics"].items()
        },
    }
    if path.is_symlink() or path.parent.is_symlink():
        raise ValueError("state path")
    previous = json.loads(path.read_text()) if path.exists() else None
    if previous is not None and (
        not isinstance(previous, dict) or set(previous) != set(current)
    ):
        raise ValueError("state schema")
    if current == previous:
        return False
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        json.dump(current, f)
        temporary = Path(f.name)
    os.replace(temporary, path)
    return True


def notification_text(report):
    errors = report["incomplete"]
    if errors:
        if any("state" in e for e in errors):
            return (
                "OCI 알림 기록을 남기지 못했어요",
                "상태 파일의 경로와 접근 권한을 확인하세요. 점검 결과는 로컬 로그에서 확인할 수 있어요.",
            )
        if any("notification" in e for e in errors):
            return (
                "OCI 알림을 보내지 못했어요",
                "로컬 로그와 설정한 알림 실행 파일을 확인하세요.",
            )
        return (
            "OCI 점검을 끝내지 못했어요",
            "사용량·비용 자료가 완전하지 않아요. 로컬 로그와 OCI 사용량 내역을 확인하세요.",
        )
    if report["nonzero_cost_rows"]:
        amounts = ", ".join(
            f"{currency} {amount}"
            for currency, amount in sorted(report["charges"].items())
        )
        return (
            "OCI 비용 내역을 확인하세요",
            f"이번 달 집계액은 {amounts}입니다. OCI 청구 내역에서 발생 서비스를 확인하세요.",
        )
    limits = {key: limit for _, _, limit, key in SKUS}
    labels = {
        "cpu": "A1 CPU",
        "memory": "A1 메모리",
        "outbound": "외부 전송량",
        "storage": "이미지·객체 저장 공간",
    }
    candidates = []
    for key, value in report["metrics"].items():
        actual = value["actual"] / limits[key] * 100
        forecast = value["forecast"] / limits[key] * 100
        if max(actual, forecast) < 80:
            continue
        expected = (
            key in report["expected_A1_percent"]
            and max(actual, forecast) <= report["expected_A1_percent"][key] + 1e-8
        )
        candidates.append(
            (
                not expected,
                value["exceeds"],
                max(actual, forecast),
                key,
                actual,
                forecast,
            )
        )
    if candidates:
        unexpected, _, _, key, actual, forecast = max(candidates)
        detail = f"{labels[key]} 사용량은 현재 {actual:.1f}%, 월말 예상치는 {forecast:.1f}%입니다."
        if not unexpected:
            return (
                "OCI 사용량을 확인했어요",
                detail
                + " 현재 A1 설정에서 예상한 범위예요. 증설 전에 남은 한도를 확인하세요.",
            )
        return (
            "OCI 사용량을 확인하세요",
            detail + " 추가 사용 전에 OCI에서 남은 한도를 확인하세요.",
        )
    return (
        "OCI 점검을 마쳤어요",
        "현재 확인된 비용과 사용량에 경고가 없어요. 자세한 결과는 로컬 로그에서 확인하세요.",
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=Path)
    p.add_argument("--now")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument(
        "--state",
        type=Path,
        default=Path.home() / "Library/Application Support/oci-cost-monitor/state.json",
    )
    p.add_argument("--notify", action="store_true")
    p.add_argument("--notifier-path", type=Path)
    a = p.parse_args()
    os.umask(0o077)
    now = stamp(a.now) if a.now else D.datetime.now(U)
    try:
        report = analyze(
            json.loads(a.input.read_text())
            if a.input
            else {k: fetch(k, now) for k in ("USAGE", "COST")},
            now,
        )
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        ArithmeticError,
        configparser.Error,
        subprocess.SubprocessError,
    ):
        report = {
            "month": now.strftime("%Y-%m"),
            "incomplete": ["input-or-OCI-failure"],
            "metrics": {},
            "charges": {},
            "nonzero_cost_rows": False,
        }
    if not a.dry_run:
        try:
            notifier = None
            if a.notify:
                notifier = a.notifier_path or Path(
                    shutil.which("terminal-notifier") or "."
                )
                if not (
                    notifier.is_absolute()
                    and notifier.is_file()
                    and os.access(notifier, os.X_OK)
                    and not notifier.stat().st_mode & 0o022
                ):
                    report["incomplete"].append("notification-unavailable")
                    notifier = None
            if record(report, a.state):
                title, message = notification_text(report)
                print(title, message)
                if notifier:
                    try:
                        subprocess.run(
                            [
                                str(notifier),
                                "-title",
                                title,
                                "-message",
                                message,
                                "-group",
                                "local.oci-cost-monitor",
                            ],
                            check=True,
                            timeout=15,
                            capture_output=True,
                        )
                    except (OSError, subprocess.SubprocessError):
                        report["incomplete"].append("notification-failure")
                        record(report, a.state)
        except (OSError, ValueError, TypeError):
            report["incomplete"].append("state-failure")
            print(*notification_text(report))
    print(json.dumps(report, sort_keys=True))
    return int(bool(report["incomplete"]))


if __name__ == "__main__":
    raise SystemExit(main())
