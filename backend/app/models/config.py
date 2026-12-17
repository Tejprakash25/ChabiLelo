from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class PlatformConfig(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """
    Central configurable policy store for non-negotiable gates & Open Decisions (D01-D18).
    Never hard-code unresolved business policies in code; read them from here.
    """

    __tablename__ = "platform_configs"

    key: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    value: Mapped[str] = mapped_column(Text, nullable=False)
    decision_ref: Mapped[str | None] = mapped_column(String(16), nullable=True)  # e.g., D01..D18 or GATE
    is_finalized: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
