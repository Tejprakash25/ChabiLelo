from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Boolean, Date, DateTime, Enum, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.core.enums import MembershipPaymentStatus
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class MembershipPlan(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "membership_plans"

    hotel_id: Mapped[str] = mapped_column(String(36), ForeignKey("hotels.id"), nullable=False, index=True)
    plan_name: Mapped[str] = mapped_column(String(150), nullable=False)
    duration_months: Mapped[int | None] = mapped_column(Integer, nullable=True)  # Configurable (D02)
    annual_nights_entitlement: Mapped[int | None] = mapped_column(Integer, nullable=True)
    base_fee_excl_gst: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    terms_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Membership(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Member belongs strictly to the originating hotel that sold the membership."""

    __tablename__ = "memberships"

    membership_code: Mapped[str] = mapped_column(String(40), unique=True, index=True, nullable=False)
    member_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    originating_hotel_id: Mapped[str] = mapped_column(String(36), ForeignKey("hotels.id"), nullable=False, index=True)
    plan_id: Mapped[str] = mapped_column(String(36), ForeignKey("membership_plans.id"), nullable=False)
    gross_fee_excl_gst: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    net_consideration_excl_gst: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    gst_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    payment_status: Mapped[MembershipPaymentStatus] = mapped_column(
        Enum(MembershipPaymentStatus), default=MembershipPaymentStatus.SOLD_AWAITING_REMITTANCE, nullable=False
    )


class MemberPayment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "member_payments"

    membership_id: Mapped[str] = mapped_column(String(36), ForeignKey("memberships.id"), nullable=False, index=True)
    amount_paid: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    gst_component: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    payment_reference: Mapped[str] = mapped_column(String(120), nullable=False)
    paid_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class PlatformShare(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Compulsory 20% platform revenue share per individual membership (excl. GST)."""

    __tablename__ = "platform_shares"

    membership_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("memberships.id"), unique=True, nullable=False, index=True
    )
    originating_hotel_id: Mapped[str] = mapped_column(String(36), ForeignKey("hotels.id"), nullable=False, index=True)
    share_percentage: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("20.00"), nullable=False)
    share_due_excl_gst: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    gst_due: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    amount_received: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    remittance_reference: Mapped[str | None] = mapped_column(String(120), nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    verified_by_user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class MemberAccess(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Server-side access gate: exchange_active becomes True ONLY after PlatformShare.is_verified is True."""

    __tablename__ = "member_access"

    membership_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("memberships.id"), unique=True, nullable=False, index=True
    )
    member_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    exchange_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    activated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    suspension_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
