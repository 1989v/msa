#!/usr/bin/env python3
import argparse
import os
import plistlib
import subprocess
import sys
import tempfile
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument("action", choices=["install", "uninstall"])
p.add_argument("--dry-run", action="store_true")
p.add_argument("--confirm", action="store_true")
p.add_argument("--notify", action="store_true")
p.add_argument("--notifier-path", type=Path)
a = p.parse_args()
label = "local.oci-cost-monitor"
base = Path.home() / "Library/Application Support/oci-cost-monitor"
plist = Path.home() / "Library/LaunchAgents" / f"{label}.plist"
source = Path(__file__).with_name("oci-cost-monitor.py").resolve()
domain = f"gui/{os.getuid()}"
target = base / "monitor.py"
if a.notifier_path and (
    not a.notify
    or not a.notifier_path.is_absolute()
    or not a.notifier_path.is_file()
    or not os.access(a.notifier_path, os.X_OK)
    or a.notifier_path.stat().st_mode & 0o022
):
    p.error("provide a secure absolute notifier executable path with --notify")
job = {
    "Label": label,
    "ProgramArguments": [sys.executable, str(target)]
    + (["--notify"] if a.notify else [])
    + (
        ["--notifier-path", str(a.notifier_path)]
        if a.notify and a.notifier_path
        else []
    ),
    "EnvironmentVariables": {"PATH": "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"},
    "StartCalendarInterval": {"Hour": 9, "Minute": 15},
    "RunAtLoad": True,
    "StandardOutPath": str(base / "monitor.log"),
    "StandardErrorPath": str(base / "error.log"),
}
print(a.action, str(plist), "private local logs/state; no credential copies")
if a.dry_run:
    raise SystemExit(0)
if not a.confirm:
    p.error("explicit --confirm required")
if base.is_symlink() or plist.is_symlink() or target.is_symlink():
    raise SystemExit("unsafe symlink")
if base.exists() and base.stat().st_uid != os.getuid():
    raise SystemExit("unsafe base")
if a.action == "uninstall":
    subprocess.run(
        ["launchctl", "bootout", domain, str(plist)], check=False, capture_output=True
    )
    plist.unlink(missing_ok=True)
    target.unlink(missing_ok=True)
    raise SystemExit(0)
if source.stat().st_uid != os.getuid() or source.stat().st_mode & 0o022:
    raise SystemExit("source ownership/permissions unsafe")
os.umask(0o077)
base.mkdir(parents=True, exist_ok=True, mode=0o700)
base.chmod(0o700)
plist.parent.mkdir(parents=True, exist_ok=True)
for dest, payload in ((target, source.read_bytes()), (plist, plistlib.dumps(job))):
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as f:
        f.write(payload)
    os.replace(f.name, dest)
subprocess.run(
    ["launchctl", "bootstrap", domain, str(plist)], check=True, capture_output=True
)
