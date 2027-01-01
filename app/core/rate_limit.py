from collections import deque
from math import ceil
from threading import Lock
from time import monotonic

from fastapi import HTTPException, status


class LoginRateLimiter:
    def __init__(self, limit: int = 5, window_seconds: int = 60):
        self.limit = limit
        self.window_seconds = window_seconds
        self.failures: dict[str, deque[float]] = {}
        self.lock = Lock()

    def check(self, key: str) -> None:
        now = monotonic()
        with self.lock:
            self._prune(now)
            attempts = self.failures.get(key, deque())
            if len(attempts) >= self.limit:
                retry_after = max(1, ceil(self.window_seconds - (now - attempts[0])))
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many login attempts. Try again later.",
                    headers={"Retry-After": str(retry_after)},
                )

    def record_failure(self, key: str) -> None:
        now = monotonic()
        with self.lock:
            self._prune(now)
            self.failures.setdefault(key, deque()).append(now)

    def clear(self, key: str) -> None:
        with self.lock:
            self.failures.pop(key, None)

    def reset(self) -> None:
        with self.lock:
            self.failures.clear()

    def _prune(self, now: float) -> None:
        cutoff = now - self.window_seconds
        for key in tuple(self.failures):
            attempts = self.failures[key]
            while attempts and attempts[0] <= cutoff:
                attempts.popleft()
            if not attempts:
                del self.failures[key]


login_rate_limiter = LoginRateLimiter()
