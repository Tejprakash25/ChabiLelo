from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.config import PlatformConfig


def _get_int_config(db: Session, key: str, default: int) -> int:
    row = db.query(PlatformConfig).filter(PlatformConfig.key == key).first()
    return int(row.value) if row else default


def validate_hotel_eligibility(db: Session, total_guest_rooms: int, declared_total_hotels_in_group: int) -> None:
    """Enforces the two hard admission gates from notes.md Section 3."""
    min_rooms = _get_int_config(db, "min_property_rooms", 40)
    max_group_hotels = _get_int_config(db, "max_hotels_per_group", 5)

    if total_guest_rooms < min_rooms:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Ineligible property: minimum {min_rooms} guest rooms required (submitted {total_guest_rooms}).",
        )

    if declared_total_hotels_in_group > max_group_hotels:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Ineligible owner/group: maximum {max_group_hotels} hotels allowed per group.",
        )
