from datetime import date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.enums import HotelStatus, VerificationStatus
from app.models.config import PlatformConfig
from app.models.hotel import Hotel, HotelDocument, HotelGroup, Property, TrainingRecord

MANDATORY_KYC_DOCUMENT_TYPES = (
    "ownership_proof",
    "business_constitution",
    "pan_card",
    "authorized_signatory_id",
    "signed_affidavit",
)


def _get_int_config(db: Session, key: str, default: int) -> int:
    row = db.query(PlatformConfig).filter(PlatformConfig.key == key).first()
    return int(row.value) if row else default


def validate_hotel_eligibility(
    db: Session,
    total_guest_rooms: int,
    declared_total_hotels_in_group: int,
    owner_pan: str | None = None,
) -> None:
    """Enforces the non-negotiable admission gates from notes.md Section 3."""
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

    if owner_pan:
        normalized_pan = owner_pan.strip().upper()
        existing_group_hotels = (
            db.query(Hotel)
            .join(HotelGroup, Hotel.hotel_group_id == HotelGroup.id)
            .filter(
                HotelGroup.owner_pan == normalized_pan,
                Hotel.status != HotelStatus.REJECTED,
            )
            .count()
        )
        if existing_group_hotels >= max_group_hotels:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=(
                    f"Ineligible owner/group: PAN {normalized_pan} already has "
                    f"{existing_group_hotels} active/applied hotels (max {max_group_hotels})."
                ),
            )


def check_hotel_approval_readiness(db: Session, hotel: Hotel) -> dict[str, object]:
    """
    Evaluates all mandatory Phase 2 gates required before a hotel can move to APPROVED:
    1. Property >= min_property_rooms (40)
    2. Owner group <= max_hotels_per_group (5)
    3. Affidavit accepted
    4. All 5 mandatory KYC document types uploaded, VERIFIED, and unexpired
    5. At least 1 sales-training nominee registered
    """
    min_rooms = _get_int_config(db, "min_property_rooms", 40)
    max_group_hotels = _get_int_config(db, "max_hotels_per_group", 5)

    group = db.get(HotelGroup, hotel.hotel_group_id)
    prop = db.query(Property).filter(Property.hotel_id == hotel.id).first()
    docs = db.query(HotelDocument).filter(HotelDocument.hotel_id == hotel.id).all()
    nominees = db.query(TrainingRecord).filter(TrainingRecord.hotel_id == hotel.id).all()

    missing: list[str] = []
    today = date.today()

    rooms_ok = prop is not None and prop.total_guest_rooms >= min_rooms
    if not rooms_ok:
        missing.append(f"Property must have at least {min_rooms} guest rooms.")

    group_ok = group is not None and group.declared_total_hotels <= max_group_hotels
    if not group_ok:
        missing.append(f"Owner/group portfolio exceeds maximum {max_group_hotels} hotels.")

    if not hotel.affidavit_accepted:
        missing.append("Mandatory affidavit-cum-declaration has not been accepted.")

    verified_types: set[str] = set()
    for doc in docs:
        is_expired = doc.expiry_date is not None and doc.expiry_date < today
        if doc.verification_status == VerificationStatus.VERIFIED and not is_expired:
            verified_types.add(doc.document_type)

    for req_type in MANDATORY_KYC_DOCUMENT_TYPES:
        if req_type not in verified_types:
            missing.append(f"Mandatory KYC document not verified (or expired): {req_type}.")

    if len(nominees) < 1:
        missing.append("At least 1 sales-training nominee is required.")

    return {
        "is_ready": len(missing) == 0,
        "rooms_ok": rooms_ok,
        "group_ok": group_ok,
        "affidavit_accepted": hotel.affidavit_accepted,
        "verified_mandatory_docs": len(verified_types.intersection(MANDATORY_KYC_DOCUMENT_TYPES)),
        "required_mandatory_docs": len(MANDATORY_KYC_DOCUMENT_TYPES),
        "training_nominees_count": len(nominees),
        "missing_items": missing,
    }
