from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, Enum, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.core.enums import BookingStatus
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class Booking(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "bookings"

    booking_reference: Mapped[str] = mapped_column(String(40), unique=True, index=True, nullable=False)
    membership_id: Mapped[str] = mapped_column(String(36), ForeignKey("memberships.id"), nullable=False, index=True)
    originating_hotel_id: Mapped[str] = mapped_column(String(36), ForeignKey("hotels.id"), nullable=False, index=True)
    destination_property_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("properties.id"), nullable=False, index=True
    )
    room_type_id: Mapped[str] = mapped_column(String(36), ForeignKey("room_types.id"), nullable=False)
    check_in_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    check_out_date: Mapped[date] = mapped_column(Date, nullable=False)
    rooms_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    guests_count: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    status: Mapped[BookingStatus] = mapped_column(Enum(BookingStatus), default=BookingStatus.REQUESTED, nullable=False)
    disclosures_accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class BookingGuest(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "booking_guests"

    booking_id: Mapped[str] = mapped_column(String(36), ForeignKey("bookings.id"), nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    age: Mapped[int | None] = mapped_column(Integer, nullable=True)


class BookingCharge(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Guest-paid extras or peak-date supplements (NO hotel-to-hotel settlement)."""

    __tablename__ = "booking_charges"

    booking_id: Mapped[str] = mapped_column(String(36), ForeignKey("bookings.id"), nullable=False, index=True)
    charge_type: Mapped[str] = mapped_column(String(80), nullable=False)  # peak_supplement, extra_bed, meals, etc.
    amount_excl_gst: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    gst_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    payable_to: Mapped[str] = mapped_column(String(40), default="destination_hotel", nullable=False)


class StayRecord(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "stay_records"

    booking_id: Mapped[str] = mapped_column(String(36), ForeignKey("bookings.id"), unique=True, nullable=False)
    actual_check_in: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    actual_check_out: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    room_nights_consumed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_no_show: Mapped[bool] = mapped_column(default=False, nullable=False)


class ExchangeLedger(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Tracks room-night contributions vs. consumption across hotels to flag imbalances."""

    __tablename__ = "exchange_ledger"

    hotel_id: Mapped[str] = mapped_column(String(36), ForeignKey("hotels.id"), nullable=False, index=True)
    booking_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("bookings.id"), nullable=True)
    entry_type: Mapped[str] = mapped_column(String(50), nullable=False)  # contribution, hosted_inbound, member_outbound
    room_nights_delta: Mapped[int] = mapped_column(Integer, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class CancellationRefund(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "cancellation_refunds"

    booking_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("bookings.id"), nullable=True)
    membership_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("memberships.id"), nullable=True)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    refund_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="pending", nullable=False)
