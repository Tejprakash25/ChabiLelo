from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Boolean, Date, DateTime, Enum, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.core.enums import BusinessConstitution, HotelStatus, VerificationStatus
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class HotelGroup(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Tracks common beneficial owner/company/group to enforce the <=5 hotels eligibility cap (D09)."""

    __tablename__ = "hotel_groups"

    group_name: Mapped[str] = mapped_column(String(200), nullable=False)
    primary_owner_name: Mapped[str] = mapped_column(String(200), nullable=False)
    owner_pan: Mapped[str | None] = mapped_column(String(20), index=True, nullable=True)
    declared_total_hotels: Mapped[int] = mapped_column(Integer, default=1, nullable=False)


class Hotel(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "hotels"

    hotel_group_id: Mapped[str] = mapped_column(String(36), ForeignKey("hotel_groups.id"), nullable=False, index=True)
    legal_entity_name: Mapped[str] = mapped_column(String(255), nullable=False)
    trading_name: Mapped[str] = mapped_column(String(255), nullable=False)
    business_constitution: Mapped[BusinessConstitution] = mapped_column(Enum(BusinessConstitution), nullable=False)
    pan_number: Mapped[str] = mapped_column(String(20), nullable=False)
    gstin: Mapped[str | None] = mapped_column(String(20), nullable=True)
    authorized_signatory_name: Mapped[str] = mapped_column(String(150), nullable=False)
    contact_email: Mapped[str] = mapped_column(String(255), nullable=False)
    contact_phone: Mapped[str] = mapped_column(String(20), nullable=False)
    status: Mapped[HotelStatus] = mapped_column(Enum(HotelStatus), default=HotelStatus.APPLIED, nullable=False)
    affidavit_accepted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class Property(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Individual hotel property. Non-negotiable gate: total_guest_rooms >= 40."""

    __tablename__ = "properties"

    hotel_id: Mapped[str] = mapped_column(String(36), ForeignKey("hotels.id"), nullable=False, index=True)
    property_name: Mapped[str] = mapped_column(String(255), nullable=False)
    address: Mapped[str] = mapped_column(Text, nullable=False)
    city: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    state: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    country: Mapped[str] = mapped_column(String(100), default="India", nullable=False)
    region: Mapped[str | None] = mapped_column(String(100), nullable=True)
    total_guest_rooms: Mapped[int] = mapped_column(Integer, nullable=False)
    property_type: Mapped[str] = mapped_column(String(80), default="Hotel", nullable=False)
    amenities_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    extra_charges_disclosure: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_listed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class HotelDocument(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "hotel_documents"

    hotel_id: Mapped[str] = mapped_column(String(36), ForeignKey("hotels.id"), nullable=False, index=True)
    document_type: Mapped[str] = mapped_column(String(100), nullable=False)  # ownership_deed, pan, gst, affidavit, etc.
    storage_key: Mapped[str] = mapped_column(String(500), nullable=False)  # Private R2 object key
    verification_status: Mapped[VerificationStatus] = mapped_column(
        Enum(VerificationStatus), default=VerificationStatus.PENDING, nullable=False
    )
    reviewer_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    verified_by_user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expiry_date: Mapped[date | None] = mapped_column(Date, nullable=True)


class HotelLicence(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "hotel_licences"

    property_id: Mapped[str] = mapped_column(String(36), ForeignKey("properties.id"), nullable=False, index=True)
    licence_type: Mapped[str] = mapped_column(String(100), nullable=False)  # fire_noc, fssai, shops_est, municipal
    licence_number: Mapped[str] = mapped_column(String(120), nullable=False)
    issuer: Mapped[str | None] = mapped_column(String(150), nullable=True)
    expiry_date: Mapped[date | None] = mapped_column(Date, index=True, nullable=True)
    status: Mapped[VerificationStatus] = mapped_column(
        Enum(VerificationStatus), default=VerificationStatus.PENDING, nullable=False
    )


class HotelAgreement(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "hotel_agreements"

    hotel_id: Mapped[str] = mapped_column(String(36), ForeignKey("hotels.id"), nullable=False, index=True)
    agreement_version: Mapped[str] = mapped_column(String(50), nullable=False)
    signed_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    storage_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class TrainingRecord(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Mandatory initial sales training (at least 1 nominee per hotel; fee + GST extra)."""

    __tablename__ = "training_records"

    hotel_id: Mapped[str] = mapped_column(String(36), ForeignKey("hotels.id"), nullable=False, index=True)
    nominee_name: Mapped[str] = mapped_column(String(150), nullable=False)
    nominee_contact: Mapped[str] = mapped_column(String(100), nullable=False)
    fee_excl_gst: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    gst_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    fee_paid: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
