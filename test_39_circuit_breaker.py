"""Tests for 39.DesignACircuitBreakerSystem.py. Run: python test_39_circuit_breaker.py"""

import importlib.util
import threading
import unittest
from pathlib import Path

# The file name starts with a number and contains a dot, so load it by path
_path = Path(__file__).with_name("39.DesignACircuitBreakerSystem.py")
_spec = importlib.util.spec_from_file_location("circuit_breaker", _path)
cb_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cb_module)

CircuitBreaker = cb_module.CircuitBreaker
State = cb_module.State


def fail():
    raise Exception("Service Down")


def succeed():
    return "SUCCESS"


class BackgroundCall:
    """A call that stays inside the service until finish() is called."""

    def __init__(self, breaker, outcome):
        self.entered = threading.Event()
        self.release = threading.Event()

        def func():
            self.entered.set()
            self.release.wait(timeout=5)
            return outcome()

        self.thread = threading.Thread(target=breaker.call, args=(func,))
        self.thread.start()
        assert self.entered.wait(timeout=5), "call never reached the service"

    def finish(self):
        self.release.set()
        self.thread.join(timeout=5)


class HalfOpenTests(unittest.TestCase):
    def open_breaker(self):
        # recovery_timeout=0 lets the next call be the trial without sleeping
        breaker = CircuitBreaker(failure_threshold=1, recovery_timeout=0)
        breaker.call(fail)
        return breaker

    def test_only_one_concurrent_trial(self):
        breaker = self.open_breaker()
        trial = BackgroundCall(breaker, succeed)

        results = []
        threads = [
            threading.Thread(target=lambda: results.append(breaker.call(succeed)))
            for _ in range(20)
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=5)
        trial.finish()

        self.assertEqual(results, ["BLOCKED"] * 20)
        self.assertEqual(breaker.state, State.CLOSED)

    def test_failed_trial_reopens_and_frees_the_slot(self):
        breaker = self.open_breaker()
        breaker.call(fail)
        self.assertEqual(breaker.state, State.OPEN)

        self.assertEqual(breaker.call(succeed), "SUCCESS")
        self.assertEqual(breaker.state, State.CLOSED)

    def test_interrupted_trial_frees_the_slot(self):
        breaker = self.open_breaker()

        def interrupt():
            raise KeyboardInterrupt

        with self.assertRaises(KeyboardInterrupt):
            breaker.call(interrupt)

        self.assertEqual(breaker.call(succeed), "SUCCESS")

    def test_late_success_does_not_close_the_circuit(self):
        breaker = CircuitBreaker(failure_threshold=1, recovery_timeout=0)
        late = BackgroundCall(breaker, succeed)  # admitted while CLOSED
        breaker.call(fail)
        trial = BackgroundCall(breaker, succeed)

        late.finish()
        self.assertEqual(breaker.state, State.HALF_OPEN)

        trial.finish()
        self.assertEqual(breaker.state, State.CLOSED)


    def test_successful_trial_closes_and_resets_failures(self):
        breaker = self.open_breaker()

        self.assertEqual(breaker.call(succeed), "SUCCESS")
        self.assertEqual(breaker.state, State.CLOSED)
        self.assertEqual(breaker.failure_count, 0)

    def test_late_failure_does_not_disturb_the_trial(self):
        breaker = CircuitBreaker(failure_threshold=1, recovery_timeout=0)
        late = BackgroundCall(breaker, fail)  # admitted while CLOSED
        breaker.call(fail)
        trial = BackgroundCall(breaker, succeed)

        late.finish()
        self.assertEqual(breaker.state, State.HALF_OPEN)
        self.assertEqual(breaker.call(succeed), "BLOCKED")

        trial.finish()
        self.assertEqual(breaker.state, State.CLOSED)


class StaleResultTests(unittest.TestCase):
    """A call admitted before the circuit opened finishes after it recovered."""

    def recover(self, breaker):
        while breaker.state == State.CLOSED:
            breaker.call(fail)
        breaker.call(succeed)  # the trial closes the circuit again
        self.assertEqual(breaker.state, State.CLOSED)

    def test_stale_failure_does_not_count_against_new_cycle(self):
        breaker = CircuitBreaker(failure_threshold=1, recovery_timeout=0)
        stale = BackgroundCall(breaker, fail)
        self.recover(breaker)

        stale.finish()

        self.assertEqual(breaker.state, State.CLOSED)
        self.assertEqual(breaker.failure_count, 0)

    def test_stale_success_does_not_reset_new_failures(self):
        breaker = CircuitBreaker(failure_threshold=2, recovery_timeout=0)
        stale = BackgroundCall(breaker, succeed)
        self.recover(breaker)
        breaker.call(fail)  # first failure of the new cycle

        stale.finish()

        self.assertEqual(breaker.failure_count, 1)

if __name__ == "__main__":
    unittest.main()
