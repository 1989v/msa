import importlib.util
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

spec = importlib.util.spec_from_file_location("egress_guard", Path(__file__).with_name("egress-guard.py"))
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)

FREE = 10 * 10**12


def month_of_attack(start, used=0):
    """월말까지 노드가 낼 수 있는 최대 속도로 뽑아 갈 때 그달에 나간 양. 속도는 1분 전에 정한 것을 쓴다."""
    now, counter = start, used
    state = guard.add_usage(None, counter, "boot", now)
    end = guard.month_end(start)
    while now < end:
        rate = guard.limit(state["used"], now) or guard.LINK
        counter += rate * 60 // 8
        now += timedelta(minutes=1)
        if now < end:
            state = guard.add_usage(state, counter, "boot", now)
    return counter


class EgressGuardTest(unittest.TestCase):
    def test_한_달_내내_최대_속도로_뽑아_가도_무료_구간을_넘지_않는다(self):
        for start in (datetime(2026, 12, 1, tzinfo=timezone.utc), datetime(2027, 2, 1, tzinfo=timezone.utc),
                      datetime(2026, 12, 27, 11, tzinfo=timezone.utc)):
            self.assertLess(month_of_attack(start), FREE, start)
        # 이미 상한까지 쓴 달에 남은 기간 내내 공격받아도 넘지 않는다
        self.assertLess(month_of_attack(datetime(2026, 12, 2, tzinfo=timezone.utc), used=guard.CAP), FREE)

    def test_묶인_뒤_계속_뽑아_가도_월말까지_속도가_떨어지지_않는다(self):
        start = datetime(2026, 12, 5, tzinfo=timezone.utc)
        first = guard.limit(2 * 10**12, start)
        later = guard.limit(2 * 10**12 + first * 20 * 86400 // 8, start + timedelta(days=20))
        self.assertAlmostEqual(later / first, 1, places=3)

    def test_사용량을_모르는_채_한_달을_보내도_넘지_않는다(self):
        self.assertLessEqual(guard.UNKNOWN / 8 * 31 * 86400, guard.CAP)

    def test_평소_사용량은_묶지_않는다(self):
        self.assertIsNone(guard.limit(92 * 10**9, datetime(2026, 12, 27, tzinfo=timezone.utc)))

    def test_다시_켜진_뒤에도_그달_사용량을_이어서_센다(self):
        now = datetime(2026, 12, 10, tzinfo=timezone.utc)
        state = {"month": "2026-12", "used": 500, "counter": 400, "boot": "a"}
        self.assertEqual(guard.add_usage(state, 30, "b", now)["used"], 530)
        self.assertEqual(guard.add_usage(state, 450, "b", now)["used"], 950)
        self.assertEqual(guard.add_usage(state, 450, "a", now)["used"], 550)

    def test_달이_바뀌면_새로_센다(self):
        state = {"month": "2026-12", "used": 7 * 10**12, "counter": 400, "boot": "a"}
        self.assertEqual(guard.add_usage(state, 450, "a", datetime(2027, 1, 1, tzinfo=timezone.utc))["used"], 50)


if __name__ == "__main__":
    unittest.main()
