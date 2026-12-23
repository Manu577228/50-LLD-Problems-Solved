"""Tests for 01.DesignARateLimiter.py. Run: python test_01_rate_limiter.py"""

import importlib.util
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

# The file name starts with a number and contains a dot, so load it by path
_path = Path(__file__).with_name("01.DesignARateLimiter.py")
_spec = importlib.util.spec_from_file_location("rate_limiter", _path)
rl_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rl_module)

RateLimiter = rl_module.RateLimiter


class FakeClock:
    """Deterministic replacement for time.monotonic()."""

    def __init__(self, start=1000.0):
        self.now = start

    def __call__(self):
        return self.now


class RateLimiterTests(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        patcher = mock.patch.object(
            rl_module, "time", SimpleNamespace(monotonic=self.clock)
        )
        patcher.start()
        self.addCleanup(patcher.stop)
        self.limiter = RateLimiter(default_max_requests=3, default_window_seconds=60)

    def test_allows_up_to_limit_then_blocks(self):
        results = [self.limiter.allow_request("user:1") for _ in range(4)]
        self.assertEqual(results, [True, True, True, False])

    def test_slot_frees_after_window_passes(self):
        for _ in range(3):
            self.assertTrue(self.limiter.allow_request("user:1"))
        self.assertFalse(self.limiter.allow_request("user:1"))

        self.clock.now += 61
        self.assertTrue(self.limiter.allow_request("user:1"))

    def test_limits_are_per_key(self):
        for _ in range(3):
            self.assertTrue(self.limiter.allow_request("user:a"))
        self.assertFalse(self.limiter.allow_request("user:a"))

        # A different key must not inherit the exhausted window.
        self.assertTrue(self.limiter.allow_request("user:b"))

    def test_set_limit_overrides_default_for_key(self):
        self.limiter.set_limit("vip", max_requests=1, window_seconds=60)
        self.assertTrue(self.limiter.allow_request("vip"))
        self.assertFalse(self.limiter.allow_request("vip"))
        # Default limit still applies to other keys.
        for _ in range(3):
            self.assertTrue(self.limiter.allow_request("user:2"))

    def test_rejected_request_does_not_consume_a_slot(self):
        for _ in range(3):
            self.limiter.allow_request("user:1")
        self.assertFalse(self.limiter.allow_request("user:1"))
        count, _ = self.limiter.get_usage("user:1")
        self.assertEqual(count, 3)

    def test_get_usage_reports_count_and_ttl(self):
        self.limiter.allow_request("user:1")
        self.limiter.allow_request("user:1")

        count, ttl = self.limiter.get_usage("user:1")
        self.assertEqual(count, 2)
        self.assertAlmostEqual(ttl, 60.0, delta=0.001)

        self.clock.now += 30
        count, ttl = self.limiter.get_usage("user:1")
        self.assertEqual(count, 2)
        self.assertAlmostEqual(ttl, 30.0, delta=0.001)

    def test_get_usage_is_zero_after_full_window(self):
        self.limiter.allow_request("user:1")
        self.limiter.allow_request("user:1")
        self.clock.now += 61

        count, ttl = self.limiter.get_usage("user:1")
        self.assertEqual(count, 0)
        self.assertEqual(ttl, 0.0)

    def test_concurrent_requests_cannot_exceed_limit(self):
        limiter = RateLimiter(default_max_requests=20, default_window_seconds=60)
        total = 100
        barrier = threading.Barrier(total)
        results = []
        results_lock = threading.Lock()

        def worker():
            barrier.wait(timeout=5)
            allowed = limiter.allow_request("shared")
            with results_lock:
                results.append(allowed)

        threads = [threading.Thread(target=worker) for _ in range(total)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=10)

        self.assertEqual(len(results), total)
        self.assertEqual(sum(results), 20)
        self.assertEqual(results.count(False), 80)


if __name__ == "__main__":
    unittest.main()