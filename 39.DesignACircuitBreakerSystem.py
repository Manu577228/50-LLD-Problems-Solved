import time
import threading
from enum import Enum


class State(Enum):
    CLOSED = 1
    OPEN = 2
    HALF_OPEN = 3


class CircuitBreaker:
    def __init__(self, failure_threshold=3, recovery_timeout=5):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout

        self.failure_count = 0
        self.state = State.CLOSED
        self.last_failure_time = None
        self.trial_in_progress = False  # True while the single HALF_OPEN probe is running
        self.lock = threading.Lock()

    def _move_to_open(self):
        self.state = State.OPEN
        self.last_failure_time = time.time()
        self.trial_in_progress = False
        print(" STATE CHANGE -> OPEN")

    def _move_to_half_open(self):
        self.state = State.HALF_OPEN
        self.trial_in_progress = False
        print(" STATE CHANGE -> HALF-OPEN")

    def _move_to_closed(self):
        self.state = State.CLOSED
        self.failure_count = 0
        self.last_failure_time = None
        self.trial_in_progress = False
        print(" STATE CHANGE -> CLOSED")

    def _can_pass(self):
        """Must be called with self.lock held. Returns True if the call may proceed."""
        if self.state == State.CLOSED:
            return True

        if self.state == State.OPEN:
            if time.time() - self.last_failure_time >= self.recovery_timeout:
                self._move_to_half_open()
            else:
                return False

        # HALF_OPEN: allow exactly one trial request at a time
        if self.state == State.HALF_OPEN:
            if self.trial_in_progress:
                return False
            self.trial_in_progress = True
            return True

        return False

    def call(self, func):
        with self.lock:
            if not self._can_pass():
                print("❌ Request BLOCKED (OPEN STATE)")
                return "BLOCKED"

        try:
            result = func()

            with self.lock:
                if self.state == State.HALF_OPEN:
                    self._move_to_closed()
                else:
                    self.failure_count = 0
            return result

        except Exception as e:
            with self.lock:
                if self.state == State.HALF_OPEN:
                    # The trial failed: reopen immediately
                    print("⚠️ Trial request failed")
                    self._move_to_open()
                else:
                    self.failure_count += 1
                    print(f"⚠️ Failure #{self.failure_count}")
                    if self.failure_count >= self.failure_threshold:
                        self._move_to_open()

            return f"ERROR: {str(e)}"


class FlakyService:
    def __init__(self):
        self.counter = 0

    def __call__(self):
        self.counter += 1
        if self.counter <= 3:
            raise Exception("Service Down")
        return "SUCCESS"


if __name__ == "__main__":
    # Threshold of 3 failures, 3 second recovery timeout
    cb = CircuitBreaker(failure_threshold=3, recovery_timeout=3)
    service = FlakyService()

    print("\n--- Demo Start ---\n")

    for i in range(8):
        print(f"Call {i+1} →", cb.call(service))
        time.sleep(1)

    print("\n--- Demo End ---")
