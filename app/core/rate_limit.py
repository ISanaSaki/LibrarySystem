from collections import deque
from math import ceil
from threading import Lock
from time import monotonic

from fastapi import HTTPException, status


class LoginRateLimiter:
    def __init__(self, account_limit: int = 5, ip_limit: int = 30, window_seconds: int = 60):
        self.account_limit = account_limit
        self.ip_limit = ip_limit
        self.window_seconds = window_seconds
        self.account_failures: dict[tuple[str, str], deque[float]] = {}
        self.ip_failures: dict[str, deque[float]] = {}
        self.lock = Lock()

    def check(self, ip: str, email: str) -> None:
        now = monotonic()
        account_key = (ip, email.strip().casefold())
        with self.lock:
            self._prune(now)
            account_attempts = self.account_failures.get(account_key, deque())
            ip_attempts = self.ip_failures.get(ip, deque())
            if len(account_attempts) >= self.account_limit or len(ip_attempts) >= self.ip_limit:
                attempts = account_attempts if len(account_attempts) >= self.account_limit else ip_attempts
                retry_after = max(1, ceil(self.window_seconds - (now - attempts[0])))
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many login attempts. Try again later.",
                    headers={"Retry-After": str(retry_after)},
                )

    def record_failure(self, ip: str, email: str) -> None:
        now = monotonic()
        account_key = (ip, email.strip().casefold())
        with self.lock:
            self._prune(now)
            self.account_failures.setdefault(account_key, deque()).append(now)
            self.ip_failures.setdefault(ip, deque()).append(now)

    def clear_account(self, ip: str, email: str) -> None:
        with self.lock:
            self.account_failures.pop((ip, email.strip().casefold()), None)

    def reset(self) -> None:
        with self.lock:
            self.account_failures.clear()
            self.ip_failures.clear()

    def _prune(self, now: float) -> None:
        cutoff = now - self.window_seconds
        self._prune_map(self.account_failures, cutoff)
        self._prune_map(self.ip_failures, cutoff)

    @staticmethod
    def _prune_map(failures, cutoff: float) -> None:
        for key in tuple(failures):
            attempts = failures[key]
            while attempts and attempts[0] <= cutoff:
                attempts.popleft()
            if not attempts:
                del failures[key]


login_rate_limiter = LoginRateLimiter()
