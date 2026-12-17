from decimal import Decimal

from pydantic import BaseModel, Field

from app.core.enums import MembershipPaymentStatus


class MembershipCreate(BaseModel):
    member_user_id: str
    plan_id: str
    gross_fee_excl_gst: Decimal = Field(..., gt=0)
    discount_amount: Decimal = Field(default=Decimal("0.00"), ge=0)
    gst_rate_percent: Decimal = Field(default=Decimal("18.00"), ge=0)


class PlatformShareVerifyIn(BaseModel):
    amount_received: Decimal = Field(..., gt=0)
    remittance_reference: str = Field(..., min_length=3, max_length=120)


class MemberAccessStatusOut(BaseModel):
    membership_code: str | None = None
    payment_status: MembershipPaymentStatus | None = None
    exchange_active: bool
    display_message: str
