from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class FeeLedger(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Optional platform/onboarding/training/inflation fees (activated only once approved in D11/D13)."""

    __tablename__ = "fee_ledger"

    hotel_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("hotels.id"), nullable=True, index=True)
    membership_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("memberships.id"), nullable=True)
    fee_type: Mapped[str] = mapped_column(String(80), nullable=False)  # training_fee, annual_platform_fee, etc.
    amount_excl_gst: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    gst_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="due", nullable=False)


class Notification(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "notifications"

    recipient_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    channel: Mapped[str] = mapped_column(String(30), default="in_app", nullable=False)  # email, sms, whatsapp, in_app
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    delivery_status: Mapped[str] = mapped_column(String(30), default="queued", nullable=False)


class AuditLog(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Immutable audit trail for approvals, 20% payment verifications, access switches, and financial changes."""

    __tablename__ = "audit_logs"

    actor_user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    action: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    entity_type: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(36), index=True, nullable=False)
    details_json: Mapped[str | None] = mapped_column(Text, nullable=True)
