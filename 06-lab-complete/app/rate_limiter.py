"""Simple in-memory sliding window rate limiter."""
import time
from collections import defaultdict, deque

from fastapi import HTTPException


class RateLimiter:
    def __init__(self, max_requests: int = 10, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._windows: dict[str, deque] = defaultdict(deque)

    def check(self, key: str) -> dict:
        now = time.time()
        window = self._windows[key]

        while window and window[0] < now - self.window_seconds:
            window.popleft()

        if len(window) >= self.max_requests:
            retry_after = int(window[0] + self.window_seconds - now) + 1
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded: {self.max_requests} req/min",
                headers={"Retry-After": str(retry_after)},
            )

        window.append(now)
        return {
            "limit": self.max_requests,
            "remaining": max(0, self.max_requests - len(window)),
        }


rate_limiter = RateLimiter()
