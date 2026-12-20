from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, EmailStr, Field

from app.core.enums import MembershipPaymentStatus


class MembershipPlanCreate(BaseModel):
    plan_name: str = Field(..., min_length=2, max_length=150)
    duration_months: int | None = Field(default=None, ge=1, le=360)
    annual_nights_entitlement: int | None = Field(default=None, ge=1, le=60)
    base_fee_excl_gst: Decimal = Field(..., gt=0)
    terms_summary: str | None = Field(default=None, max_length=1000)


class MembershipPlanOut(BaseModel):
    id: str
    hotel_id: str
    plan_name: str
    duration_months: int | None
    annual_nights_entitlement: int | None
    base_fee_excl_gst: Decimal
    terms_summary: str | None
    is_active: bool

    model_config = {"from_attributes": True}


class HotelMembershipSaleCreate(BaseModel):
    member_full_name: str = Field(..., min_length=2, max_length=150)
    member_email: EmailStr
    member_phone: str | None = Field(default=None, max_length=20)
    member_password: str = Field(default="Member@123", min_length=6, max_length=100)
    plan_id: str
    gross_fee_excl_gst: Decimal = Field(..., gt=0)
    discount_amount: Decimal = Field(default=Decimal("0.00"), ge=0)
    gst_rate_percent: Decimal = Field(default=Decimal("18.00"), ge=0, le=50)
    customer_payment_reference: str = Field(..., min_length=3, max_length=120)
    start_date: date | None = None
    end_date: date | None = None


class HotelMembershipRecordOut(BaseModel):
    membership_id: str
    membership_code: str
    member_name: str
    member_email: str
    plan_name: str
    gross_fee_excl_gst: Decimal
    discount_amount: Decimal
    net_consideration_excl_gst: Decimal
    gst_amount: Decimal
    payment_status: MembershipPaymentStatus
    share_id: str
    share_due_excl_gst: Decimal
    share_gst_due: Decimal
    share_total_due: Decimal
    share_amount_received: Decimal
    remittance_reference: str | None
    share_verified: bool
    exchange_active: bool


class SharePaymentSubmitIn(BaseModel):
    remittance_reference: str = Field(..., min_length=3, max_length=120)
    amount_submitted: Decimal = Field(..., gt=0)


class PlatformShareVerifyIn(BaseModel):
    amount_received: Decimal = Field(..., gt=0)
    remittance_reference: str = Field(..., min_length=3, max_length=120)


class PlatformShareRejectIn(BaseModel):
    reason: str = Field(..., min_length=3, max_length=300)


class MembershipSuspendIn(BaseModel):
    reason: str = Field(..., min_length=3, max_length=300)
    refunded: bool = False


class PlatformShareQueueItemOut(BaseModel):
    share_id: str
    membership_id: str
    membership_code: str
    hotel_id: str
    hotel_name: str
    member_name: str
    member_email: str
    net_consideration_excl_gst: Decimal
    share_due_excl_gst: Decimal
    gst_due: Decimal
    total_due_incl_gst: Decimal
    amount_received: Decimal
    remittance_reference: str | None
    payment_status: MembershipPaymentStatus
    is_verified: bool
    verified_at: datetime | None
    exchange_active: bool


class FinanceSummaryOut(BaseModel):
    total_memberships: int
    active_members: int
    pending_members: int
    total_share_due_excl_gst: Decimal
    total_share_gst_due: Decimal
    total_received: Decimal
    total_outstanding: Decimal


class MemberAccessStatusOut(BaseModel):
    membership_code: str | None = None
    payment_status: MembershipPaymentStatus | None = None
    exchange_active: bool
    display_message: str


class DiscoverHotelOut(BaseModel):
    property_id: str
    property_name: str
    city: str
    state: str
    property_type: str
    total_guest_rooms: int
    amenities_summary: str | None
    extra_charges_disclosure: str | None
    categories: list[str]
