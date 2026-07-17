import pytest
from review_target import PaymentRequest, process_payment


@pytest.mark.asyncio
async def test_successful_payment(fake_gateway, fake_webhooks):
    request = PaymentRequest("pay_123", 5000, "https://example.com/payment-hook")
    result = await process_payment(request, fake_gateway, fake_webhooks)
    assert result["status"] == "accepted"

# Missing: timeout replay, duplicate side effect, and private-network callback tests.
