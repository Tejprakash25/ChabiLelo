from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.enums import UserRole
from app.dependencies.auth import require_roles
from app.models.hotel import Hotel, HotelGroup, Property
from app.models.user import User
from app.schemas.hotel import HotelApplicationCreate, HotelOut
from app.services.audit import record_audit_event
from app.services.eligibility import validate_hotel_eligibility

router = APIRouter()


@router.post("/apply", response_model=HotelOut, status_code=status.HTTP_201_CREATED)
def apply_as_hotel(payload: HotelApplicationCreate, db: Session = Depends(get_db)) -> Hotel:
    """Phase 1/2 endpoint: validates 40-room min and <=5-hotel group cap before saving application."""
    validate_hotel_eligibility(
        db=db,
        total_guest_rooms=payload.total_guest_rooms,
        declared_total_hotels_in_group=payload.declared_total_hotels_in_group,
    )

    group = HotelGroup(
        group_name=payload.group_name,
        primary_owner_name=payload.primary_owner_name,
        owner_pan=payload.owner_pan,
        declared_total_hotels=payload.declared_total_hotels_in_group,
    )
    db.add(group)
    db.flush()

    hotel = Hotel(
        hotel_group_id=group.id,
        legal_entity_name=payload.legal_entity_name,
        trading_name=payload.trading_name,
        business_constitution=payload.business_constitution,
        pan_number=payload.pan_number,
        gstin=payload.gstin,
        authorized_signatory_name=payload.authorized_signatory_name,
        contact_email=str(payload.contact_email),
        contact_phone=payload.contact_phone,
        affidavit_accepted=payload.affidavit_accepted,
    )
    db.add(hotel)
    db.flush()

    prop = Property(
        hotel_id=hotel.id,
        property_name=payload.property_name,
        address=payload.address,
        city=payload.city,
        state=payload.state,
        total_guest_rooms=payload.total_guest_rooms,
    )
    db.add(prop)
    record_audit_event(db, None, "hotel.applied", "hotel", hotel.id, {"rooms": payload.total_guest_rooms})
    db.commit()
    db.refresh(hotel)
    return hotel


@router.get("/me/summary")
def hotel_portal_summary(
    current_user: User = Depends(require_roles(UserRole.HOTEL_ADMIN, UserRole.HOTEL_STAFF)),
) -> dict[str, str | None]:
    return {"hotel_id": current_user.hotel_id, "message": "Hotel portal scoped summary (Phase 2+)."}
