"""Tests for 01.DesignARateLimiter.py. Run: python3 test_01_rate_limiter.py"""

import importlib.util
import threading
import unittest
from pathlib import Path

# The file name starts with a number and contains a dot, so load it by path
_path = Path(__file__).with_name("01.DesignARateLimiter.py")
_spec = importlib.util.spec_from_file_location("rate_limiter", _path)
rl_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rl_module)

RateLimiter = rl_module.RateLimiter


class FakeClock:
    def __init__(self, start: float = 100.0):
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float):
        self.now += seconds


class RateLimiterTests(unittest.TestCase):
    def test_allows_up_to_limit_and_expires_after_window(self):
        clock = FakeClock()
        limiter = RateLimiter(default_max_requests=3, default_window_seconds=10.0, clock=clock)

        self.assertTrue(limiter.allow_request("user:1"))
        clock.advance(2.0)
        self.assertTrue(limiter.allow_request("user:1"))
        clock.advance(2.0)
        self.assertTrue(limiter.allow_request("user:1"))
        self.assertFalse(limiter.allow_request("user:1"))

        # Advance just enough for the first request (t=100) to expire at t=110
        clock.advance(6.0)
        self.assertTrue(limiter.allow_request("user:1"))
        self.assertFalse(limiter.allow_request("user:1"))

    def test_per_key_isolation_and_custom_limits(self):
        clock = FakeClock()
        limiter = RateLimiter(default_max_requests=2, default_window_seconds=5.0, clock=clock)
        limiter.set_limit("vip", max_requests=4, window_seconds=5.0)

        self.assertTrue(limiter.allow_request("basic"))
        self.assertTrue(limiter.allow_request("basic"))
        self.assertFalse(limiter.allow_request("basic"))

        for _ in range(4):
            self.assertTrue(limiter.allow_request("vip"))
        self.assertFalse(limiter.allow_request("vip"))

    def test_get_usage_and_no_store_leak_for_unseen_keys(self):
        clock = FakeClock()
        limiter = RateLimiter(default_max_requests=3, default_window_seconds=10.0, clock=clock)

        self.assertEqual(limiter.get_usage("unknown"), (0, 0.0))
        self.assertNotIn("unknown", limiter.store)

        limiter.allow_request("user:1")
        clock.advance(3.0)
        limiter.allow_request("user:1")

        count, ttl = limiter.get_usage("user:1")
        self.assertEqual(count, 2)
        self.assertAlmostEqual(ttl, 7.0)

        clock.advance(7.0)
        count, ttl = limiter.get_usage("user:1")
        self.assertEqual(count, 1)
        self.assertAlmostEqual(ttl, 3.0)

        clock.advance(3.0)
        self.assertEqual(limiter.get_usage("user:1"), (0, 0.0))

    def test_validation_and_zero_limit(self):
        with self.assertRaises(ValueError):
            RateLimiter(-1, 1.0)
        with self.assertRaises(ValueError):
            RateLimiter(1, 0.0)
        with self.assertRaises(ValueError):
            RateLimiter(1, -5.0)

        limiter = RateLimiter(1, 1.0)
        with self.assertRaises(ValueError):
            limiter.set_limit("k", -1, 1.0)
        with self.assertRaises(ValueError):
            limiter.set_limit("k", 1, 0.0)

        limiter.set_limit("blocked", 0, 5.0)
        self.assertFalse(limiter.allow_request("blocked"))

    def test_concurrent_requests_preserve_limit_and_monotonic_timestamps(self):
        limiter = RateLimiter(default_max_requests=10, default_window_seconds=5.0)
        results = []
        results_lock = threading.Lock()
        barrier = threading.Barrier(20)

        def worker():
            barrier.wait(timeout=5)
            allowed = limiter.allow_request("hot_key")
            with results_lock:
                results.append(allowed)

        threads = [threading.Thread(target=worker) for _ in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=5)

        self.assertEqual(sum(1 for r in results if r), 10)
        self.assertEqual(sum(1 for r in results if not r), 10)

        timestamps = list(limiter.store["hot_key"])
        self.assertEqual(timestamps, sorted(timestamps))


if __name__ == "__main__":
    unittest.main()
