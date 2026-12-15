
import unittest

from app.services.rate_limit_service import (
    SlidingWindowRateLimiter,
    ConcurrencyLimiter,
)


# ==========================================
# SIMULATED CLOCK
# ==========================================

class FakeClock:

    def __init__(self):

        self.current_time = 0.0

    def __call__(self):

        return self.current_time

    def advance(self, seconds):

        self.current_time += seconds


# ==========================================
# RATE LIMIT TESTS
# ==========================================

class TestRateLimiter(unittest.TestCase):

    def setUp(self):

        self.clock = FakeClock()

        self.limiter = SlidingWindowRateLimiter(

            per_minute=3,

            per_day=5,

            global_per_day=10,

            clock=self.clock,
        )


    def test_first_request_allowed(self):

        result = self.limiter.check(
            "client-a"
        )

        self.assertTrue(
            result.allowed
        )


    def test_minute_limit(self):

        for _ in range(3):

            result = self.limiter.check(
                "client-a"
            )

            self.assertTrue(
                result.allowed
            )

        result = self.limiter.check(
            "client-a"
        )

        self.assertFalse(
            result.allowed
        )

        self.assertEqual(
            result.retry_after,
            60,
        )


    def test_minute_limit_expiration(self):

        for _ in range(3):

            self.limiter.check(
                "client-a"
            )

        self.clock.advance(60)

        result = self.limiter.check(
            "client-a"
        )

        self.assertTrue(
            result.allowed
        )


    def test_daily_limit(self):

        for _ in range(3):

            self.limiter.check(
                "client-a"
            )

        self.clock.advance(60)

        for _ in range(2):

            self.limiter.check(
                "client-a"
            )

        result = self.limiter.check(
            "client-a"
        )

        self.assertFalse(
            result.allowed
        )

        self.assertIn(
            "Daily",
            result.reason,
        )


    def test_daily_limit_expiration(self):

        for _ in range(3):

            self.limiter.check(
                "client-a"
            )

        self.clock.advance(86400)

        result = self.limiter.check(
            "client-a"
        )

        self.assertTrue(
            result.allowed
        )


    def test_clients_are_independent(self):

        for _ in range(3):

            self.limiter.check(
                "client-a"
            )

        result = self.limiter.check(
            "client-b"
        )

        self.assertTrue(
            result.allowed
        )


    def test_global_limit(self):

        for index in range(10):

            result = self.limiter.check(
                f"client-{index}"
            )

            self.assertTrue(
                result.allowed
            )

        result = self.limiter.check(
            "another-client"
        )

        self.assertFalse(
            result.allowed
        )

        self.assertIn(
            "Global",
            result.reason,
        )


# ==========================================
# CONCURRENCY TESTS
# ==========================================

class TestConcurrencyLimiter(unittest.TestCase):

    def setUp(self):

        self.limiter = ConcurrencyLimiter(

            max_global=2,

            max_per_client=1,
        )


    def test_first_slot_acquired(self):

        self.assertTrue(

            self.limiter.acquire(
                "client-a"
            )
        )


    def test_per_client_limit(self):

        self.assertTrue(
            self.limiter.acquire("client-a")
        )

        self.assertFalse(
            self.limiter.acquire("client-a")
        )


    def test_global_concurrency_limit(self):

        self.assertTrue(
            self.limiter.acquire("client-a")
        )

        self.assertTrue(
            self.limiter.acquire("client-b")
        )

        self.assertFalse(
            self.limiter.acquire("client-c")
        )


    def test_release_slot(self):

        self.limiter.acquire(
            "client-a"
        )

        self.limiter.release(
            "client-a"
        )

        self.assertTrue(
            self.limiter.acquire("client-a")
        )


    def test_release_unknown_client(self):

        self.limiter.release(
            "unknown"
        )

        self.assertEqual(
            self.limiter.active_requests,
            0,
        )


if __name__ == "__main__":

    unittest.main()
