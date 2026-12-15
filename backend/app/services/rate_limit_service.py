
import math
import time

from collections import deque
from dataclasses import dataclass
from threading import Lock

from app.core.config import (
    RATE_LIMIT_PER_MINUTE,
    RATE_LIMIT_PER_DAY,
    GLOBAL_RATE_LIMIT_PER_DAY,
    MAX_CONCURRENT_REQUESTS,
    MAX_CONCURRENT_PER_CLIENT,
)


# ==========================================
# RATE LIMIT RESPONSE
# ==========================================

@dataclass(frozen=True)
class RateLimitResult:

    allowed: bool

    retry_after: int = 0

    reason: str = ""


# ==========================================
# SLIDING WINDOW RATE LIMITER
# ==========================================

class SlidingWindowRateLimiter:

    def __init__(
        self,
        per_minute: int = RATE_LIMIT_PER_MINUTE,
        per_day: int = RATE_LIMIT_PER_DAY,
        global_per_day: int = GLOBAL_RATE_LIMIT_PER_DAY,
        clock=time.monotonic,
    ):

        self.per_minute = per_minute

        self.per_day = per_day

        self.global_per_day = global_per_day

        self.clock = clock

        self.client_requests: dict[str, deque] = {}

        self.global_requests = deque()

        self.lock = Lock()

        self.last_cleanup = self.clock()


    # --------------------------------------
    # REMOVE EXPIRED TIMESTAMPS
    # --------------------------------------

    @staticmethod
    def remove_expired(
        timestamps: deque,
        now: float,
        window: int,
    ) -> None:

        while (
            timestamps
            and now - timestamps[0] >= window
        ):

            timestamps.popleft()


    # --------------------------------------
    # REMOVE INACTIVE CLIENTS
    # --------------------------------------

    def cleanup(self, now: float) -> None:

        if now - self.last_cleanup < 60:

            return

        inactive_clients = []

        for client_id, timestamps in (
            self.client_requests.items()
        ):

            self.remove_expired(
                timestamps,
                now,
                86400,
            )

            if not timestamps:

                inactive_clients.append(
                    client_id
                )

        for client_id in inactive_clients:

            del self.client_requests[client_id]

        self.last_cleanup = now


    # --------------------------------------
    # CHECK REQUEST LIMIT
    # --------------------------------------

    def check(
        self,
        client_id: str,
    ) -> RateLimitResult:

        with self.lock:

            now = self.clock()

            self.cleanup(now)

            self.remove_expired(
                self.global_requests,
                now,
                86400,
            )


            # Global quota protects total API usage.

            if (
                len(self.global_requests)
                >= self.global_per_day
            ):

                retry_after = math.ceil(

                    86400 - (
                        now - self.global_requests[0]
                    )
                )

                return RateLimitResult(
                    allowed=False,
                    retry_after=max(1, retry_after),
                    reason="Global daily limit reached.",
                )


            # Retrieve existing client history.
            # Do not store rejected new clients.

            timestamps = self.client_requests.get(
                client_id,
                deque(),
            )

            self.remove_expired(
                timestamps,
                now,
                86400,
            )


            # ----------------------------------
            # CLIENT DAILY LIMIT
            # ----------------------------------

            if len(timestamps) >= self.per_day:

                retry_after = math.ceil(

                    86400 - (
                        now - timestamps[0]
                    )
                )

                return RateLimitResult(
                    allowed=False,
                    retry_after=max(1, retry_after),
                    reason="Daily request limit reached.",
                )


            # ----------------------------------
            # CLIENT MINUTE LIMIT
            # ----------------------------------

            recent_requests = [

                timestamp

                for timestamp in timestamps

                if now - timestamp < 60
            ]

            if (
                len(recent_requests)
                >= self.per_minute
            ):

                retry_after = math.ceil(

                    60 - (
                        now - recent_requests[0]
                    )
                )

                return RateLimitResult(
                    allowed=False,
                    retry_after=max(1, retry_after),
                    reason="Minute request limit reached.",
                )


            # ----------------------------------
            # ACCEPT REQUEST
            # ----------------------------------

            timestamps.append(now)

            self.client_requests[client_id] = (
                timestamps
            )

            self.global_requests.append(now)

            return RateLimitResult(
                allowed=True
            )


# ==========================================
# CONCURRENCY LIMITER
# ==========================================

class ConcurrencyLimiter:

    def __init__(
        self,
        max_global: int = MAX_CONCURRENT_REQUESTS,
        max_per_client: int = MAX_CONCURRENT_PER_CLIENT,
    ):

        self.max_global = max_global

        self.max_per_client = max_per_client

        self.active_requests = 0

        self.client_active: dict[str, int] = {}

        self.lock = Lock()


    # --------------------------------------
    # ACQUIRE REQUEST SLOT
    # --------------------------------------

    def acquire(self, client_id: str) -> bool:

        with self.lock:

            if self.active_requests >= self.max_global:

                return False

            client_count = self.client_active.get(
                client_id,
                0,
            )

            if client_count >= self.max_per_client:

                return False

            self.active_requests += 1

            self.client_active[client_id] = (
                client_count + 1
            )

            return True


    # --------------------------------------
    # RELEASE REQUEST SLOT
    # --------------------------------------

    def release(self, client_id: str) -> None:

        with self.lock:

            client_count = self.client_active.get(
                client_id,
                0,
            )

            if client_count <= 0:

                return

            self.active_requests -= 1

            if client_count == 1:

                self.client_active.pop(
                    client_id,
                    None,
                )

            else:

                self.client_active[client_id] = (
                    client_count - 1
                )


# ==========================================
# SHARED SERVICE INSTANCES
# ==========================================

rate_limiter = SlidingWindowRateLimiter()

concurrency_limiter = ConcurrencyLimiter()
