from pydantic import BaseModel


class CheckoutResponse(BaseModel):
    checkout_url: str


class BillingStatusResponse(BaseModel):
    tier: str
    is_pro: bool
    scans_used: int
    scans_limit: int
    can_scan: bool
