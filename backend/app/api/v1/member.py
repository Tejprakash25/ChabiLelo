from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.enums import HotelStatus, UserRole
from app.dependencies.auth import require_active_member, require_roles
from app.models.hotel import Hotel, Property
from app.models.inventory import DestinationCategory, PropertyCategoryTag
from app.models.membership import MemberAccess, Membership
from app.models.user import User
from app.schemas.membership import DiscoverHotelOut, MemberAccessStatusOut

router = APIRouter()


@router.get("/status", response_model=MemberAccessStatusOut)
def get_member_status(
    current_user: User = Depends(require_roles(UserRole.MEMBER)),
    db: Session = Depends(get_db),
) -> MemberAccessStatusOut:
    """Always accessible to signed-in members; returns a plain neutral notice if 20% share is unverified."""
    membership = (
        db.query(Membership)
        .filter(Membership.member_user_id == current_user.id)
        .order_by(Membership.created_at.desc())
        .first()
    )
    access = (
        db.query(MemberAccess)
        .filter(MemberAccess.member_user_id == current_user.id, MemberAccess.exchange_active.is_(True))
        .first()
    )

    if not membership or not access:
        return MemberAccessStatusOut(
            membership_code=membership.membership_code if membership else None,
            payment_status=membership.payment_status if membership else None,
            exchange_active=False,
            display_message="Your account is waiting for payment verification.",
        )

    return MemberAccessStatusOut(
        membership_code=membership.membership_code,
        payment_status=membership.payment_status,
        exchange_active=True,
        display_message="Your ChabiLelo membership is active.",
    )


@router.get("/discover/categories")
def list_categories_for_active_member(
    _: MemberAccess = Depends(require_active_member),
    db: Session = Depends(get_db),
) -> list[dict[str, str]]:
    """GATED: Unverified members receive HTTP 403 and cannot view categories or hotels."""
    categories = db.query(DestinationCategory).order_by(DestinationCategory.name).all()
    return [{"slug": c.slug, "name": c.name, "group": c.group.value} for c in categories]


@router.get("/discover/hotels", response_model=list[DiscoverHotelOut])
def list_approved_hotels_for_active_member(
    _: MemberAccess = Depends(require_active_member),
    db: Session = Depends(get_db),
) -> list[DiscoverHotelOut]:
    """GATED: Returns listed properties of approved hotels ONLY to individually verified members."""
    props = (
        db.query(Property)
        .join(Hotel, Property.hotel_id == Hotel.id)
        .filter(Hotel.status == HotelStatus.APPROVED, Property.is_listed.is_(True))
        .order_by(Property.property_name)
        .all()
    )
    out: list[DiscoverHotelOut] = []
    for p in props:
        cat_rows = (
            db.query(DestinationCategory.name)
            .join(PropertyCategoryTag, PropertyCategoryTag.category_id == DestinationCategory.id)
            .filter(PropertyCategoryTag.property_id == p.id)
            .all()
        )
        out.append(
            DiscoverHotelOut(
                property_id=p.id,
                property_name=p.property_name,
                city=p.city,
                state=p.state,
                property_type=p.property_type,
                total_guest_rooms=p.total_guest_rooms,
                amenities_summary=p.amenities_summary,
                extra_charges_disclosure=p.extra_charges_disclosure,
                categories=[r[0] for r in cat_rows],
            )
        )
    return out
