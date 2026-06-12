import pytest
from app.services.rate_limiter_service import RateLimitService

class MockRateLimitService(RateLimitService):
    def __init__(self, allowed=True, retry_after=0):
        self.allowed = allowed
        self.retry_after = retry_after
        self.call_count = 0

    async def is_allowed(self, client_id: str) -> tuple[bool, int]:
        self.call_count += 1
        return self.allowed, self.retry_after

@pytest.mark.asyncio
async def test_mock_limiter_allowed():
    limiter = MockRateLimitService(allowed=True)
    allowed, retry = await limiter.is_allowed("test-ip")
    assert allowed is True
    assert retry == 0
    assert limiter.call_count == 1

@pytest.mark.asyncio
async def test_mock_limiter_blocked():
    limiter = MockRateLimitService(allowed=False, retry_after=30)
    allowed, retry = await limiter.is_allowed("test-ip")
    assert allowed is False
    assert retry == 30
