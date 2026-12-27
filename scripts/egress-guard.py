#!/usr/bin/env python3
"""바깥으로 나가는 전송량을 OCI 월 무료 구간 안에 묶는다.

OCI 는 나가는 전송량이 월 10TB 를 넘으면 요금을 매긴다. 1분마다 네트워크 카드가 센 값을 이번 달 사용량에 더하고,
FREE_FLOW 를 넘으면 「남은 양 ÷ 이번 달 남은 시간」 속도로 묶는다. 그 속도로 월말까지 계속 내보내도 CAP 을 넘지 못한다.
사이트를 끄지는 않는다. 사용량을 알 수 없으면 월초부터 계속 내보내도 CAP 안에 드는 속도로 묶는다.
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

DEV = "enp0s6"
COUNTER = f"/sys/class/net/{DEV}/statistics/tx_bytes"
BOOT_ID = "/proc/sys/kernel/random/boot_id"
STATE = "/var/lib/egress-guard/state.json"

TB = 10**12
CAP = 8 * TB            # 한 달에 내보낼 최대량. 무료 10TB 와의 차이는 FLOOR 와 1분 사이에 새는 양의 몫이다
FREE_FLOW = 1 * TB      # 여기까지는 묶지 않는다
LINK = 4 * 10**9        # 노드 네트워크 상한(bit/s)
FLOOR = 2 * 10**6       # CAP 에 닿아도 남기는 속도(bit/s) — 서버 접속과 화면이 끊기지 않게 한다
SSH = 10**6             # 묶인 동안에도 서버 접속에 먼저 주는 속도(bit/s)
UNKNOWN = CAP * 8 // (31 * 86400)


def month_end(now):
    return datetime(now.year + now.month // 12, now.month % 12 + 1, 1, tzinfo=timezone.utc)


def limit(used, now):
    """이번 달 남은 시간 동안 허용하는 속도(bit/s). None 이면 묶지 않는다."""
    if used < FREE_FLOW:
        return None
    rate = int((CAP - used) * 8 / max((month_end(now) - now).total_seconds(), 60))
    return None if rate >= LINK else max(FLOOR, rate)


def add_usage(state, counter, boot, now):
    """이번 달 사용량에 직전 확인 이후 나간 양을 더한다."""
    month = now.strftime("%Y-%m")
    if state is None:
        # 첫 실행은 이번 달 몫을 모른다. 켜진 뒤 나간 양 전부를 이번 달로 친다
        return {"month": month, "used": counter, "counter": counter, "boot": boot}
    rebooted = state["boot"] != boot or counter < state["counter"]
    sent = counter if rebooted else counter - state["counter"]
    used = sent + (state["used"] if state["month"] == month else 0)
    return {"month": month, "used": used, "counter": counter, "boot": boot}


def tc(*args):
    return subprocess.run(["tc", *args], check=True, capture_output=True, text=True).stdout


def apply(rate):
    shaped = "qdisc htb 1: root" in tc("qdisc", "show", "dev", DEV)
    if rate is None:
        if shaped:
            tc("qdisc", "del", "dev", DEV, "root")
        return
    if not shaped:
        tc("qdisc", "replace", "dev", DEV, "root", "handle", "1:", "htb", "default", "20")
    whole = f"{rate}bit"
    tc("class", "replace", "dev", DEV, "parent", "1:", "classid", "1:1", "htb", "rate", whole, "ceil", whole)
    tc("class", "replace", "dev", DEV, "parent", "1:1", "classid", "1:10", "htb",
       "rate", f"{SSH}bit", "ceil", whole, "prio", "0")
    tc("class", "replace", "dev", DEV, "parent", "1:1", "classid", "1:20", "htb",
       "rate", f"{rate - SSH}bit", "ceil", whole, "prio", "1")
    if not shaped:
        # 연결마다 고르게 나눠, 한쪽이 많이 받아 가도 다른 방문자가 굶지 않게 한다
        tc("qdisc", "replace", "dev", DEV, "parent", "1:20", "fq_codel")
        tc("filter", "add", "dev", DEV, "parent", "1:", "protocol", "ip", "prio", "1",
           "u32", "match", "ip", "sport", "22", "0xffff", "flowid", "1:10")


def read(path):
    with open(path) as f:
        return f.read()


def run():
    now = datetime.now(timezone.utc)
    state = json.loads(read(STATE)) if os.path.exists(STATE) else None
    state = add_usage(state, int(read(COUNTER)), read(BOOT_ID).strip(), now)
    rate = limit(state["used"], now)
    apply(rate)
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE + ".tmp", "w") as f:
        json.dump(state, f)
    os.replace(STATE + ".tmp", STATE)
    speed = "제한 없음" if rate is None else f"{rate / 1e6:.1f}Mbps 로 제한"
    print(f"egress-guard: {state['month']} {state['used'] / 1e9:.1f}GB 나감 · {speed}")


if __name__ == "__main__":
    try:
        run()
    except Exception as e:
        print(f"egress-guard: 사용량을 알 수 없어 {UNKNOWN / 1e6:.1f}Mbps 로 제한한다 — {e!r}", file=sys.stderr)
        apply(UNKNOWN)
        sys.exit(1)
