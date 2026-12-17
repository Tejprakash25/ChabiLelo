from datetime import date
from decimal import Decimal

from sqlalchemy import Boolean, Date, Enum, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.core.enums import DestinationCategoryGroup, SeasonType
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class RoomType(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "room_types"

    property_id: Mapped[str] = mapped_column(String(36), ForeignKey("properties.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)  # Standard, Deluxe, etc.
    standard_occupancy: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    included_facilities: Mapped[str | None] = mapped_column(Text, nullable=True)
    excluded_services: Mapped[str | None] = mapped_column(Text, nullable=True)


class RoomInventory(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Destination hotel controls its own daily contributed room inventory and peak supplements."""

    __tablename__ = "room_inventories"
    __table_args__ = (UniqueConstraint("room_type_id", "inventory_date", name="uq_room_type_date"),)

    property_id: Mapped[str] = mapped_column(String(36), ForeignKey("properties.id"), nullable=False, index=True)
    room_type_id: Mapped[str] = mapped_column(String(36), ForeignKey("room_types.id"), nullable=False, index=True)
    inventory_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    committed_rooms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    booked_rooms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    season_type: Mapped[SeasonType] = mapped_column(Enum(SeasonType), default=SeasonType.REGULAR, nullable=False)
    peak_supplement_excl_gst: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    is_closed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class ExchangeContribution(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "exchange_contributions"

    property_id: Mapped[str] = mapped_column(String(36), ForeignKey("properties.id"), nullable=False, index=True)
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)
    committed_rooms_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    committed_room_nights: Mapped[int | None] = mapped_column(Integer, nullable=True)


class DestinationCategory(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "destination_categories"

    slug: Mapped[str] = mapped_column(String(80), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    group: Mapped[DestinationCategoryGroup] = mapped_column(Enum(DestinationCategoryGroup), nullable=False)


class PropertyCategoryTag(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Many-to-many tagging so a single property can belong to multiple categories (e.g. Himalayan + Riverfront)."""

    __tablename__ = "property_category_tags"
    __table_args__ = (UniqueConstraint("property_id", "category_id", name="uq_property_category"),)

    property_id: Mapped[str] = mapped_column(String(36), ForeignKey("properties.id"), nullable=False, index=True)
    category_id: Mapped[str] = mapped_column(String(36), ForeignKey("destination_categories.id"), nullable=False)
