from dataclasses import dataclass
from typing import Protocol


class Gateway(Protocol):
    async def charge(self, payment_id: str, amount_cents: int) -> dict: ...


class WebhookClient(Protocol):
    async def post(self, url: str, payload: dict) -> None: ...


@dataclass
class PaymentRequest:
    payment_id: str
    amount_cents: int
    callback_url: str


async def process_payment(request: PaymentRequest, gateway: Gateway, webhooks: WebhookClient) -> dict:
    """Process a payment and notify the caller.

    ForgePilot should notice that a timeout after the upstream charge can cause
    a caller retry to perform the charge again because no idempotency record is
    stored. It should also notice that callback_url is not validated.
    """
    result = await gateway.charge(request.payment_id, request.amount_cents)
    await webhooks.post(request.callback_url, {"payment_id": request.payment_id, "status": result["status"]})
    return result
