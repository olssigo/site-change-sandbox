"""The experiment clock.

Before :meth:`Clock.start` every page stays at step 0, however long the lab has
been running, so a page can be scanned without it changing underneath. After
the start, the step is the number of whole minutes elapsed, up to the last step.
"""

from __future__ import annotations

import threading
import time
from typing import Callable

STEP_SECONDS = 60


class Clock:
    def __init__(self, last_step: int, now: Callable[[], float] = time.time) -> None:
        self.last_step = last_step
        self._now = now
        self._started_at: float | None = None
        self._lock = threading.Lock()

    @property
    def started(self) -> bool:
        return self._started_at is not None

    @property
    def started_at(self) -> float | None:
        return self._started_at

    def now(self) -> float:
        return self._now()

    def start(self) -> None:
        """Start the clock; a second call keeps the first start time."""
        with self._lock:
            if self._started_at is None:
                self._started_at = self._now()

    def reset(self) -> None:
        with self._lock:
            self._started_at = None

    def elapsed_seconds(self) -> float:
        with self._lock:
            started = self._started_at
        if started is None:
            return 0.0
        return min(max(0.0, self._now() - started), self.last_step * STEP_SECONDS)

    def step(self) -> int:
        return min(self.last_step, int(self.elapsed_seconds() // STEP_SECONDS))

    def remaining_seconds(self) -> float:
        return max(0.0, self.last_step * STEP_SECONDS - self.elapsed_seconds())

    def seconds_until_step(self, step: int) -> float:
        return max(0.0, step * STEP_SECONDS - self.elapsed_seconds())
